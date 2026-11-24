pub mod rans;
pub mod grammar;
pub mod columnar;
pub mod bitplane;
pub mod markov;
pub mod context_mixer;
pub mod evolution;
pub mod block;
pub mod benchmark;
pub mod reciprocal_table;
pub mod xml_filter;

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
    /// Extreme-Ratio Context Mixing compression (LTCB / Hutter style)
    MixCompress {
        /// Path to input file
        input: PathBuf,
        /// Path to output file (.zx)
        #[arg(short, long)]
        output: Option<PathBuf>,
        /// Optional path to JSON MixerConfig file
        #[arg(short, long)]
        config: Option<PathBuf>,
        /// Force enable streaming XML boilerplate preprocessing (ZW format)
        #[arg(long, default_value_t = false)]
        xml: bool,
        /// Force disable streaming XML preprocessing (prevent auto-detection)
        #[arg(long, default_value_t = false)]
        no_xml: bool,
    },
    /// Extreme-Ratio Context Mixing decompression
    MixDecompress {
        /// Path to input .zx file
        input: PathBuf,
        /// Path to output decompressed file
        #[arg(short, long)]
        output: Option<PathBuf>,
        /// Optional path to JSON MixerConfig file
        #[arg(short, long)]
        config: Option<PathBuf>,
    },
    /// Evaluate Context Mixing Bits-Per-Character (BPC) and verify invertibility
    MixEval {
        /// Path to input target file (e.g. enwik8 slice)
        input: PathBuf,
        /// Optional maximum bytes to evaluate (e.g. 100000 for 100 KB quick check)
        #[arg(short, long)]
        limit: Option<usize>,
        /// Optional path to JSON MixerConfig file
        #[arg(short, long)]
        config: Option<PathBuf>,
    },
    /// Automated Evolutionary / RL hyperparameter search on context mixing architecture
    Evolve {
        /// Target corpus to calibrate on (e.g. corpora/enwik8/enwik8_1mb)
        input: PathBuf,
        /// Size of calibration slice in bytes (default: 100,000 for sub-second trial times)
        #[arg(short, long, default_value_t = 100000)]
        slice_size: usize,
        /// Number of generations to evolve
        #[arg(short, long, default_value_t = 20)]
        generations: usize,
        /// Population size per generation
        #[arg(short, long, default_value_t = 8)]
        population: usize,
        /// Path to save champion JSON config
        #[arg(short, long)]
        save: Option<PathBuf>,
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

        Commands::MixCompress { input, output, config, xml, no_xml } => {
            let out_path = output.unwrap_or_else(|| {
                let mut p = input.clone();
                p.set_extension("zx");
                p
            });

            let file_meta = fs::metadata(&input).expect("Failed to read input metadata");
            let file_len = file_meta.len();

            let mut mixer_cfg = if let Some(ref cfg_path) = config {
                let s = fs::read_to_string(cfg_path).expect("Failed to read config JSON");
                serde_json::from_str::<context_mixer::MixerConfig>(&s)
                    .expect("Failed to parse config JSON")
            } else {
                context_mixer::MixerConfig::default()
            };

            // Configure XML preprocessing: explicit flag or auto-detection
            if xml {
                mixer_cfg.xml_preproc = true;
            } else if no_xml {
                mixer_cfg.xml_preproc = false;
            } else if !mixer_cfg.xml_preproc && file_len > 1024 {
                if let Ok(mut f) = fs::File::open(&input) {
                    use std::io::Read;
                    let mut sample = vec![0u8; 64 * 1024];
                    if let Ok(n) = f.read(&mut sample) {
                        if xml_filter::detect_xml_stream(&sample[..n]) {
                            mixer_cfg.xml_preproc = true;
                        }
                    }
                }
            }

            println!("============================================================");
            println!("ZENITH CONTEXT-MIXING HYPERCOMPRESSOR: '{}'", input.display());
            println!("Target Leaderboard: Large Text Compression Benchmark (LTCB)");
            println!("Architecture: Bounded-Memory Streaming Context Mixing (W={:.1} MB)",
                mixer_cfg.rcpp_window_size as f64 / (1024.0 * 1024.0));
            if mixer_cfg.xml_preproc {
                println!("Preprocessing: Streaming XML Boilerplate Compaction (b\"ZW\" format)");
            } else {
                println!("Preprocessing: Direct Stream (b\"ZX\" format)");
            }
            println!("============================================================");
            println!("Input size: {:>12} bytes", file_len);

            let in_file = fs::File::open(&input).expect("Failed to open input file");
            let mut reader = std::io::BufReader::with_capacity(64 * 1024, in_file);
            let out_file = fs::File::create(&out_path).expect("Failed to create output file");
            let mut writer = std::io::BufWriter::with_capacity(64 * 1024, out_file);

            let t0 = Instant::now();
            let compressed_len = context_mixer::ContextMixingEngine::compress_stream(
                &mut reader,
                &mut writer,
                Some(file_len),
                &mixer_cfg,
            ).expect("Context-mixing compression failed!");
            let elapsed = t0.elapsed();

            let ratio = file_len as f64 / compressed_len as f64;
            let bpc = (compressed_len as f64 * 8.0) / file_len.max(1) as f64;
            let speed_kb = (file_len as f64 / 1024.0) / elapsed.as_secs_f64().max(1e-9);

            println!("Output file: '{}'", out_path.display());
            println!("Compressed: {:>12} bytes", compressed_len);
            println!("Ratio:      {:>12.3}x", ratio);
            println!("Density:    {:>12.4} Bits Per Character (BPC)", bpc);
            println!("Time taken: {:>12.2} s ({:.1} KB/s)", elapsed.as_secs_f64(), speed_kb);
            println!("============================================================");
        }

        Commands::MixDecompress { input, output, config } => {
            let in_file_meta = fs::metadata(&input).expect("Failed to read input metadata");
            let in_len = in_file_meta.len();
            let out_path = output.unwrap_or_else(|| {
                let mut p = input.clone();
                if let Some(stem) = input.file_stem() {
                    let mut s = stem.to_os_string();
                    s.push(".mixout");
                    p.set_file_name(s);
                } else {
                    p.set_extension("mixout");
                }
                p
            });

            let mixer_cfg = if let Some(ref cfg_path) = config {
                let s = fs::read_to_string(cfg_path).expect("Failed to read config JSON");
                serde_json::from_str::<context_mixer::MixerConfig>(&s)
                    .expect("Failed to parse config JSON")
            } else {
                context_mixer::MixerConfig::default()
            };

            println!("Decompressing Context-Mixed archive '{}' ({} bytes)...", input.display(), in_len);
            let in_file = fs::File::open(&input).expect("Failed to open input file");
            let mut reader = std::io::BufReader::with_capacity(64 * 1024, in_file);
            let out_file = fs::File::create(&out_path).expect("Failed to create output file");
            let mut writer = std::io::BufWriter::with_capacity(64 * 1024, out_file);

            let t0 = Instant::now();
            let decompressed_len = context_mixer::ContextMixingEngine::decompress_stream(
                &mut reader,
                &mut writer,
                &mixer_cfg,
            ).expect("Context-mixing decompression failed! Bitstream corrupted.");
            let elapsed = t0.elapsed();

            let speed_kb = (decompressed_len as f64 / 1024.0) / elapsed.as_secs_f64().max(1e-9);

            println!("Success! Output: '{}' ({} bytes)", out_path.display(), decompressed_len);
            println!("Decompressed in {:.2} s ({:.1} KB/s)", elapsed.as_secs_f64(), speed_kb);
        }

        Commands::MixEval { input, limit, config } => {
            let raw_data = fs::read(&input).expect("Failed to read input file");
            let data = match limit {
                Some(lim) if lim < raw_data.len() => &raw_data[..lim],
                _ => &raw_data[..],
            };

            let mixer_cfg = if let Some(ref cfg_path) = config {
                let s = fs::read_to_string(cfg_path).expect("Failed to read config JSON");
                serde_json::from_str::<context_mixer::MixerConfig>(&s)
                    .expect("Failed to parse config JSON")
            } else {
                context_mixer::MixerConfig::default()
            };

            println!("============================================================");
            println!("EVALUATING CONTEXT MIXER ON: '{}'", input.display());
            if let Some(ref p) = config {
                println!("Loaded Custom Mixer Config: '{}'", p.display());
            }
            println!("Evaluation Slice: {} bytes", data.len());
            println!("============================================================");

            let t0 = Instant::now();
            let compressed = context_mixer::ContextMixingEngine::compress_with_config(data, &mixer_cfg);
            let enc_time = t0.elapsed();

            let ratio = data.len() as f64 / compressed.len() as f64;
            let bpc = (compressed.len() as f64 * 8.0) / data.len().max(1) as f64;

            println!("Compressed size: {:>10} bytes", compressed.len());
            println!("Compression ratio:{:>9.3}x", ratio);
            println!("Entropy Density:  {:>9.4} BPC (Bits Per Character)", bpc);
            println!("Encode throughput:{:>9.1} KB/s ({:.2} s)", (data.len() as f64 / 1024.0) / enc_time.as_secs_f64().max(1e-9), enc_time.as_secs_f64());

            // Immediate Invertibility Check
            print!("Verifying lossless bit-exact invertibility... ");
            let t1 = Instant::now();
            let decompressed = context_mixer::ContextMixingEngine::decompress_with_config(&compressed, &mixer_cfg)
                .expect("Decompression failed!");
            let dec_time = t1.elapsed();

            assert_eq!(data, &decompressed[..], "FATAL: Decompressed data does not match original!");
            println!("PASS! (Decompressed in {:.2} s)", dec_time.as_secs_f64());
            println!("============================================================");
        }

        Commands::Evolve {
            input,
            slice_size,
            generations,
            population,
            save,
        } => {
            let full_data = fs::read(&input).expect("Failed to read input corpus");
            let slice_len = slice_size.min(full_data.len());
            let cal_slice = &full_data[..slice_len];
            let out_save = save.unwrap_or_else(|| PathBuf::from("champion_config.json"));

            evolution::EvolutionLab::run_evolution(
                cal_slice,
                Some(&full_data),
                generations,
                population,
                Some(&out_save),
            );
        }
    }
}
