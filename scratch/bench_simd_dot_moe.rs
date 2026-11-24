// AVX2 SIMD Micro-Benchmark & Equivalence Verifier for Zenith Neural Mixing (INV-038)
#![allow(unused)]

use std::time::Instant;

const NUM_MODELS: usize = 10;
const NUM_REGIMES: usize = 8;
const SCALE: u32 = 4096;

#[inline(never)]
fn dot_moe_scalar(w_base: &[i16; NUM_MODELS], w_delta: &[i16; NUM_MODELS], stretch: &[i32; NUM_MODELS]) -> i32 {
    let mut dot: i32 = 0;
    for i in 0..NUM_MODELS {
        let w = (w_base[i] as i32) + (w_delta[i] as i32);
        dot += (w * stretch[i]) >> 10;
    }
    dot
}

#[cfg(target_arch = "x86_64")]
use std::arch::x86_64::*;

#[target_feature(enable = "avx2")]
#[inline(never)]
unsafe fn dot_moe_avx2(w_base: &[i16; NUM_MODELS], w_delta: &[i16; NUM_MODELS], stretch: &[i32; NUM_MODELS]) -> i32 {
    // Load first 8 elements of w_base and w_delta (128-bit)
    let wb8 = _mm_loadu_si128(w_base.as_ptr() as *const __m128i);
    let wd8 = _mm_loadu_si128(w_delta.as_ptr() as *const __m128i);
    let w_sum8 = _mm_add_epi16(wb8, wd8); // 8 x i16 sum

    // Sign-extend lower 4 and upper 4 to i32 in 256-bit registers
    let w_lo = _mm256_cvtepi16_epi32(w_sum8);
    let w_hi = _mm256_cvtepi16_epi32(_mm_srli_si128(w_sum8, 8));

    // Load stretch values (8 x i32)
    let s_lo = _mm256_loadu_si256(stretch.as_ptr() as *const __m256i);
    let s_hi = _mm256_loadu_si256(stretch.as_ptr().add(4) as *const __m256i); // wait, stretch is 10 elements

    // Better: stretch has 10 elements: stretch[0..8]
    let s_first8 = _mm256_loadu_si256(stretch.as_ptr() as *const __m256i); // stretch[0..8]
    // w_lo is [w0, w1, w2, w3] -> convert to 256-bit: w_lo is 4 ints, w_hi is 4 ints
    // Combine into one 256-bit register of 8 ints!
    let w_combined = _mm256_insertf128_si256(
        _mm256_castsi128_si256(_mm_cvtepi16_epi32(w_sum8)),
        _mm_cvtepi16_epi32(_mm_srli_si128(w_sum8, 8)),
        1
    );

    // Multiply w_combined * s_first8
    let prod = _mm256_mullo_epi32(w_combined, s_first8);
    let shifted = _mm256_srai_epi32(prod, 10);

    // Sum across 8 elements
    let hi128 = _mm256_extractf128_si256(shifted, 1);
    let lo128 = _mm256_castsi256_si128(shifted);
    let sum128 = _mm_add_epi32(lo128, hi128); // 4 ints
    let sum64 = _mm_add_epi32(sum128, _mm_srli_si128(sum128, 8)); // 2 ints
    let sum32 = _mm_add_epi32(sum64, _mm_srli_si128(sum64, 4)); // 1 int
    let mut dot = _mm_cvtsi128_si32(sum32);

    // Remaining 2 elements (indices 8 and 9)
    let w8 = (w_base[8] as i32) + (w_delta[8] as i32);
    dot += (w8 * stretch[8]) >> 10;
    let w9 = (w_base[9] as i32) + (w_delta[9] as i32);
    dot += (w9 * stretch[9]) >> 10;

    dot
}

#[inline(never)]
fn update_moe_fused(
    w_base: &mut [i16; NUM_MODELS],
    w_delta: &mut [i16; NUM_MODELS],
    stretch: &[i32; NUM_MODELS],
    learning_rates: &[i32; NUM_MODELS],
    err: i32,
    base_lr_scale: i32,
    delta_lr_scale: i32,
) {
    for i in 0..NUM_MODELS {
        let grad = (err * stretch[i]) >> 12;
        let scaled = (grad * learning_rates[i]) >> 8;
        let d_base = (scaled * base_lr_scale) / 100;
        let d_delta = (scaled * delta_lr_scale) / 100;
        w_base[i] = (w_base[i] as i32 + d_base).clamp(-4096, 4096) as i16;
        w_delta[i] = (w_delta[i] as i32 + d_delta).clamp(-1024, 1024) as i16;
    }
}

fn main() {
    println!("Testing AVX2 vs Scalar Dot Product Equivalence...");

    let mut w_base = [100i16, 150, 200, 250, 300, 300, 200, 350, 150, 400];
    let mut w_delta = [10i16, -20, 30, -40, 50, -60, 70, -80, 90, -100];
    let stretch = [1024i32, -512, 2048, -1024, 3072, -2048, 4096, -3072, 512, -256];
    let learning_rates = [16i32, 32, 48, 64, 80, 96, 64, 128, 48, 160];

    let dot_scalar = dot_moe_scalar(&w_base, &w_delta, &stretch);
    let dot_avx2 = unsafe { dot_moe_avx2(&w_base, &w_delta, &stretch) };

    println!("Scalar dot: {}", dot_scalar);
    println!("AVX2 dot  : {}", dot_avx2);
    assert_eq!(dot_scalar, dot_avx2, "Bit-exact mismatch between scalar and AVX2!");
    println!("[+] 100% BIT-EXACT MATCH!");

    // Benchmark 50,000,000 iterations
    let iters = 50_000_000;
    let t0 = Instant::now();
    let mut acc_scalar = 0i32;
    for _ in 0..iters {
        acc_scalar = acc_scalar.wrapping_add(dot_moe_scalar(std::hint::black_box(&w_base), std::hint::black_box(&w_delta), std::hint::black_box(&stretch)));
    }
    let t_scalar = t0.elapsed().as_secs_f64();

    let t0 = Instant::now();
    let mut acc_avx2 = 0i32;
    for _ in 0..iters {
        acc_avx2 = acc_avx2.wrapping_add(unsafe { dot_moe_avx2(std::hint::black_box(&w_base), std::hint::black_box(&w_delta), std::hint::black_box(&stretch)) });
    }
    let t_avx2 = t0.elapsed().as_secs_f64();

    println!("acc_scalar: {}, acc_avx2: {}", acc_scalar, acc_avx2);
    println!("50M Scalar Time: {:.4}s ({:.1} M ops/sec)", t_scalar, iters as f64 / t_scalar / 1e6);
    println!("50M AVX2 Time  : {:.4}s ({:.1} M ops/sec, {:.2}x speedup)", t_avx2, iters as f64 / t_avx2 / 1e6, t_scalar / t_avx2);
}
