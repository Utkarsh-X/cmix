use std::collections::HashMap;
use crate::rans::RansCoder;

pub struct GrammarEngine;

impl GrammarEngine {
    pub const MAX_RULES: usize = 2000;

    /// Induces a hierarchical grammar (Straight-Line Program DAG) from raw bytes.
    pub fn induce_grammar(data: &[u8], max_rules: usize) -> (Vec<u32>, Vec<(u32, u32)>) {
        if data.len() < 8 {
            return (data.iter().map(|&b| b as u32).collect(), Vec::new());
        }

        let mut tokens: Vec<u32> = data.iter().map(|&b| b as u32).collect();
        let mut rules: Vec<(u32, u32)> = Vec::new();
        let mut next_rule_id = 256u32;

        while rules.len() < max_rules {
            let n = tokens.len();
            if n < 4 {
                break;
            }

            // Count adjacent pairs
            let mut pair_counts: HashMap<(u32, u32), u32> = HashMap::with_capacity(n / 2);
            for i in 0..(n - 1) {
                let p = (tokens[i], tokens[i + 1]);
                *pair_counts.entry(p).or_insert(0) += 1;
            }

            if pair_counts.is_empty() {
                break;
            }

            let mut best_pair = (0, 0);
            let mut best_count = 0;
            for (&pair, &count) in &pair_counts {
                if count > best_count {
                    best_count = count;
                    best_pair = pair;
                }
            }

            if best_count < 2 {
                break;
            }

            if best_count == 2 && rules.len() > 100 {
                break;
            }

            let rule_id = next_rule_id;
            next_rule_id += 1;
            rules.push(best_pair);

            let mut new_tokens = Vec::with_capacity(n);
            let mut i = 0;
            while i < n {
                if i < n - 1 && (tokens[i], tokens[i + 1]) == best_pair {
                    new_tokens.push(rule_id);
                    i += 2;
                } else {
                    new_tokens.push(tokens[i]);
                    i += 1;
                }
            }

            tokens = new_tokens;
        }

        (tokens, rules)
    }

    /// Compresses a slice of bytes using Straight-Line Program DAG + rANS.
    pub fn compress(data: &[u8]) -> Vec<u8> {
        let n = data.len();
        if n == 0 {
            let mut out = b"ZG".to_vec();
            out.extend_from_slice(&0u32.to_le_bytes());
            return out;
        }

        let (tokens, rules) = Self::induce_grammar(data, Self::MAX_RULES);
        let num_rules = rules.len() as u16;
        let num_tokens = tokens.len() as u32;

        // Bit-pack rules
        let max_val = 256 + rules.len() as u32;
        let bits_per_sym = (32 - max_val.leading_zeros()).max(1) as u8;

        let mut bit_buf = 0u64;
        let mut bit_count = 0u8;
        let mut packed_rules = Vec::new();

        for &(left, right) in &rules {
            for &sym in &[left, right] {
                bit_buf = (bit_buf << bits_per_sym) | (sym as u64);
                bit_count += bits_per_sym;
                while bit_count >= 8 {
                    bit_count -= 8;
                    packed_rules.push(((bit_buf >> bit_count) & 0xFF) as u8);
                    bit_buf &= (1 << bit_count) - 1;
                }
            }
        }
        if bit_count > 0 {
            packed_rules.push(((bit_buf << (8 - bit_count)) & 0xFF) as u8);
        }

        // Remap start tokens into compact alphabet [0..K-1]
        let mut unique_tokens = tokens.clone();
        unique_tokens.sort_unstable();
        unique_tokens.dedup();
        let k = unique_tokens.len();

        let mut token_to_idx = HashMap::with_capacity(k);
        for (idx, &t) in unique_tokens.iter().enumerate() {
            token_to_idx.insert(t, idx);
        }

        let remapped_tokens: Vec<usize> = tokens.iter().map(|t| token_to_idx[t]).collect();
        let mut counts = vec![0u32; k];
        for &idx in &remapped_tokens {
            counts[idx] += 1;
        }

        let freqs = RansCoder::normalize_frequencies(&counts, k);
        let encoded_tokens = RansCoder::encode_static(&remapped_tokens, &freqs);

        // Header serialization:
        // [Magic: 2B "ZG"] [Orig Len: 4B] [Num Rules: 2B] [Num Start Tokens: 4B]
        // [Bits Per Sym: 1B] [Packed Rules Len: 2B] [K: 2B]
        // [Unique Tokens: K * 2B] [Freqs: K * 2B] [Packed Rules] [Encoded Tokens]
        let mut out = Vec::with_capacity(data.len());
        out.extend_from_slice(b"ZG");
        out.extend_from_slice(&(n as u32).to_le_bytes());
        out.extend_from_slice(&num_rules.to_le_bytes());
        out.extend_from_slice(&num_tokens.to_le_bytes());
        out.push(bits_per_sym);
        out.extend_from_slice(&(packed_rules.len() as u16).to_le_bytes());
        out.extend_from_slice(&(k as u16).to_le_bytes());

        for &t in &unique_tokens {
            out.extend_from_slice(&(t as u16).to_le_bytes());
        }
        for &f in &freqs {
            out.extend_from_slice(&(f as u16).to_le_bytes());
        }

        out.extend_from_slice(&packed_rules);
        out.extend_from_slice(&encoded_tokens);
        out
    }

    /// Decompresses a ZG stream back into original bytes.
    pub fn decompress(stream: &[u8]) -> Result<Vec<u8>, &'static str> {
        if stream.len() < 17 {
            return Err("Stream too short for ZG header");
        }
        if &stream[0..2] != b"ZG" {
            return Err("Invalid ZG magic");
        }

        let orig_len = u32::from_le_bytes([stream[2], stream[3], stream[4], stream[5]]) as usize;
        if orig_len == 0 {
            return Ok(Vec::new());
        }

        let num_rules = u16::from_le_bytes([stream[6], stream[7]]) as usize;
        let num_tokens = u32::from_le_bytes([stream[8], stream[9], stream[10], stream[11]]) as usize;
        let bits_per_sym = stream[12];
        let packed_rules_len = u16::from_le_bytes([stream[13], stream[14]]) as usize;
        let k = u16::from_le_bytes([stream[15], stream[16]]) as usize;

        let mut offset = 17;
        let mut unique_tokens = Vec::with_capacity(k);
        for _ in 0..k {
            let t = u16::from_le_bytes([stream[offset], stream[offset + 1]]) as u32;
            unique_tokens.push(t);
            offset += 2;
        }

        let mut freqs = Vec::with_capacity(k);
        for _ in 0..k {
            let f = u16::from_le_bytes([stream[offset], stream[offset + 1]]) as u32;
            freqs.push(f);
            offset += 2;
        }

        let packed_rules = &stream[offset..offset + packed_rules_len];
        offset += packed_rules_len;

        // Unpack rules
        let mut rules = Vec::with_capacity(num_rules);
        if num_rules > 0 {
            let total_syms = num_rules * 2;
            let mut unpacked = Vec::with_capacity(total_syms);
            let mut bit_buf = 0u64;
            let mut bit_count = 0u8;
            let mut byte_idx = 0;
            let mask = (1u64 << bits_per_sym) - 1;

            for _ in 0..total_syms {
                while bit_count < bits_per_sym && byte_idx < packed_rules.len() {
                    bit_buf = (bit_buf << 8) | (packed_rules[byte_idx] as u64);
                    byte_idx += 1;
                    bit_count += 8;
                }
                bit_count -= bits_per_sym;
                let sym = ((bit_buf >> bit_count) & mask) as u32;
                unpacked.push(sym);
            }

            for i in 0..num_rules {
                rules.push((unpacked[2 * i], unpacked[2 * i + 1]));
            }
        }

        // Decode start tokens
        let encoded_tokens = &stream[offset..];
        let remapped = RansCoder::decode_static(encoded_tokens, num_tokens, &freqs);
        let start_tokens: Vec<u32> = remapped.iter().map(|&idx| unique_tokens[idx]).collect();

        // Expand grammar
        let mut out = Vec::with_capacity(orig_len);
        let mut stack = Vec::with_capacity(orig_len);
        for &tok in start_tokens.iter().rev() {
            stack.push(tok);
        }

        while let Some(sym) = stack.pop() {
            if sym < 256 {
                out.push(sym as u8);
            } else {
                let rule_idx = (sym - 256) as usize;
                let (left, right) = rules[rule_idx];
                stack.push(right);
                stack.push(left);
            }
        }

        Ok(out)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_grammar_invertible() {
        let raw = b"the quick brown fox jumps over the lazy dog. the quick brown fox jumps over the lazy dog. ".repeat(10);
        let comp = GrammarEngine::compress(&raw);
        let decomp = GrammarEngine::decompress(&comp).expect("Decompression failed");
        assert_eq!(raw, decomp);
    }
}
