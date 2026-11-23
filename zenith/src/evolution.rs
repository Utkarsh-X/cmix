use std::fs;
use std::path::Path;
use std::time::Instant;
use rayon::prelude::*;

use crate::context_mixer::{ContextMixingEngine, MixerConfig, NUM_MODELS};

/// Evolutionary & Reinforcement Learning Optimization Lab for Zenith Context Mixing.
pub struct EvolutionLab;

#[derive(Clone, Debug)]
pub struct Candidate {
    pub config: MixerConfig,
    pub score_bytes: usize,
    pub bpc: f64,
}

impl EvolutionLab {
    /// Evaluates a specific candidate config on a target slice.
    pub fn evaluate_candidate(data: &[u8], config: &MixerConfig) -> (usize, f64) {
        let compressed = ContextMixingEngine::compress_with_config(data, config);
        let bytes = compressed.len();
        let bpc = (bytes as f64 * 8.0) / data.len().max(1) as f64;
        (bytes, bpc)
    }

    /// Mutates a parent configuration with adaptive stochastic noise.
    pub fn mutate(parent: &MixerConfig, mutation_rate: f64, rng_seed: &mut u64) -> MixerConfig {
        let mut next_seed = *rng_seed;
        let mut rand_unit = || -> f64 {
            next_seed = next_seed.wrapping_mul(6364136223846793005).wrapping_add(1);
            ((next_seed >> 33) as f64) / ((1u64 << 31) as f64)
        };

        let mut child = parent.clone();

        for i in 0..NUM_MODELS {
            if rand_unit() < mutation_rate {
                let jitter = (rand_unit() * 2.0 - 1.0) * 0.35; // +/- 35%
                let new_lr = (child.learning_rates[i] as f64 * (1.0 + jitter)).round() as i32;
                child.learning_rates[i] = new_lr.clamp(4, 300);
            }

            if rand_unit() < mutation_rate {
                let jitter = (rand_unit() * 2.0 - 1.0) * 0.30;
                let new_w = (child.initial_weights[i] as f64 * (1.0 + jitter)).round() as i16;
                child.initial_weights[i] = new_w.clamp(20, 600);
            }
        }

        if rand_unit() < mutation_rate {
            let jitter = (rand_unit() * 2.0 - 1.0) * 0.30;
            let new_apm = (child.apm_rate as f64 * (1.0 + jitter)).round() as u32;
            child.apm_rate = new_apm.clamp(8, 128);
        }

        if rand_unit() < mutation_rate {
            let jitter = (rand_unit() * 2.0 - 1.0) * 0.25;
            let new_conf = (child.match_confidence_factor as f64 * (1.0 + jitter)).round() as u32;
            child.match_confidence_factor = new_conf.clamp(20, 100);
        }

        if rand_unit() < mutation_rate {
            let jitter = (rand_unit() * 2.0 - 1.0) * 0.25;
            let new_conf = (child.rcpp_confidence_factor as f64 * (1.0 + jitter)).round() as u32;
            child.rcpp_confidence_factor = new_conf.clamp(10, 60);
        }

        if rand_unit() < mutation_rate {
            let jitter = (rand_unit() * 2.0 - 1.0) * 0.25;
            let new_base = (child.moe_base_lr as f64 * (1.0 + jitter)).round() as i32;
            child.moe_base_lr = new_base.clamp(30, 100);
        }

        if rand_unit() < mutation_rate {
            let jitter = (rand_unit() * 2.0 - 1.0) * 0.25;
            let new_delta = (child.moe_delta_lr as f64 * (1.0 + jitter)).round() as i32;
            child.moe_delta_lr = new_delta.clamp(10, 80);
        }

        *rng_seed = next_seed;
        child
    }

    /// Crossover two elite configurations.
    pub fn crossover(p1: &MixerConfig, p2: &MixerConfig, rng_seed: &mut u64) -> MixerConfig {
        let mut next_seed = *rng_seed;
        let mut rand_unit = || -> f64 {
            next_seed = next_seed.wrapping_mul(6364136223846793005).wrapping_add(1);
            ((next_seed >> 33) as f64) / ((1u64 << 31) as f64)
        };

        let mut child = p1.clone();

        for i in 0..NUM_MODELS {
            if rand_unit() < 0.5 {
                child.learning_rates[i] = p2.learning_rates[i];
                child.initial_weights[i] = p2.initial_weights[i];
            }
        }

        child.apm_rate = if rand_unit() < 0.5 { p1.apm_rate } else { p2.apm_rate };
        child.match_confidence_factor = if rand_unit() < 0.5 { p1.match_confidence_factor } else { p2.match_confidence_factor };
        child.rcpp_confidence_factor = if rand_unit() < 0.5 { p1.rcpp_confidence_factor } else { p2.rcpp_confidence_factor };

        *rng_seed = next_seed;
        child
    }

    /// Runs the evolutionary search over `generations` on `eval_slice`.
    pub fn run_evolution(
        eval_slice: &[u8],
        full_slice: Option<&[u8]>,
        generations: usize,
        population_size: usize,
        save_path: Option<&Path>,
    ) -> MixerConfig {
        println!("============================================================");
        println!("STARTING ZENITH EVOLUTIONARY OPTIMIZATION LAB");
        println!("Calibration Slice: {} bytes", eval_slice.len());
        println!("Population Size:   {} candidates (Parallelized via Rayon)", population_size);
        println!("Generations:       {}", generations);
        println!("============================================================");

        let mut rng_seed = 0x123456789ABCDEF0u64;

        // Initialize population with baseline and diverse mutants
        let mut population: Vec<Candidate> = Vec::with_capacity(population_size);
        let baseline = MixerConfig::default();
        let (base_bytes, base_bpc) = Self::evaluate_candidate(eval_slice, &baseline);
        println!("Baseline Score on Slice: {} bytes ({:.4} BPC)", base_bytes, base_bpc);

        population.push(Candidate {
            config: baseline.clone(),
            score_bytes: base_bytes,
            bpc: base_bpc,
        });

        for _ in 1..population_size {
            let mutant = Self::mutate(&baseline, 0.45, &mut rng_seed);
            let (bytes, bpc) = Self::evaluate_candidate(eval_slice, &mutant);
            population.push(Candidate {
                config: mutant,
                score_bytes: bytes,
                bpc,
            });
        }

        population.sort_by_key(|c| c.score_bytes);
        let mut global_best = population[0].clone();

        let t_total = Instant::now();

        for gen in 1..=generations {
            let t_gen = Instant::now();

            // Next generation creation
            let mut next_gen_configs = Vec::with_capacity(population_size);
            // Elitism: carry top 2 unchanged
            next_gen_configs.push(population[0].config.clone());
            next_gen_configs.push(population[1].config.clone());

            // Crossover top 2
            let crossed = Self::crossover(&population[0].config, &population[1].config, &mut rng_seed);
            next_gen_configs.push(crossed);

            // Mutants of top performers
            while next_gen_configs.len() < population_size {
                let parent_idx = (rng_seed % 3) as usize; // Sample among top 3
                let mutant = Self::mutate(&population[parent_idx].config, 0.35, &mut rng_seed);
                next_gen_configs.push(mutant);
            }

            // Parallel evaluation of all candidates across CPU cores
            let evaluated: Vec<Candidate> = next_gen_configs
                .into_par_iter()
                .map(|cfg| {
                    let (score_bytes, bpc) = Self::evaluate_candidate(eval_slice, &cfg);
                    Candidate {
                        config: cfg,
                        score_bytes,
                        bpc,
                    }
                })
                .collect();

            population = evaluated;
            population.sort_by_key(|c| c.score_bytes);

            let gen_best = &population[0];
            let gen_elapsed = t_gen.elapsed();

            let improved = if gen_best.score_bytes < global_best.score_bytes {
                global_best = gen_best.clone();
                " *** NEW CHAMPION ***"
            } else {
                ""
            };

            println!(
                "Gen {:>3}/{}: Best = {:>6} bytes ({:.4} BPC) | Gen time: {:.2}s{}",
                gen,
                generations,
                global_best.score_bytes,
                global_best.bpc,
                gen_elapsed.as_secs_f64(),
                improved
            );
        }

        println!("============================================================");
        println!("EVOLUTIONARY SEARCH COMPLETE in {:.1} s", t_total.elapsed().as_secs_f64());
        println!("Initial Slice: {} bytes -> Champion Slice: {} bytes ({:.2}% reduction)",
            base_bytes, global_best.score_bytes,
            (1.0 - global_best.score_bytes as f64 / base_bytes as f64) * 100.0);
        println!("Champion Learning Rates: {:?}", global_best.config.learning_rates);
        println!("Champion Initial Weights: {:?}", global_best.config.initial_weights);
        println!("Champion APM Rate:       {}", global_best.config.apm_rate);
        println!("Champion Match Conf:     {}", global_best.config.match_confidence_factor);

        if let Some(full) = full_slice {
            println!("------------------------------------------------------------");
            println!("VALIDATING CHAMPION CONFIG ON FULL CORPUS ({} bytes)...", full.len());
            let t0 = Instant::now();
            let comp = ContextMixingEngine::compress_with_config(full, &global_best.config);
            let enc_el = t0.elapsed();
            let ratio = full.len() as f64 / comp.len() as f64;
            let bpc = (comp.len() as f64 * 8.0) / full.len() as f64;

            println!("Full Corpus Compressed: {:>10} bytes ({:.3}x, {:.4} BPC)", comp.len(), ratio, bpc);
            println!("Compression Time:       {:>10.2} s", enc_el.as_secs_f64());

            print!("Verifying Bit-Exact Decompression... ");
            let decomp = ContextMixingEngine::decompress_with_config(&comp, &global_best.config)
                .expect("Decompression failed with champion config!");
            assert_eq!(full, &decomp[..], "FATAL: Champion configuration failed lossless verification!");
            println!("PASS! Lossless Integrity 100% Certified.");
        }

        if let Some(path) = save_path {
            let json_str = serde_json::to_string_pretty(&global_best.config)
                .expect("Failed to serialize config to JSON");
            fs::write(path, json_str).expect("Failed to save champion config file");
            println!("Saved Champion Config to '{}'", path.display());
        }

        println!("============================================================");
        global_best.config
    }
}
