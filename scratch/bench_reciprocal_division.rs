include!("reciprocal_table.rs");

use std::hint::black_box;
use std::time::Instant;

const SCALE: u32 = 4096;

fn main() {
    println!("[*] Starting division vs reciprocal microbenchmark...");

    // Generate test data: 1,000,000 pairs of (c0, c1)
    let mut pairs = Vec::with_capacity(1_000_000);
    let mut rng_state: u64 = 0x123456789ABCDEF0;
    for _ in 0..1_000_000 {
        rng_state = rng_state.wrapping_mul(6364136223846793005).wrapping_add(1);
        let d = ((rng_state >> 48) % 2040 + 2) as u32; // 2..2041
        rng_state = rng_state.wrapping_mul(6364136223846793005).wrapping_add(1);
        let c0 = ((rng_state >> 48) % (d as u64 - 1) + 1) as u32; // 1..d-1
        let c1 = d - c0;
        pairs.push((c0, c1));
    }

    // Step 1: Verification of 100% bit-exact equivalence
    let mut mismatches = 0;
    for &(c0, c1) in &pairs {
        let exact_div = (c0 * SCALE) / (c0 + c1);
        let d = (c0 + c1) as usize;
        let recip = ((c0 as u64 * RECIPROCAL_TABLE[d]) >> 32) as u32;
        if exact_div != recip {
            mismatches += 1;
        }
    }
    println!("    Verification on 1,000,000 random pairs: {} mismatches", mismatches);
    assert_eq!(mismatches, 0, "FATAL: Reciprocal table produced mismatch!");

    // Step 2: Benchmark Hardware Division (10 iterations over 1,000,000 pairs = 10,000,000 ops)
    let iters = 10;
    let t0 = Instant::now();
    let mut div_acc = 0u64;
    for _ in 0..iters {
        for &(c0, c1) in &pairs {
            let p = (black_box(c0) * SCALE) / (black_box(c0) + black_box(c1));
            div_acc = div_acc.wrapping_add(p as u64);
        }
    }
    let div_elapsed = t0.elapsed();
    let div_ops_sec = (pairs.len() * iters) as f64 / div_elapsed.as_secs_f64();

    // Step 3: Benchmark Reciprocal Multiplication
    let t1 = Instant::now();
    let mut recip_acc = 0u64;
    for _ in 0..iters {
        for &(c0, c1) in &pairs {
            let c0_b = black_box(c0);
            let d = (c0_b + black_box(c1)) as usize;
            let m = RECIPROCAL_TABLE[d];
            let p = ((c0_b as u64 * m) >> 32) as u32;
            recip_acc = recip_acc.wrapping_add(p as u64);
        }
    }
    let recip_elapsed = t1.elapsed();
    let recip_ops_sec = (pairs.len() * iters) as f64 / recip_elapsed.as_secs_f64();

    println!("    Hardware Division : {:6.3}s | {:8.2} M ops/sec (acc={})", div_elapsed.as_secs_f64(), div_ops_sec / 1e6, div_acc);
    println!("    Reciprocal Multiply: {:6.3}s | {:8.2} M ops/sec (acc={})", recip_elapsed.as_secs_f64(), recip_ops_sec / 1e6, recip_acc);
    println!("    Speedup Factor     : {:.2}x faster", recip_ops_sec / div_ops_sec);
}
