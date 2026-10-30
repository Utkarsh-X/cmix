use crate::rans::RansCoder;

pub struct BitPlaneEngine;

impl BitPlaneEngine {
    pub fn transpose(data: &[u8]) -> [Vec<u8>; 8] {
        let n = data.len();
        let plane_len = (n + 7) / 8;
        let mut planes = [
            vec![0u8; plane_len],
            vec![0u8; plane_len],
            vec![0u8; plane_len],
            vec![0u8; plane_len],
            vec![0u8; plane_len],
            vec![0u8; plane_len],
            vec![0u8; plane_len],
            vec![0u8; plane_len],
        ];

        for (byte_idx, &b) in data.iter().enumerate() {
            let target_byte = byte_idx / 8;
            let target_bit = byte_idx % 8;
            for p in 0..8 {
                let bit = (b >> p) & 1;
                if bit == 1 {
                    planes[p][target_byte] |= 1 << target_bit;
                }
            }
        }

        planes
    }

    pub fn inverse_transpose(planes: &[Vec<u8>; 8], orig_len: usize) -> Vec<u8> {
        let mut out = vec![0u8; orig_len];
        for byte_idx in 0..orig_len {
            let target_byte = byte_idx / 8;
            let target_bit = byte_idx % 8;
            let mut val = 0u8;
            for p in 0..8 {
                let bit = (planes[p][target_byte] >> target_bit) & 1;
                val |= bit << p;
            }
            out[byte_idx] = val;
        }
        out
    }

    pub fn delta_xor(plane: &[u8]) -> Vec<u8> {
        let mut res = vec![0u8; plane.len()];
        let mut prev = 0u8;
        for i in 0..plane.len() {
            let curr = plane[i];
            res[i] = curr ^ prev;
            prev = curr;
        }
        res
    }

    pub fn inverse_delta_xor(plane: &[u8]) -> Vec<u8> {
        let mut res = vec![0u8; plane.len()];
        let mut accum = 0u8;
        for i in 0..plane.len() {
            accum ^= plane[i];
            res[i] = accum;
        }
        res
    }

    pub fn compress(data: &[u8]) -> Vec<u8> {
        let n = data.len();
        if n == 0 {
            let mut out = b"ZB".to_vec();
            out.extend_from_slice(&0u32.to_le_bytes());
            return out;
        }

        let planes = Self::transpose(data);
        let mut out = Vec::with_capacity(n);
        out.extend_from_slice(b"ZB");
        out.extend_from_slice(&(n as u32).to_le_bytes());

        for p in 0..8 {
            let diff = Self::delta_xor(&planes[p]);
            if diff.iter().all(|&b| b == 0) {
                out.push(0); // Mode 0: all zero plane
                continue;
            }

            let mut counts = [0u32; 256];
            for &b in &diff {
                counts[b as usize] += 1;
            }

            let non_zeros: Vec<usize> = counts.iter().enumerate().filter(|(_, &c)| c > 0).map(|(i, _)| i).collect();
            let freqs = RansCoder::normalize_frequencies(&counts, 256);
            let symbols: Vec<usize> = diff.iter().map(|&b| b as usize).collect();
            let encoded = RansCoder::encode_static(&symbols, &freqs);

            out.push(2); // Mode 2: rANS encoded
            out.extend_from_slice(&(diff.len() as u32).to_le_bytes());
            out.extend_from_slice(&(encoded.len() as u32).to_le_bytes());
            out.extend_from_slice(&(non_zeros.len() as u16).to_le_bytes());

            for &sym in &non_zeros {
                out.push(sym as u8);
                out.extend_from_slice(&(freqs[sym] as u16).to_le_bytes());
            }

            out.extend_from_slice(&encoded);
        }

        out
    }

    pub fn decompress(stream: &[u8]) -> Result<Vec<u8>, &'static str> {
        if stream.len() < 6 {
            return Err("Stream too short for ZB header");
        }
        if &stream[0..2] != b"ZB" {
            return Err("Invalid ZB magic");
        }

        let orig_len = u32::from_le_bytes([stream[2], stream[3], stream[4], stream[5]]) as usize;
        if orig_len == 0 {
            return Ok(Vec::new());
        }

        let plane_byte_len = (orig_len + 7) / 8;
        let mut planes: [Vec<u8>; 8] = Default::default();
        let mut offset = 6;

        for p in 0..8 {
            let mode = stream[offset];
            offset += 1;

            if mode == 0 {
                planes[p] = vec![0u8; plane_byte_len];
            } else if mode == 2 {
                let diff_len = u32::from_le_bytes([stream[offset], stream[offset + 1], stream[offset + 2], stream[offset + 3]]) as usize;
                offset += 4;
                let enc_len = u32::from_le_bytes([stream[offset], stream[offset + 1], stream[offset + 2], stream[offset + 3]]) as usize;
                offset += 4;
                let num_active = u16::from_le_bytes([stream[offset], stream[offset + 1]]) as usize;
                offset += 2;

                let mut freqs = vec![0u32; 256];
                for _ in 0..num_active {
                    let sym = stream[offset] as usize;
                    let f = u16::from_le_bytes([stream[offset + 1], stream[offset + 2]]) as u32;
                    freqs[sym] = f;
                    offset += 3;
                }

                let encoded = &stream[offset..offset + enc_len];
                offset += enc_len;

                let decoded_syms = RansCoder::decode_static(encoded, diff_len, &freqs);
                let diff: Vec<u8> = decoded_syms.iter().map(|&s| s as u8).collect();
                planes[p] = Self::inverse_delta_xor(&diff);
            } else {
                return Err("Unsupported bitplane mode");
            }
        }

        Ok(Self::inverse_transpose(&planes, orig_len))
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_bitplane_invertible() {
        let mut data = vec![0xAAu8; 1000];
        for i in (0..1000).step_by(15) {
            data[i] = 0xAB;
        }
        let comp = BitPlaneEngine::compress(&data);
        let decomp = BitPlaneEngine::decompress(&comp).expect("Bitplane decompression failed");
        assert_eq!(data, decomp);
    }

    #[test]
    fn test_bitplane_all_256_symbols_active() {
        let mut data = Vec::with_capacity(2048);
        for _ in 0..8 {
            for b in 0..=255u8 {
                data.push(b);
            }
        }
        let comp = BitPlaneEngine::compress(&data);
        let decomp = BitPlaneEngine::decompress(&comp).expect("Bitplane decompression failed with 256 symbols");
        assert_eq!(data, decomp);
    }
}
