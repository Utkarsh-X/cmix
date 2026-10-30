use std::time::Instant;
use sha2::{Sha256, Digest};
use std::io::Read;
use flate2::read::ZlibEncoder;
use flate2::read::ZlibDecoder;
use flate2::Compression;

use crate::block::{ZenithBlockEngine, DEFAULT_BLOCK_SIZE};

pub struct BenchmarkResult {
    pub engine: String,
    pub orig_bytes: usize,
    pub comp_bytes: usize,
    pub ratio: f64,
    pub savings_pct: f64,
    pub encode_time_ms: f64,
    pub decode_time_ms: f64,
    pub encode_mb_s: f64,
    pub decode_mb_s: f64,
    pub verified: bool,
}

pub struct BenchmarkHarness;

impl BenchmarkHarness {
    pub fn sha256(data: &[u8]) -> String {
        let mut hasher = Sha256::new();
        hasher.update(data);
        format!("{:x}", hasher.finalize())
    }

    pub fn generate_micro_corpus() -> Vec<(String, Vec<u8>)> {
        let mut corpus = Vec::new();

        // 1. Structured JSON
        let mut json = String::new();
        for i in 0..150 {
            json.push_str(&format!(
                "{{\"id\": {}, \"user\": \"agent_{}@cluster.internal\", \"action\": \"LLM_INFERENCE_REQUEST\", \"timestamp\": {}, \"status\": 200}}\n",
                i, i % 20, 1700000000 + i * 5
            ));
        }
        corpus.push(("1. Structured JSON".to_string(), json.into_bytes()));

        // 2. Natural Language Prose
        let prose = "Lossless data compression algorithms exploit statistical redundancy to represent information using fewer bits. In information theory, the fundamental theoretical bound is given by Shannon entropy. By integrating multi-scale grammar induction, strided columnar periodicity, and Asymmetric Numeral Systems, next-generation architectures break beyond classical sliding-window limits.\n".repeat(20);
        corpus.push(("2. Natural Language Text".to_string(), prose.into_bytes()));

        // 3. DNA Genomic Sequence
        let motif_a = "ATGCGATCGATCGATC";
        let motif_b = "CGATCGTAGCTAGCTA";
        let dna = (motif_a.repeat(8) + &motif_b.repeat(6)).repeat(15);
        corpus.push(("3. DNA Genomic Sequence".to_string(), dna.into_bytes()));

        // 4. Scientific Telemetry (32-bit floats & timestamps)
        let mut telemetry = Vec::new();
        for i in 0..1000 {
            let ts = 1700000000u32 + i * 2;
            let v1 = (i as f32 * 0.05).sin() * 45.0 + 100.0;
            let v2 = (i as f32 * 0.05).cos() * 12.0;
            telemetry.extend_from_slice(&ts.to_le_bytes());
            telemetry.extend_from_slice(&v1.to_le_bytes());
            telemetry.extend_from_slice(&v2.to_le_bytes());
        }
        corpus.push(("4. Scientific Telemetry (Floats)".to_string(), telemetry));

        // 5. Binary Bytecode (x86 idioms)
        let mut bytecode = Vec::new();
        for _ in 0..200 {
            bytecode.extend_from_slice(b"\xB8\x00\x10\x00\x00\x50\xE8\x20\x04\x00\x00\x83\xC4\x04\xC3");
            bytecode.extend_from_slice(b"\x90\x90\x90\x90");
        }
        corpus.push(("5. Binary Bytecode".to_string(), bytecode));

        // 6. High-Entropy Noise
        let mut noise = vec![0u8; 2048];
        let mut state = 123456789u64;
        for b in &mut noise {
            state ^= state << 13;
            state ^= state >> 7;
            state ^= state << 17;
            *b = (state & 0xFF) as u8;
        }
        corpus.push(("6. High-Entropy Noise".to_string(), noise));

        corpus
    }

    pub fn bench_zenith(raw: &[u8]) -> BenchmarkResult {
        let orig_hash = Self::sha256(raw);
        let n = raw.len();

        let t0 = Instant::now();
        let comp = ZenithBlockEngine::compress_stream(raw, DEFAULT_BLOCK_SIZE);
        let t_enc = t0.elapsed();

        let t1 = Instant::now();
        let decomp = ZenithBlockEngine::decompress_stream(&comp).unwrap_or_default();
        let t_dec = t1.elapsed();

        let dec_hash = Self::sha256(&decomp);
        let verified = orig_hash == dec_hash;

        let comp_len = comp.len();
        let ratio = n as f64 / comp_len as f64;
        let savings = ((n as f64 - comp_len as f64) / n as f64) * 100.0;

        let enc_sec = t_enc.as_secs_f64().max(1e-9);
        let dec_sec = t_dec.as_secs_f64().max(1e-9);

        BenchmarkResult {
            engine: "Zenith (Native Rust)".to_string(),
            orig_bytes: n,
            comp_bytes: comp_len,
            ratio,
            savings_pct: savings,
            encode_time_ms: enc_sec * 1000.0,
            decode_time_ms: dec_sec * 1000.0,
            encode_mb_s: (n as f64 / (1024.0 * 1024.0)) / enc_sec,
            decode_mb_s: (n as f64 / (1024.0 * 1024.0)) / dec_sec,
            verified,
        }
    }

    pub fn bench_zlib(raw: &[u8]) -> BenchmarkResult {
        let orig_hash = Self::sha256(raw);
        let n = raw.len();

        let t0 = Instant::now();
        let mut encoder = ZlibEncoder::new(raw, Compression::best());
        let mut comp = Vec::new();
        encoder.read_to_end(&mut comp).unwrap_or(0);
        let t_enc = t0.elapsed();

        let t1 = Instant::now();
        let mut decoder = ZlibDecoder::new(&comp[..]);
        let mut decomp = Vec::new();
        decoder.read_to_end(&mut decomp).unwrap_or(0);
        let t_dec = t1.elapsed();

        let verified = orig_hash == Self::sha256(&decomp);
        let comp_len = comp.len();
        let enc_sec = t_enc.as_secs_f64().max(1e-9);
        let dec_sec = t_dec.as_secs_f64().max(1e-9);

        BenchmarkResult {
            engine: "zlib (Deflate L9)".to_string(),
            orig_bytes: n,
            comp_bytes: comp_len,
            ratio: n as f64 / comp_len as f64,
            savings_pct: ((n as f64 - comp_len as f64) / n as f64) * 100.0,
            encode_time_ms: enc_sec * 1000.0,
            decode_time_ms: dec_sec * 1000.0,
            encode_mb_s: (n as f64 / (1024.0 * 1024.0)) / enc_sec,
            decode_mb_s: (n as f64 / (1024.0 * 1024.0)) / dec_sec,
            verified,
        }
    }

    pub fn bench_brotli(raw: &[u8]) -> BenchmarkResult {
        let orig_hash = Self::sha256(raw);
        let n = raw.len();

        let t0 = Instant::now();
        let mut comp = Vec::new();
        brotli::BrotliCompress(&mut &raw[..], &mut comp, &brotli::enc::BrotliEncoderParams {
            quality: 11,
            ..Default::default()
        }).unwrap_or(0);
        let t_enc = t0.elapsed();

        let t1 = Instant::now();
        let mut decomp = Vec::new();
        let _ = brotli::BrotliDecompress(&mut &comp[..], &mut decomp);
        let t_dec = t1.elapsed();

        let verified = orig_hash == Self::sha256(&decomp);
        let comp_len = comp.len();
        let enc_sec = t_enc.as_secs_f64().max(1e-9);
        let dec_sec = t_dec.as_secs_f64().max(1e-9);

        BenchmarkResult {
            engine: "Brotli (Q11)".to_string(),
            orig_bytes: n,
            comp_bytes: comp_len,
            ratio: n as f64 / comp_len as f64,
            savings_pct: ((n as f64 - comp_len as f64) / n as f64) * 100.0,
            encode_time_ms: enc_sec * 1000.0,
            decode_time_ms: dec_sec * 1000.0,
            encode_mb_s: (n as f64 / (1024.0 * 1024.0)) / enc_sec,
            decode_mb_s: (n as f64 / (1024.0 * 1024.0)) / dec_sec,
            verified,
        }
    }

    pub fn run_all() {
        let corpus = Self::generate_micro_corpus();

        println!("==========================================================================================================");
        println!("ZENITH NATIVE RUST ENGINE: LIVING BENCHMARK LEADERBOARD");
        println!("==========================================================================================================");

        for (name, data) in &corpus {
            println!("\n>>> DATASET: {} (Size: {} bytes)", name, data.len());
            println!("----------------------------------------------------------------------------------------------------------");
            println!("{:<24} | {:<10} | {:<8} | {:<10} | {:<12} | {:<12} | {:<8}",
                     "Engine", "Size (B)", "Ratio", "Savings %", "Enc (MB/s)", "Dec (MB/s)", "Verified");
            println!("----------------------------------------------------------------------------------------------------------");

            let r_zenith = Self::bench_zenith(data);
            let r_zlib = Self::bench_zlib(data);
            let r_brotli = Self::bench_brotli(data);

            for r in &[r_zenith, r_zlib, r_brotli] {
                let v_str = if r.verified { "OK (Bit-Exact)" } else { "FAIL" };
                println!("{:<24} | {:<10} | {:<7.2}x | {:<9.1}% | {:<12.1} | {:<12.1} | {}",
                         r.engine, r.comp_bytes, r.ratio, r.savings_pct, r.encode_mb_s, r.decode_mb_s, v_str);
            }
        }
        println!("\n==========================================================================================================");
    }
}
