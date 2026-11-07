/// High-Performance 32-bit Range Asymmetric Numeral Systems (rANS) in Pure Rust.
///
/// Implements power-of-two normalized (M = 4096) fractional bit packing
/// with 16-bit word streaming. Fully branchless and division-free during decoding.

pub const SCALE_BITS: u32 = 12;
pub const M: u32 = 1 << SCALE_BITS; // 4096
pub const L: u32 = 1 << 16;         // 65536 (2^16 lower bound)

pub struct RansCoder;

impl RansCoder {
    /// Normalizes arbitrary symbol counts so that sum(freqs) == M (4096),
    /// ensuring every non-zero symbol has a frequency >= 1.
    pub fn normalize_frequencies(counts: &[u32], alphabet_size: usize) -> Vec<u32> {
        assert_eq!(counts.len(), alphabet_size);
        let total_count: u64 = counts.iter().map(|&c| c as u64).sum();
        if total_count == 0 {
            let base = M / (alphabet_size as u32);
            let rem = M % (alphabet_size as u32);
            return (0..alphabet_size)
                .map(|i| base + if (i as u32) < rem { 1 } else { 0 })
                .collect();
        }

        let non_zeros: Vec<usize> = counts
            .iter()
            .enumerate()
            .filter(|(_, &c)| c > 0)
            .map(|(i, _)| i)
            .collect();
        let num_active = non_zeros.len() as u32;

        let mut freqs = vec![0u32; alphabet_size];
        if num_active >= M {
            for &idx in &non_zeros[..M as usize] {
                freqs[idx] = 1;
            }
            return freqs;
        }

        let available = M - num_active;
        for &idx in &non_zeros {
            let alloc = ((counts[idx] as u64 * available as u64) / total_count) as u32;
            freqs[idx] = 1 + alloc;
        }

        let current_sum: u32 = freqs.iter().sum();
        let mut diff = M as i64 - current_sum as i64;

        if diff > 0 {
            let mut sorted = non_zeros.clone();
            sorted.sort_by_key(|&idx| std::cmp::Reverse(counts[idx]));
            for i in 0..(diff as usize) {
                freqs[sorted[i % sorted.len()]] += 1;
            }
        } else if diff < 0 {
            let mut sorted = non_zeros.clone();
            sorted.sort_by_key(|&idx| std::cmp::Reverse(freqs[idx]));
            let mut idx = 0;
            while diff < 0 {
                let target = sorted[idx % sorted.len()];
                if freqs[target] > 1 {
                    freqs[target] -= 1;
                    diff += 1;
                }
                idx += 1;
            }
        }

        assert_eq!(freqs.iter().sum::<u32>(), M);
        freqs
    }

    /// Builds cumulative frequency table and decode lookup table.
    pub fn build_tables(freqs: &[u32]) -> (Vec<u32>, Vec<usize>) {
        let num_symbols = freqs.len();
        let mut cum_freqs = vec![0u32; num_symbols + 1];
        for i in 0..num_symbols {
            cum_freqs[i + 1] = cum_freqs[i] + freqs[i];
        }

        let mut slot_to_sym = vec![0usize; M as usize];
        for s in 0..num_symbols {
            let start = cum_freqs[s] as usize;
            let end = cum_freqs[s + 1] as usize;
            for slot in start..end {
                slot_to_sym[slot] = s;
            }
        }

        (cum_freqs, slot_to_sym)
    }

    /// Encodes a sequence of symbols (processed in reverse order) into bytes.
    pub fn encode_static(symbols: &[usize], freqs: &[u32]) -> Vec<u8> {
        let (cum_freqs, _) = Self::build_tables(freqs);
        let mut state = L;
        let mut out_words: Vec<u16> = Vec::with_capacity(symbols.len() * 2);

        for &s in symbols.iter().rev() {
            let f = freqs[s];
            let c = cum_freqs[s];

            let max_x = (((L >> SCALE_BITS) as u64) << 16) * (f as u64);
            while (state as u64) >= max_x {
                out_words.push((state & 0xFFFF) as u16);
                state >>= 16;
            }

            state = ((state / f) << SCALE_BITS) + (state % f) + c;
        }

        // Flush 32-bit state: high word then low word so low comes first when reversed
        out_words.push(((state >> 16) & 0xFFFF) as u16);
        out_words.push((state & 0xFFFF) as u16);
        out_words.reverse();

        let mut bytes = Vec::with_capacity(out_words.len() * 2);
        for &w in &out_words {
            bytes.extend_from_slice(&w.to_le_bytes());
        }
        bytes
    }

    /// Decodes num_symbols from the rANS bitstream.
    pub fn decode_static(data: &[u8], num_symbols: usize, freqs: &[u32]) -> Vec<usize> {
        let (cum_freqs, slot_to_sym) = Self::build_tables(freqs);
        let num_words = data.len() / 2;
        let mut words = Vec::with_capacity(num_words);
        for chunk in data.chunks_exact(2) {
            words.push(u16::from_le_bytes([chunk[0], chunk[1]]));
        }

        let mut word_idx = 0;
        let mut state = (words[0] as u32) | ((words[1] as u32) << 16);
        word_idx += 2;

        let scale_mask = M - 1;
        let mut decoded = Vec::with_capacity(num_symbols);

        for _ in 0..num_symbols {
            let slot = (state & scale_mask) as usize;
            let s = slot_to_sym[slot];
            decoded.push(s);

            let f = freqs[s];
            let c = cum_freqs[s];

            state = f * (state >> SCALE_BITS) + ((slot as u32) - c);

            while state < L && word_idx < num_words {
                state = (state << 16) | (words[word_idx] as u32);
                word_idx += 1;
            }
        }

        decoded
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_rans_invertible() {
        let symbols = vec![0, 1, 2, 0, 0, 1, 3, 2, 0, 1, 0, 0, 2];
        let mut counts = vec![0u32; 4];
        for &s in &symbols {
            counts[s] += 1;
        }
        let freqs = RansCoder::normalize_frequencies(&counts, 4);
        let encoded = RansCoder::encode_static(&symbols, &freqs);
        let decoded = RansCoder::decode_static(&encoded, symbols.len(), &freqs);
        assert_eq!(symbols, decoded);
    }
}
