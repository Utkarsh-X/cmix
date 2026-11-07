use crate::rans::{M, L, SCALE_BITS, RansCoder};

/// Order-1 Markov Context Modeling with Streaming rANS.
///
/// Exploits conditional transition probabilities P(S_t | S_{t-1})
/// to compress natural text, source code, and structured prose far beyond Order-0 bounds.
///
/// Architecture:
/// - Maintains a Global Order-0 fallback model.
/// - Selects high-frequency contexts (contexts with count >= MIN_SAMPLES).
/// - Normalizes each active context's transition distribution to M = 4096.
/// - Encodes symbols in reverse using exact conditional tables.
/// - Decodes symbols forward with O(1) branchless context indexing.

pub const MIN_CONTEXT_SAMPLES: usize = 32;
pub const MAX_ACTIVE_CONTEXTS: usize = 64;

#[derive(Clone)]
pub struct ContextTable {
    pub freqs: Vec<u32>,
    pub cum_freqs: Vec<u32>,
    pub slot_to_sym: Vec<u8>,
}

impl ContextTable {
    pub fn from_counts(counts: &[u32; 256]) -> Self {
        let normalized = RansCoder::normalize_frequencies(counts, 256);
        let (cum, slot_map_usize) = RansCoder::build_tables(&normalized);
        let slot_to_sym: Vec<u8> = slot_map_usize.iter().map(|&s| s as u8).collect();
        Self {
            freqs: normalized,
            cum_freqs: cum,
            slot_to_sym,
        }
    }

    pub fn from_sparse_freqs(active_pairs: &[(u8, u16)]) -> Self {
        let mut freqs = vec![0u32; 256];
        for &(sym, f) in active_pairs {
            freqs[sym as usize] = f as u32;
        }
        let (cum, slot_map_usize) = RansCoder::build_tables(&freqs);
        let slot_to_sym: Vec<u8> = slot_map_usize.iter().map(|&s| s as u8).collect();
        Self {
            freqs,
            cum_freqs: cum,
            slot_to_sym,
        }
    }
}

pub struct MarkovRansEngine;

impl MarkovRansEngine {
    /// Compresses data using Order-1 Markov context modeling and rANS.
    pub fn compress(data: &[u8]) -> Vec<u8> {
        let n = data.len();
        if n == 0 {
            let mut out = b"ZM".to_vec();
            out.extend_from_slice(&0u32.to_le_bytes());
            return out;
        }

        // 1. Gather global and transition frequencies
        let mut global_counts = [0u32; 256];
        let mut context_counts = vec![[0u32; 256]; 256];
        let mut context_totals = [0usize; 256];

        let mut prev_sym = 0usize; // Sentinel context 0
        for &b in data {
            let sym = b as usize;
            global_counts[sym] += 1;
            context_counts[prev_sym][sym] += 1;
            context_totals[prev_sym] += 1;
            prev_sym = sym;
        }

        // Build global fallback model
        let global_model = ContextTable::from_counts(&global_counts);

        // Select contexts that have >= MIN_CONTEXT_SAMPLES
        let mut eligible_contexts: Vec<usize> = (0..256)
            .filter(|&c| context_totals[c] >= MIN_CONTEXT_SAMPLES)
            .collect();
        eligible_contexts.sort_by_key(|&c| std::cmp::Reverse(context_totals[c]));
        if eligible_contexts.len() > MAX_ACTIVE_CONTEXTS {
            eligible_contexts.truncate(MAX_ACTIVE_CONTEXTS);
        }

        let mut context_models: Vec<Option<ContextTable>> = vec![None; 256];
        let mut serialized_contexts = Vec::new();

        for &c in &eligible_contexts {
            let model = ContextTable::from_counts(&context_counts[c]);
            // Extract non-zeros for sparse serialization
            let mut sparse_entries = Vec::new();
            for s in 0..256 {
                if model.freqs[s] > 0 {
                    sparse_entries.push((s as u8, model.freqs[s] as u16));
                }
            }
            context_models[c] = Some(model);
            serialized_contexts.push((c as u8, sparse_entries));
        }

        // 2. Encode symbols in reverse with rANS
        let mut state = L;
        let mut out_words: Vec<u16> = Vec::with_capacity(n * 2);

        for i in (0..n).rev() {
            let sym = data[i] as usize;
            let ctx = if i == 0 { 0 } else { data[i - 1] as usize };

            let model = match &context_models[ctx] {
                Some(m) => m,
                None => &global_model,
            };

            let f = model.freqs[sym];
            let c = model.cum_freqs[sym];

            let max_x = (((L >> SCALE_BITS) as u64) << 16) * (f as u64);
            while (state as u64) >= max_x {
                out_words.push((state & 0xFFFF) as u16);
                state >>= 16;
            }

            state = ((state / f) << SCALE_BITS) + (state % f) + c;
        }

        // Flush rANS state
        out_words.push(((state >> 16) & 0xFFFF) as u16);
        out_words.push((state & 0xFFFF) as u16);
        out_words.reverse();

        // 3. Serialize Header + Context Tables + rANS Payload
        // Header:
        // [Magic: 2B "ZM"] [Orig Len: 4B]
        // [Global Num Active: 2B] [Global Entries: (1B sym, 2B freq) * num]
        // [Num Contexts: 1B]
        // For each context:
        //   [Context: 1B] [Num Entries: 2B] [(1B sym, 2B freq) * num]
        // [Encoded payload words]
        let mut out = Vec::with_capacity(n);
        out.extend_from_slice(b"ZM");
        out.extend_from_slice(&(n as u32).to_le_bytes());

        // Global table
        let mut global_sparse = Vec::new();
        for s in 0..256 {
            if global_model.freqs[s] > 0 {
                global_sparse.push((s as u8, global_model.freqs[s] as u16));
            }
        }
        out.extend_from_slice(&(global_sparse.len() as u16).to_le_bytes());
        for &(sym, f) in &global_sparse {
            out.push(sym);
            out.extend_from_slice(&f.to_le_bytes());
        }

        // Context tables
        out.push(serialized_contexts.len() as u8);
        for (ctx_byte, entries) in &serialized_contexts {
            out.push(*ctx_byte);
            out.extend_from_slice(&(entries.len() as u16).to_le_bytes());
            for &(sym, f) in entries {
                out.push(sym);
                out.extend_from_slice(&f.to_le_bytes());
            }
        }

        // Bitstream payload
        for &w in &out_words {
            out.extend_from_slice(&w.to_le_bytes());
        }

        out
    }

    /// Decompresses data previously compressed with Markov rANS.
    pub fn decompress(stream: &[u8]) -> Result<Vec<u8>, &'static str> {
        if stream.len() < 6 {
            return Err("Stream too short for ZM header");
        }
        if &stream[0..2] != b"ZM" {
            return Err("Invalid ZM magic");
        }

        let orig_len = u32::from_le_bytes([stream[2], stream[3], stream[4], stream[5]]) as usize;
        if orig_len == 0 {
            return Ok(Vec::new());
        }

        let mut offset = 6;

        // 1. Read Global Model
        if offset + 2 > stream.len() {
            return Err("Truncated ZM global header");
        }
        let global_num_active = u16::from_le_bytes([stream[offset], stream[offset + 1]]) as usize;
        offset += 2;

        let mut global_entries = Vec::with_capacity(global_num_active);
        for _ in 0..global_num_active {
            if offset + 3 > stream.len() {
                return Err("Truncated ZM global entry");
            }
            let sym = stream[offset];
            let f = u16::from_le_bytes([stream[offset + 1], stream[offset + 2]]);
            global_entries.push((sym, f));
            offset += 3;
        }
        let global_model = ContextTable::from_sparse_freqs(&global_entries);

        // 2. Read Context Models
        if offset >= stream.len() {
            return Err("Truncated ZM context count");
        }
        let num_contexts = stream[offset] as usize;
        offset += 1;

        let mut context_models: Vec<Option<ContextTable>> = vec![None; 256];
        for _ in 0..num_contexts {
            if offset + 3 > stream.len() {
                return Err("Truncated ZM context descriptor");
            }
            let ctx = stream[offset] as usize;
            let num_entries = u16::from_le_bytes([stream[offset + 1], stream[offset + 2]]) as usize;
            offset += 3;

            let mut entries = Vec::with_capacity(num_entries);
            for _ in 0..num_entries {
                if offset + 3 > stream.len() {
                    return Err("Truncated ZM context entry");
                }
                let sym = stream[offset];
                let f = u16::from_le_bytes([stream[offset + 1], stream[offset + 2]]);
                entries.push((sym, f));
                offset += 3;
            }
            context_models[ctx] = Some(ContextTable::from_sparse_freqs(&entries));
        }

        // 3. Decode rANS bitstream
        let payload_bytes = &stream[offset..];
        let num_words = payload_bytes.len() / 2;
        if num_words < 2 {
            return Err("Truncated ZM payload words");
        }

        let mut words = Vec::with_capacity(num_words);
        for chunk in payload_bytes.chunks_exact(2) {
            words.push(u16::from_le_bytes([chunk[0], chunk[1]]));
        }

        let mut word_idx = 0;
        let mut state = (words[0] as u32) | ((words[1] as u32) << 16);
        word_idx += 2;

        let scale_mask = M - 1;
        let mut decoded = Vec::with_capacity(orig_len);
        let mut ctx = 0usize;

        for _ in 0..orig_len {
            let model = match &context_models[ctx] {
                Some(m) => m,
                None => &global_model,
            };

            let slot = (state & scale_mask) as usize;
            let sym = model.slot_to_sym[slot];
            decoded.push(sym);

            let f = model.freqs[sym as usize];
            let c = model.cum_freqs[sym as usize];

            state = f * (state >> SCALE_BITS) + ((slot as u32) - c);

            while state < L && word_idx < num_words {
                state = (state << 16) | (words[word_idx] as u32);
                word_idx += 1;
            }

            ctx = sym as usize;
        }

        Ok(decoded)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_markov_invertible_text() {
        let text = b"The quick brown fox jumps over the lazy dog. To be or not to be, that is the question. \
                     Whether 'tis nobler in the mind to suffer the slings and arrows of outrageous fortune, \
                     or to take arms against a sea of troubles and by opposing end them.".repeat(10);
        let comp = MarkovRansEngine::compress(&text);
        let decomp = MarkovRansEngine::decompress(&comp).expect("Markov decompression failed");
        assert_eq!(text.to_vec(), decomp);
    }

    #[test]
    fn test_markov_compression_density() {
        let text = b"Structured Markov text test with strong conditional patterns: abcdefg abcdefg abcdefg.".repeat(50);
        let comp = MarkovRansEngine::compress(&text);
        assert!(comp.len() < text.len() / 3, "Markov compression should compress highly predictable text heavily");
        let decomp = MarkovRansEngine::decompress(&comp).expect("Decompression failed");
        assert_eq!(text.to_vec(), decomp);
    }
}
