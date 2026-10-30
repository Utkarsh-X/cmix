use crate::rans::RansCoder;

pub struct ColumnarEngine;

impl ColumnarEngine {
    pub const CANDIDATE_STRIDES: [usize; 9] = [2, 3, 4, 6, 8, 12, 16, 24, 32];

    /// Probes data using the Autocorrelation Periodicity Detector (ACPD)
    /// to discover latent record/channel stride.
    pub fn detect_optimal_stride(data: &[u8]) -> (usize, f64) {
        let n = data.len();
        if n < 128 {
            return (1, 0.0);
        }

        let sample_len = n.min(16384);
        let sample = &data[..sample_len];

        let calc_delta_entropy = |stride: usize| -> f64 {
            let mut counts = [0u32; 256];
            let total = sample_len.saturating_sub(stride);
            if total == 0 {
                return 8.0;
            }
            for i in 0..total {
                let diff = sample[i + stride] ^ sample[i];
                counts[diff as usize] += 1;
            }
            let mut ent = 0.0f64;
            let tot_f = total as f64;
            for &c in &counts {
                if c > 0 {
                    let p = c as f64 / tot_f;
                    ent -= p * p.log2();
                }
            }
            ent
        };

        let base_ent = calc_delta_entropy(1);
        let mut best_stride = 1;
        let mut min_ent = base_ent;

        for &s in &Self::CANDIDATE_STRIDES {
            if s < sample_len / 4 {
                let ent = calc_delta_entropy(s);
                if ent < min_ent {
                    min_ent = ent;
                    best_stride = s;
                }
            }
        }

        let gain = base_ent - min_ent;
        if gain > 0.35 {
            (best_stride, gain)
        } else {
            (1, 0.0)
        }
    }

    pub fn transpose(data: &[u8], stride: usize) -> Vec<u8> {
        let n = data.len();
        let num_records = n / stride;
        let remainder = n % stride;
        let mut out = vec![0u8; n];

        for col in 0..stride {
            let dest_offset = col * num_records;
            for rec in 0..num_records {
                out[dest_offset + rec] = data[rec * stride + col];
            }
        }

        if remainder > 0 {
            let tail = num_records * stride;
            out[tail..].copy_from_slice(&data[tail..]);
        }

        out
    }

    pub fn inverse_transpose(data: &[u8], stride: usize) -> Vec<u8> {
        let n = data.len();
        let num_records = n / stride;
        let remainder = n % stride;
        let mut out = vec![0u8; n];

        for col in 0..stride {
            let src_offset = col * num_records;
            for rec in 0..num_records {
                out[rec * stride + col] = data[src_offset + rec];
            }
        }

        if remainder > 0 {
            let tail = num_records * stride;
            out[tail..].copy_from_slice(&data[tail..]);
        }

        out
    }

    pub fn delta_xor(data: &[u8], stride: usize) -> Vec<u8> {
        let n = data.len();
        let num_records = n / stride;
        let mut out = data.to_vec();

        for col in 0..stride {
            let offset = col * num_records;
            let mut prev = 0u8;
            for i in 0..num_records {
                let curr = out[offset + i];
                out[offset + i] = curr ^ prev;
                prev = curr;
            }
        }

        out
    }

    pub fn inverse_delta_xor(data: &[u8], stride: usize) -> Vec<u8> {
        let n = data.len();
        let num_records = n / stride;
        let mut out = data.to_vec();

        for col in 0..stride {
            let offset = col * num_records;
            let mut accum = 0u8;
            for i in 0..num_records {
                accum ^= out[offset + i];
                out[offset + i] = accum;
            }
        }

        out
    }

    /// Compresses a slice of bytes using Columnar Transposition + Delta XOR + rANS.
    pub fn compress(data: &[u8], forced_stride: Option<usize>) -> Vec<u8> {
        let n = data.len();
        if n == 0 {
            let mut out = b"ZC".to_vec();
            out.extend_from_slice(&0u32.to_le_bytes());
            return out;
        }

        let stride = match forced_stride {
            Some(s) => s.max(1),
            None => Self::detect_optimal_stride(data).0,
        };

        let transposed = Self::transpose(data, stride);
        let diff = Self::delta_xor(&transposed, stride);

        // Count byte frequencies
        let mut counts = [0u32; 256];
        for &b in &diff {
            counts[b as usize] += 1;
        }

        let non_zeros: Vec<usize> = counts
            .iter()
            .enumerate()
            .filter(|(_, &c)| c > 0)
            .map(|(i, _)| i)
            .collect();
        let num_active = non_zeros.len() as u16;

        let freqs = RansCoder::normalize_frequencies(&counts, 256);
        let symbols: Vec<usize> = diff.iter().map(|&b| b as usize).collect();
        let encoded = RansCoder::encode_static(&symbols, &freqs);

        // Header:
        // [Magic: 2B "ZC"] [Orig Len: 4B] [Stride: 1B] [Num Active: 2B]
        // [Active Freqs: Num Active * (1B sym + 2B freq)]
        // [Encoded payload]
        let mut out = Vec::with_capacity(n);
        out.extend_from_slice(b"ZC");
        out.extend_from_slice(&(n as u32).to_le_bytes());
        out.push(stride as u8);
        out.extend_from_slice(&num_active.to_le_bytes());

        for &sym in &non_zeros {
            out.push(sym as u8);
            out.extend_from_slice(&(freqs[sym] as u16).to_le_bytes());
        }

        out.extend_from_slice(&encoded);
        out
    }

    pub fn decompress(stream: &[u8]) -> Result<Vec<u8>, &'static str> {
        if stream.len() < 9 {
            return Err("Stream too short for ZC header");
        }
        if &stream[0..2] != b"ZC" {
            return Err("Invalid ZC magic");
        }

        let orig_len = u32::from_le_bytes([stream[2], stream[3], stream[4], stream[5]]) as usize;
        if orig_len == 0 {
            return Ok(Vec::new());
        }

        let stride = stream[6] as usize;
        let num_active = u16::from_le_bytes([stream[7], stream[8]]) as usize;

        let mut offset = 9;
        let mut freqs = vec![0u32; 256];
        for _ in 0..num_active {
            let sym = stream[offset] as usize;
            let f = u16::from_le_bytes([stream[offset + 1], stream[offset + 2]]) as u32;
            freqs[sym] = f;
            offset += 3;
        }

        let encoded = &stream[offset..];
        let decoded_syms = RansCoder::decode_static(encoded, orig_len, &freqs);
        let diff: Vec<u8> = decoded_syms.iter().map(|&s| s as u8).collect();

        let transposed = Self::inverse_delta_xor(&diff, stride);
        let orig = Self::inverse_transpose(&transposed, stride);

        Ok(orig)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_columnar_invertible() {
        let mut telemetry = Vec::new();
        for i in 0..500 {
            let ts = 1700000000u32 + i * 2;
            let v1 = (i as f32 * 0.1).sin() * 50.0;
            let v2 = (i as f32 * 0.1).cos() * 20.0;
            telemetry.extend_from_slice(&ts.to_le_bytes());
            telemetry.extend_from_slice(&v1.to_le_bytes());
            telemetry.extend_from_slice(&v2.to_le_bytes());
        }

        let (stride, gain) = ColumnarEngine::detect_optimal_stride(&telemetry);
        assert_eq!(stride, 12);
        assert!(gain > 1.0);

        let comp = ColumnarEngine::compress(&telemetry, None);
        let decomp = ColumnarEngine::decompress(&comp).expect("Decompression failed");
        assert_eq!(telemetry, decomp);
    }
}
