use std::time::Instant;
use sha2::{Sha256, Digest};
use std::io::Read;
use std::path::Path;
use std::fs;
use flate2::read::ZlibEncoder;
use flate2::read::ZlibDecoder;
use flate2::Compression;

use crate::block::{ZenithBlockEngine, DEFAULT_BLOCK_SIZE};

#[derive(Clone, Debug)]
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

    pub fn load_directory_corpus(dir_path: &Path) -> std::io::Result<Vec<(String, Vec<u8>)>> {
        let mut files = Vec::new();
        if dir_path.is_dir() {
            let mut entries: Vec<_> = fs::read_dir(dir_path)?
                .filter_map(|e| e.ok())
                .collect();
            entries.sort_by_key(|e| e.file_name());

            for entry in entries {
                let path = entry.path();
                if path.is_file() {
                    let name = path.file_name().unwrap_or_default().to_string_lossy().to_string();
                    if let Ok(data) = fs::read(&path) {
                        files.push((name, data));
                    }
                }
            }
        }
        Ok(files)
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
        let ratio = n as f64 / comp_len.max(1) as f64;
        let savings = ((n as f64 - comp_len as f64) / n.max(1) as f64) * 100.0;

        let enc_sec = t_enc.as_secs_f64().max(1e-9);
        let dec_sec = t_dec.as_secs_f64().max(1e-9);

        BenchmarkResult {
            engine: "Zenith (Native)".to_string(),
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
            ratio: n as f64 / comp_len.max(1) as f64,
            savings_pct: ((n as f64 - comp_len as f64) / n.max(1) as f64) * 100.0,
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
            ratio: n as f64 / comp_len.max(1) as f64,
            savings_pct: ((n as f64 - comp_len as f64) / n.max(1) as f64) * 100.0,
            encode_time_ms: enc_sec * 1000.0,
            decode_time_ms: dec_sec * 1000.0,
            encode_mb_s: (n as f64 / (1024.0 * 1024.0)) / enc_sec,
            decode_mb_s: (n as f64 / (1024.0 * 1024.0)) / dec_sec,
            verified,
        }
    }

    pub fn bench_zstd(raw: &[u8]) -> BenchmarkResult {
        let orig_hash = Self::sha256(raw);
        let n = raw.len();

        let t0 = Instant::now();
        let comp = zstd::bulk::compress(raw, 19).unwrap_or_default();
        let t_enc = t0.elapsed();

        let t1 = Instant::now();
        let decomp = zstd::bulk::decompress(&comp, n).unwrap_or_default();
        let t_dec = t1.elapsed();

        let verified = orig_hash == Self::sha256(&decomp);
        let comp_len = comp.len();
        let enc_sec = t_enc.as_secs_f64().max(1e-9);
        let dec_sec = t_dec.as_secs_f64().max(1e-9);

        BenchmarkResult {
            engine: "Zstd (Level 19)".to_string(),
            orig_bytes: n,
            comp_bytes: comp_len,
            ratio: n as f64 / comp_len.max(1) as f64,
            savings_pct: ((n as f64 - comp_len as f64) / n.max(1) as f64) * 100.0,
            encode_time_ms: enc_sec * 1000.0,
            decode_time_ms: dec_sec * 1000.0,
            encode_mb_s: (n as f64 / (1024.0 * 1024.0)) / enc_sec,
            decode_mb_s: (n as f64 / (1024.0 * 1024.0)) / dec_sec,
            verified,
        }
    }

    pub fn bench_lzma(raw: &[u8]) -> BenchmarkResult {
        let orig_hash = Self::sha256(raw);
        let n = raw.len();

        let t0 = Instant::now();
        let mut comp = Vec::new();
        let _ = lzma_rs::lzma_compress(&mut &raw[..], &mut comp);
        let t_enc = t0.elapsed();

        let t1 = Instant::now();
        let mut decomp = Vec::new();
        let _ = lzma_rs::lzma_decompress(&mut &comp[..], &mut decomp);
        let t_dec = t1.elapsed();

        let verified = orig_hash == Self::sha256(&decomp);
        let comp_len = comp.len();
        let enc_sec = t_enc.as_secs_f64().max(1e-9);
        let dec_sec = t_dec.as_secs_f64().max(1e-9);

        BenchmarkResult {
            engine: "LZMA (7-Zip)".to_string(),
            orig_bytes: n,
            comp_bytes: comp_len,
            ratio: n as f64 / comp_len.max(1) as f64,
            savings_pct: ((n as f64 - comp_len as f64) / n.max(1) as f64) * 100.0,
            encode_time_ms: enc_sec * 1000.0,
            decode_time_ms: dec_sec * 1000.0,
            encode_mb_s: (n as f64 / (1024.0 * 1024.0)) / enc_sec,
            decode_mb_s: (n as f64 / (1024.0 * 1024.0)) / dec_sec,
            verified,
        }
    }

    pub fn run_corpus(corpus_title: &str, corpus: &[(String, Vec<u8>)], include_heavy: bool) {
        println!("==========================================================================================================");
        println!("LEADERBOARD: {} (Total items: {})", corpus_title, corpus.len());
        println!("==========================================================================================================");

        let mut total_orig = 0usize;
        let mut totals: std::collections::BTreeMap<String, (usize, f64, f64)> = std::collections::BTreeMap::new();

        for (name, data) in corpus {
            total_orig += data.len();
            println!("\n>>> DATASET: {} (Size: {} bytes)", name, data.len());
            println!("----------------------------------------------------------------------------------------------------------");
            println!("{:<20} | {:<10} | {:<8} | {:<10} | {:<12} | {:<12} | {:<8}",
                     "Engine", "Size (B)", "Ratio", "Savings %", "Enc (MB/s)", "Dec (MB/s)", "Verified");
            println!("----------------------------------------------------------------------------------------------------------");

            let mut results = Vec::new();
            results.push(Self::bench_zenith(data));
            results.push(Self::bench_zstd(data));
            results.push(Self::bench_zlib(data));
            results.push(Self::bench_brotli(data));
            if include_heavy {
                results.push(Self::bench_lzma(data));
            }

            for r in results {
                let v_str = if r.verified { "OK (Bit-Exact)" } else { "FAIL" };
                println!("{:<20} | {:<10} | {:<7.2}x | {:<9.1}% | {:<12.1} | {:<12.1} | {}",
                         r.engine, r.comp_bytes, r.ratio, r.savings_pct, r.encode_mb_s, r.decode_mb_s, v_str);

                let entry = totals.entry(r.engine.clone()).or_insert((0, 0.0, 0.0));
                entry.0 += r.comp_bytes;
                entry.1 += r.encode_time_ms;
                entry.2 += r.decode_time_ms;
            }
        }

        println!("\n==========================================================================================================");
        println!("CUMULATIVE SUITE SUMMARY: {}", corpus_title);
        println!("Total Original Bytes: {} bytes ({:.2} MB)", total_orig, total_orig as f64 / (1024.0 * 1024.0));
        println!("----------------------------------------------------------------------------------------------------------");
        println!("{:<20} | {:<12} | {:<8} | {:<10} | {:<14} | {:<14}",
                 "Engine", "Total (B)", "Ratio", "Savings %", "Total Enc (s)", "Total Dec (s)");
        println!("----------------------------------------------------------------------------------------------------------");

        for (engine, (comp_bytes, enc_ms, dec_ms)) in totals {
            let ratio = total_orig as f64 / comp_bytes.max(1) as f64;
            let savings = ((total_orig as f64 - comp_bytes as f64) / total_orig.max(1) as f64) * 100.0;
            println!("{:<20} | {:<12} | {:<7.2}x | {:<9.1}% | {:<14.2} | {:<14.2}",
                     engine, comp_bytes, ratio, savings, enc_ms / 1000.0, dec_ms / 1000.0);
        }
        println!("==========================================================================================================");
    }

    pub fn run_all() {
        let corpus = Self::generate_micro_corpus();
        Self::run_corpus("Synthetic Invariant Micro-Corpus", &corpus, true);
    }
}
