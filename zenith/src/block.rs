use rayon::prelude::*;
use crate::grammar::GrammarEngine;
use crate::columnar::ColumnarEngine;
use crate::bitplane::BitPlaneEngine;

pub const MAGIC: &[u8; 4] = b"ZNTH";
pub const VERSION: u8 = 1;
pub const DEFAULT_BLOCK_SIZE: usize = 128 * 1024; // 128 KB chunks

pub const MODE_RAW: u8 = 0;
pub const MODE_GRAMMAR: u8 = 1;
pub const MODE_COLUMNAR: u8 = 2;
pub const MODE_BITPLANE: u8 = 3;

pub struct ZenithBlockEngine;

impl ZenithBlockEngine {
    /// Computes Shannon entropy H0 in bits per byte.
    pub fn calculate_entropy(data: &[u8]) -> f64 {
        if data.is_empty() {
            return 0.0;
        }
        let mut counts = [0u32; 256];
        for &b in data {
            counts[b as usize] += 1;
        }
        let total = data.len() as f64;
        let mut ent = 0.0f64;
        for &c in &counts {
            if c > 0 {
                let p = c as f64 / total;
                ent -= p * p.log2();
            }
        }
        ent
    }

    /// Compresses a single block, dynamically selecting the optimal cascade strategy.
    pub fn compress_single_block(block: &[u8]) -> (u8, Vec<u8>) {
        let n = block.len();
        if n <= 16 {
            return (MODE_RAW, block.to_vec());
        }

        let ent = Self::calculate_entropy(block);
        if ent >= 7.96 && n > 256 {
            // High entropy random / encrypted stream: bypass to prevent expansion
            return (MODE_RAW, block.to_vec());
        }

        let mut best_mode = MODE_RAW;
        let mut best_payload = block.to_vec();
        let mut best_len = n;

        // Candidate 1: Strided Columnar
        let (stride, gain) = ColumnarEngine::detect_optimal_stride(block);
        if stride > 1 && gain > 0.35 {
            let cand = ColumnarEngine::compress(block, Some(stride));
            if cand.len() < best_len {
                best_len = cand.len();
                best_mode = MODE_COLUMNAR;
                best_payload = cand;
            }
        }

        // Candidate 2: Grammar DAG
        let cand_grammar = GrammarEngine::compress(block);
        if cand_grammar.len() < best_len {
            best_len = cand_grammar.len();
            best_mode = MODE_GRAMMAR;
            best_payload = cand_grammar;
        }

        // Candidate 3: Bit-Plane Transposition
        if best_len > n / 2 {
            let cand_bp = BitPlaneEngine::compress(block);
            if cand_bp.len() < best_len {
                best_mode = MODE_BITPLANE;
                best_payload = cand_bp;
            }
        }

        (best_mode, best_payload)
    }

    /// Decompresses a single block payload based on mode tag.
    pub fn decompress_single_block(mode: u8, payload: &[u8]) -> Result<Vec<u8>, &'static str> {
        match mode {
            MODE_RAW => Ok(payload.to_vec()),
            MODE_GRAMMAR => GrammarEngine::decompress(payload),
            MODE_COLUMNAR => ColumnarEngine::decompress(payload),
            MODE_BITPLANE => BitPlaneEngine::decompress(payload),
            _ => Err("Unknown block compression mode"),
        }
    }

    /// Compresses arbitrary input bytes in parallel across CPU cores using Rayon.
    pub fn compress_stream(data: &[u8], block_size: usize) -> Vec<u8> {
        let n = data.len();
        if n == 0 {
            let mut out = MAGIC.to_vec();
            out.push(VERSION);
            out.extend_from_slice(&0u32.to_le_bytes()); // orig_len
            out.extend_from_slice(&0u32.to_le_bytes()); // num_blocks
            return out;
        }

        let chunks: Vec<&[u8]> = data.chunks(block_size).collect();
        let num_blocks = chunks.len() as u32;

        // Parallel compression via Rayon
        let compressed_blocks: Vec<(u8, Vec<u8>)> = chunks
            .par_iter()
            .map(|chunk| Self::compress_single_block(chunk))
            .collect();

        // Stream Header:
        // [Magic: 4B "ZNTH"] [Version: 1B] [Orig Len: 8B] [Block Size: 4B] [Num Blocks: 4B]
        // For each block: [Mode: 1B] [Payload Len: 4B] [Payload]
        let mut out = Vec::with_capacity(n / 2 + 64);
        out.extend_from_slice(MAGIC);
        out.push(VERSION);
        out.extend_from_slice(&(n as u64).to_le_bytes());
        out.extend_from_slice(&(block_size as u32).to_le_bytes());
        out.extend_from_slice(&num_blocks.to_le_bytes());

        for (mode, payload) in &compressed_blocks {
            out.push(*mode);
            out.extend_from_slice(&(payload.len() as u32).to_le_bytes());
            out.extend_from_slice(payload);
        }

        out
    }

    /// Decompresses a ZNTH stream in parallel across CPU cores.
    pub fn decompress_stream(stream: &[u8]) -> Result<Vec<u8>, &'static str> {
        if stream.len() < 21 {
            return Err("Stream too short for ZNTH header");
        }
        if &stream[0..4] != MAGIC {
            return Err("Invalid ZNTH magic header");
        }

        let version = stream[4];
        if version != VERSION {
            return Err("Unsupported ZNTH version");
        }

        let orig_len = u64::from_le_bytes([
            stream[5], stream[6], stream[7], stream[8], stream[9], stream[10], stream[11], stream[12],
        ]) as usize;
        if orig_len == 0 {
            return Ok(Vec::new());
        }

        let _block_size = u32::from_le_bytes([stream[13], stream[14], stream[15], stream[16]]) as usize;
        let num_blocks = u32::from_le_bytes([stream[17], stream[18], stream[19], stream[20]]) as usize;

        let mut offset = 21;
        let mut block_descriptors = Vec::with_capacity(num_blocks);

        for _ in 0..num_blocks {
            if offset >= stream.len() {
                return Err("Unexpected EOF reading block header");
            }
            let mode = stream[offset];
            offset += 1;
            let payload_len = u32::from_le_bytes([
                stream[offset], stream[offset + 1], stream[offset + 2], stream[offset + 3],
            ]) as usize;
            offset += 4;
            let payload = &stream[offset..offset + payload_len];
            offset += payload_len;
            block_descriptors.push((mode, payload));
        }

        // Parallel decompression via Rayon
        let decompressed_blocks: Result<Vec<Vec<u8>>, &'static str> = block_descriptors
            .par_iter()
            .map(|&(mode, payload)| Self::decompress_single_block(mode, payload))
            .collect();

        let blocks = decompressed_blocks?;
        let mut out = Vec::with_capacity(orig_len);
        for b in blocks {
            out.extend_from_slice(&b);
        }

        Ok(out)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_stream_invertible() {
        let mut corpus = Vec::new();
        for _ in 0..20 {
            corpus.extend_from_slice(b"{\"timestamp\": 1700000000, \"metric\": 98.6, \"status\": \"ACTIVE\"}\n");
        }
        let comp = ZenithBlockEngine::compress_stream(&corpus, 256);
        let decomp = ZenithBlockEngine::decompress_stream(&comp).expect("Stream decompression failed");
        assert_eq!(corpus, decomp);
    }
}
