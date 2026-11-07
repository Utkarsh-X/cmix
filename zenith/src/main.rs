pub mod rans;
pub mod grammar;
pub mod columnar;
pub mod bitplane;
pub mod markov;
pub mod context_mixer;
pub mod block;
pub mod benchmark;

use clap::{Parser, Subcommand};
use std::fs;
use std::path::PathBuf;
use std::time::Instant;

use block::ZenithBlockEngine;
use columnar::ColumnarEngine;
use benchmark::BenchmarkHarness;

#[derive(Parser)]
#[command(name = "zenith")]
#[command(about = "Zenith: High-Ratio Balanced Lossless Compression Engine", long_about = None)]
#[command(version = "0.1.0")]
struct Cli {
    #[command(subcommand)]
    command: Commands,
}

#[derive(Subcommand)]
enum Commands {
    /// Compress an input file into a .zh archive
    Compress {
        /// Path to input file
        input: PathBuf,
        /// Path to output file
        #[arg(short, long)]
        output: Option<PathBuf>,
        /// Block size in kilobytes (default: 128 KB)
        #[arg(short, long, default_value_t = 128)]
        block_kb: usize,
    },
    /// Decompress a .zh archive back to original file
    Decompress {
        /// Path to input .zh file
        input: PathBuf,
        /// Path to output decompressed file
        #[arg(short, long)]
        output: Option<PathBuf>,
    },
    /// Inspect data invariants (entropy, periodic stride, redundancy)
    Inspect {
        /// Path to target file
        file: PathBuf,
    },
    /// Run the automated multi-engine benchmarking suite
    Benchmark {
        /// Suite to benchmark: micro, canterbury, silesia, or all
        #[arg(short, long, default_value = "micro")]
        suite: String,
        /// Custom directory path to benchmark
        #[arg(short, long)]
        dir: Option<PathBuf>,
        /// Include heavy engines (LZMA)
        #[arg(long, default_value_t = false)]
        lzma: bool,
    },
}

fn main() {
    let cli = Cli::parse();

    match cli.command {
        Commands::Compress { input, output, block_kb } => {
            let data = fs::read(&input).expect("Failed to read input file");
            let out_path = output.unwrap_or_else(|| {
                let mut p = input.clone();
                p.set_extension("zh");
                p
            });

            println!("Compressing '{}' ({} bytes)...", input.display(), data.len());
            let t0 = Instant::now();
            let block_size = block_kb * 1024;
            let compressed = ZenithBlockEngine::compress_stream(&data, block_size);
            let elapsed = t0.elapsed();

            fs::write(&out_path, &compressed).expect("Failed to write output file");

            let ratio = data.len() as f64 / compressed.len() as f64;
            let savings = (1.0 - compressed.len() as f64 / data.len() as f64) * 100.0;
            let speed = (data.len() as f64 / (1024.0 * 1024.0)) / elapsed.as_secs_f64().max(1e-9);

            println!("Success! Output: '{}'", out_path.display());
            println!("Original:   {:>12} bytes", data.len());
            println!("Compressed: {:>12} bytes", compressed.len());
            println!("Ratio:      {:>12.2}x", ratio);
            println!("Savings:    {:>12.1}%", savings);
            println!("Throughput: {:>12.1} MB/s", speed);
        }

        Commands::Decompress { input, output } => {
            let data = fs::read(&input).expect("Failed to read input file");
            let out_path = output.unwrap_or_else(|| {
                let mut p = input.clone();
                if let Some(stem) = input.file_stem() {
                    let mut s = stem.to_os_string();
                    s.push(".out");
                    p.set_file_name(s);
                } else {
                    p.set_extension("out");
                }
                p
            });

            println!("Decompressing '{}' ({} bytes)...", input.display(), data.len());
            let t0 = Instant::now();
            let decompressed = ZenithBlockEngine::decompress_stream(&data)
                .expect("Decompression failed! Corrupted or incompatible bitstream.");
            let elapsed = t0.elapsed();

            fs::write(&out_path, &decompressed).expect("Failed to write output file");
            let speed = (decompressed.len() as f64 / (1024.0 * 1024.0)) / elapsed.as_secs_f64().max(1e-9);

            println!("Success! Output: '{}' ({} bytes)", out_path.display(), decompressed.len());
            println!("Throughput: {:>12.1} MB/s", speed);
        }

        Commands::Inspect { file } => {
            let data = fs::read(&file).expect("Failed to read target file");
            println!("============================================================");
            println!("INSPECTING INVARIANTS: '{}'", file.display());
            println!("============================================================");
            println!("File Size:          {:>10} bytes", data.len());

            let ent = ZenithBlockEngine::calculate_entropy(&data);
            println!("Shannon Entropy H0: {:>10.3} bits/byte (Max 8.0)", ent);

            let (stride, gain) = ColumnarEngine::detect_optimal_stride(&data);
            if stride > 1 {
                println!("Periodic Stride:    {:>10} bytes (Entropy gain: {:.2} bits/B)", stride, gain);
            } else {
                println!("Periodic Stride:    None detected (stride = 1)");
            }

            let compressibility = if ent > 7.95 {
                "Incompressible / Encrypted / Already Compressed"
            } else if ent > 6.5 {
                "Low-to-Medium Compressibility"
            } else if ent > 4.0 {
                "High Compressibility (Natural Text / Code)"
            } else {
                "Extreme Compressibility (Redundant / Repetitive)"
            };
            println!("Classification:     {}", compressibility);
            println!("============================================================");
        }

        Commands::Benchmark { suite, dir, lzma } => {
            if let Some(custom_dir) = dir {
                println!("Loading custom benchmark directory: {}", custom_dir.display());
                let corpus = BenchmarkHarness::load_directory_corpus(&custom_dir)
                    .expect("Failed to read benchmark directory");
                BenchmarkHarness::run_corpus(&custom_dir.display().to_string(), &corpus, lzma);
                return;
            }

            match suite.as_str() {
                "micro" => {
                    let corpus = BenchmarkHarness::generate_micro_corpus();
                    BenchmarkHarness::run_corpus("Synthetic Invariant Micro-Corpus", &corpus, lzma);
                }
                "canterbury" => {
                    let canterbury_dir = PathBuf::from("../corpora/canterbury");
                    let alt_dir = PathBuf::from("corpora/canterbury");
                    let p = if canterbury_dir.exists() { canterbury_dir } else { alt_dir };
                    if !p.exists() {
                        eprintln!("Error: Canterbury corpus not found at '{}'. Run 'python fetch_corpora.py canterbury' first.", p.display());
                        std::process::exit(1);
                    }
                    let corpus = BenchmarkHarness::load_directory_corpus(&p)
                        .expect("Failed to read Canterbury corpus");
                    BenchmarkHarness::run_corpus("Standard Canterbury Corpus (Arnold & Bell, 1997)", &corpus, lzma);
                }
                "silesia" => {
                    let silesia_dir = PathBuf::from("../corpora/silesia");
                    let alt_dir = PathBuf::from("corpora/silesia");
                    let p = if silesia_dir.exists() { silesia_dir } else { alt_dir };
                    if !p.exists() {
                        eprintln!("Error: Silesia corpus not found at '{}'. Run 'python fetch_corpora.py silesia' first.", p.display());
                        std::process::exit(1);
                    }
                    let corpus = BenchmarkHarness::load_directory_corpus(&p)
                        .expect("Failed to read Silesia corpus");
                    BenchmarkHarness::run_corpus("Standard Silesia Corpus (Deorowicz, 2003)", &corpus, lzma);
                }
                "all" => {
                    let corpus = BenchmarkHarness::generate_micro_corpus();
                    BenchmarkHarness::run_corpus("Synthetic Invariant Micro-Corpus", &corpus, lzma);

                    let canterbury_p = PathBuf::from("../corpora/canterbury");
                    let c_path = if canterbury_p.exists() { canterbury_p } else { PathBuf::from("corpora/canterbury") };
                    if c_path.exists() {
                        let c_corpus = BenchmarkHarness::load_directory_corpus(&c_path).unwrap_or_default();
                        BenchmarkHarness::run_corpus("Standard Canterbury Corpus (Arnold & Bell, 1997)", &c_corpus, lzma);
                    }

                    let silesia_p = PathBuf::from("../corpora/silesia");
                    let s_path = if silesia_p.exists() { silesia_p } else { PathBuf::from("corpora/silesia") };
                    if s_path.exists() {
                        let s_corpus = BenchmarkHarness::load_directory_corpus(&s_path).unwrap_or_default();
                        BenchmarkHarness::run_corpus("Standard Silesia Corpus (Deorowicz, 2003)", &s_corpus, lzma);
                    }
                }
                other => {
                    eprintln!("Unknown benchmark suite: '{}'. Valid options: micro, canterbury, silesia, all", other);
                }
            }
        }
    }
}
