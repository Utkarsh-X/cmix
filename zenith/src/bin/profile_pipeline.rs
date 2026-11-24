use std::fs;
use std::time::Instant;
use zenith::context_mixer::*;

fn main() {
    let data = fs::read("corpora/enwik8/enwik8_1mb")
        .or_else(|_| fs::read("../corpora/enwik8/enwik8_1mb"))
        .expect("Failed to read enwik8_1mb");

    // Use 100,000 bytes for high-resolution timing
    let slice = &data[..100_000];
    let config = MixerConfig::default();

    let mut ensemble = ModelEnsemble::new(
        config.match_confidence_factor,
        config.rcpp_confidence_factor,
        config.rcpp_conf_factor_long,
        config.rcpp_min_len,
        config.rcpp_window_size,
        config.hrccp_enabled,
        config.urcpp_enabled,
        config.rcpp_vr_enabled,
        config.rcpp_2way_associative,
        config.rcpp_assoc_mode,
    );
    let mut mixer = NeuralMixer::new(config.learning_rates, config.initial_weights);
    let num_apm_ctx = if config.moe_apm_per_regime { 256 * config.moe_regimes.clamp(1, MAX_REGIMES) } else { 256 };
    let mut apm = Apm::new(num_apm_ctx);

    let mut out_sink = Vec::with_capacity(slice.len());
    let mut rc = BitRangeCoderStream::new(&mut out_sink);

    let mut b1 = 0u8;
    let mut b2 = 0u8;
    let mut b3 = 0u8;
    let mut b4 = 0u8;
    let mut b6_ctx = 0u64;
    let mut word_hash = 0usize;

    let mut t_start = 0.0;
    let mut t_hashes = 0.0;
    let mut t_predict = 0.0;
    let mut t_dot = 0.0;
    let mut t_squish = 0.0;
    let mut t_apm_p = 0.0;
    let mut t_encode = 0.0;
    let mut t_mixer_up = 0.0;
    let mut t_apm_up = 0.0;
    let mut t_model_up = 0.0;
    let mut t_end = 0.0;

    let t_total_0 = Instant::now();

    for &byte in slice {
        let t0 = Instant::now();
        ensemble.on_byte_start(b4, b3, b2, b1);
        t_start += t0.elapsed().as_secs_f64();

        let regime = 0; // simplified for profile
        let mut curr_byte = 1usize;

        for bit_pos in (0..8).rev() {
            let bit = (byte >> bit_pos) & 1;

            let t0 = Instant::now();
            let c1 = (b1 as usize) << 8 | curr_byte;
            let c2 = ((((b2 as usize) << 8 | (b1 as usize)).wrapping_mul(0x9E3779B9) ^ curr_byte))
                & (ensemble.order2.len() - 1);
            let c3 = ((((b3 as usize) << 16 | (b2 as usize) << 8 | (b1 as usize))
                .wrapping_mul(0x85EBCA6B)
                ^ curr_byte))
                & (ensemble.order3.len() - 1);
            let c4 = ((((b4 as usize) << 24
                | (b3 as usize) << 16
                | (b2 as usize) << 8
                | (b1 as usize))
                .wrapping_mul(0xC2B2AE35)
                ^ curr_byte))
                & (ensemble.order4.len() - 1);
            let c6 = ((b6_ctx.wrapping_mul(0x27D4EB2F165667C5) ^ (curr_byte as u64)) as usize)
                & (ensemble.order6.len() - 1);
            let cw = (word_hash ^ curr_byte) & (ensemble.word_model.len() - 1);
            t_hashes += t0.elapsed().as_secs_f64();

            let t0 = Instant::now();
            let preds = ensemble.predict_all(curr_byte, c1 % 65536, c2, c3, c4, c6, cw, bit_pos);
            t_predict += t0.elapsed().as_secs_f64();

            let t0 = Instant::now();
            let dot = mixer.dot_moe(curr_byte, regime, &preds);
            t_dot += t0.elapsed().as_secs_f64();

            let t0 = Instant::now();
            let raw_mixed = mixer.math.get_squish(dot);
            t_squish += t0.elapsed().as_secs_f64();

            let t0 = Instant::now();
            let bit_ctx = ((curr_byte << 1) | (bit as usize)) & 0xFF;
            let apm_ctx = regime * 256 + ((curr_byte * 256 + bit_ctx) % 256);
            let p_final = apm.predict(apm_ctx, raw_mixed);
            t_apm_p += t0.elapsed().as_secs_f64();

            let t0 = Instant::now();
            rc.encode_bit(bit, p_final).unwrap();
            t_encode += t0.elapsed().as_secs_f64();

            let t0 = Instant::now();
            mixer.update_moe(curr_byte, regime, &preds, raw_mixed, bit, config.moe_base_lr, config.moe_delta_lr);
            t_mixer_up += t0.elapsed().as_secs_f64();

            let t0 = Instant::now();
            apm.update(apm_ctx, raw_mixed, bit, config.apm_rate);
            t_apm_up += t0.elapsed().as_secs_f64();

            let t0 = Instant::now();
            ensemble.update_all(bit, curr_byte, c1 % 65536, c2, c3, c4, c6, cw, bit_pos);
            t_model_up += t0.elapsed().as_secs_f64();

            curr_byte = (curr_byte << 1) | (bit as usize);
        }

        let t0 = Instant::now();
        b4 = b3;
        b3 = b2;
        b2 = b1;
        b1 = byte;
        b6_ctx = (b6_ctx << 8) | (byte as u64);
        if byte.is_ascii_alphanumeric() {
            word_hash = word_hash.wrapping_mul(31).wrapping_add(byte as usize);
        } else {
            word_hash = 0;
        }
        ensemble.on_byte_end(byte);
        t_end += t0.elapsed().as_secs_f64();
    }

    let t_total = t_total_0.elapsed().as_secs_f64();

    println!("{}", "=".repeat(75));
    println!("ZENITH COMPRESSION PIPELINE PROFILING BREAKDOWN (100,000 bytes)");
    println!("{}", "=".repeat(75));
    let items = [
        ("1. on_byte_start (Retrieval/Match Query)", t_start),
        ("2. on_byte_end (CircularHist + Retrieval Insert)", t_end),
        ("3. predict_all (10-model predictions)", t_predict),
        ("4. update_all (10-model count updates)", t_model_up),
        ("5. context_hashes (c1-c6, word_hash)", t_hashes),
        ("6. dot_moe (Neural Mixer Dot Product)", t_dot),
        ("7. squish (Table Lookup)", t_squish),
        ("8. update_moe (Base & Delta Weight Updates)", t_mixer_up),
        ("9. apm_p (APM Calibration Lookup)", t_apm_p),
        ("10. apm_update (APM Rate Learning)", t_apm_up),
        ("11. range_coder (Bit Encoding)", t_encode),
    ];

    let sum_timed: f64 = items.iter().map(|(_, t)| t).sum();
    println!("{:<48} | {:>8} | {:>7}", "Pipeline Stage", "Time (s)", "% Sum");
    println!("{:-<75}", "");
    for (name, t) in &items {
        println!("{:<48} | {:>7.4}s | {:>6.2}%", name, t, (t / sum_timed) * 100.0);
    }
    println!("{:-<75}", "");
    println!("{:<48} | {:>7.4}s | {:>6.2}%", "Sum of Timed Stages", sum_timed, 100.0);
    println!("{:<48} | {:>7.4}s", "Total Wall Clock Time", t_total);
    println!("Throughput: {:.2} KB/s", (slice.len() as f64 / 1024.0) / t_total);
    println!("{}", "=".repeat(75));
}
