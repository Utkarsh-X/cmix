pub mod rans;
pub mod grammar;
pub mod columnar;
pub mod bitplane;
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
    Benchmark,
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

        Commands::Benchmark => {
            BenchmarkHarness::run_all();
        }
    }
}
