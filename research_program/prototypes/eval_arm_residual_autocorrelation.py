#!/usr/bin/env python3
"""
Adaptive Residual Modeling (ARM) Autocorrelation & Correction Test Harness
Artifact ID: RP-PROTO-002
Associated Dossier: RP-ARCH-002 (RESIDUAL_PREDICTION_AND_ERROR_AUTOCORRELATION.md)

Empirically tests:
1. Whether online context-mixer bit prediction residuals e_t = y_t - p_t exhibit non-zero autocorrelation.
2. Whether a secondary single-table Adaptive Residual Map (ARM) reduces prequential cross-entropy.
"""

import sys
import os
import math
import time
from collections import defaultdict

def sigmoid(x):
    if x > 15.0: return 1.0 - 1e-7
    if x < -15.0: return 1e-7
    return 1.0 / (1.0 + math.exp(-x))

def logit(p):
    p = max(1e-7, min(1.0 - 1e-7, p))
    return math.log(p / (1.0 - p))

def evaluate_arm(data: bytes, eta_arm: float = 0.05):
    n = len(data)
    if n == 0:
        return {}

    # Context predictors (Order 0, 1, 2)
    order0 = [1, 1]
    order1 = defaultdict(lambda: [1, 1])
    order2 = defaultdict(lambda: [1, 1])

    # Weights for logistic mixer
    weights = [0.0, 0.0, 0.0]
    eta_mixer = 0.05

    # ARM secondary table: context -> delta_z
    arm_table = defaultdict(float)

    total_bits_base = 0.0
    total_bits_arm = 0.0

    residuals = []
    
    b1 = 0
    b2 = 0

    e_prev = 0.0

    start_time = time.time()

    for pos, byte in enumerate(data):
        curr_byte = 1
        for bit_pos in range(7, -1, -1):
            bit = (byte >> bit_pos) & 1

            # Contexts
            c0 = curr_byte
            c1 = (b1 << 8) | curr_byte
            c2 = (b2 << 16) | (b1 << 8) | curr_byte

            # Model predictions
            o0 = order0
            p0 = o0[1] / (o0[0] + o0[1])

            o1 = order1[c1]
            p1 = o1[1] / (o1[0] + o1[1])

            o2 = order2[c2]
            p2 = o2[1] / (o2[0] + o2[1])

            # Logistic mixer: z_base = sum(w_i * logit(p_i))
            z_base = (
                weights[0] * logit(p0) +
                weights[1] * logit(p1) +
                weights[2] * logit(p2)
            )
            p_base = sigmoid(z_base)

            bits_base = -math.log2(p_base if bit == 1 else (1.0 - p_base))
            total_bits_base += bits_base

            # ---------------------------------------------------------
            # ARM Secondary Stage
            # ---------------------------------------------------------
            # Residual context incorporates:
            # 1. bit_pos (0..7)
            # 2. current partially decoded byte prefix c0
            # 3. sign and magnitude of previous residual e_prev
            sgn_prev = 1 if e_prev > 0.05 else (-1 if e_prev < -0.05 else 0)
            arm_ctx = (bit_pos, c0, sgn_prev)

            delta_z = arm_table[arm_ctx]
            z_arm = z_base + delta_z
            p_arm = sigmoid(z_arm)

            bits_arm = -math.log2(p_arm if bit == 1 else (1.0 - p_arm))
            total_bits_arm += bits_arm

            # Record residual for autocorrelation analysis
            err = float(bit) - p_base
            residuals.append(err)

            # ---------------------------------------------------------
            # Causal Updates
            # ---------------------------------------------------------
            # Primary mixer SGD update
            weights[0] += eta_mixer * err * logit(p0)
            weights[1] += eta_mixer * err * logit(p1)
            weights[2] += eta_mixer * err * logit(p2)

            # ARM update on final prediction error
            err_arm = float(bit) - p_arm
            arm_table[arm_ctx] += eta_arm * err_arm

            # Predictor stats updates
            order0[bit] += 1
            order1[c1][bit] += 1
            order2[c2][bit] += 1

            e_prev = err
            curr_byte = (curr_byte << 1) | bit

        b2 = b1
        b1 = byte

    elapsed = time.time() - start_time

    # Compute empirical autocorrelation R(tau) on residuals
    num_bits = len(residuals)
    mean_err = sum(residuals) / num_bits
    var_err = sum((r - mean_err)**2 for r in residuals) / num_bits

    autocorr = {}
    for lag in [1, 2, 3, 4, 8, 16]:
        if num_bits > lag and var_err > 1e-9:
            cov = sum((residuals[i] - mean_err) * (residuals[i - lag] - mean_err) for i in range(lag, num_bits)) / (num_bits - lag)
            autocorr[f"lag_{lag}"] = round(cov / var_err, 4)
        else:
            autocorr[f"lag_{lag}"] = 0.0

    delta_bits = total_bits_base - total_bits_arm
    delta_bytes = delta_bits / 8.0

    return {
        "bytes_evaluated": n,
        "bits_evaluated": num_bits,
        "elapsed_sec": round(elapsed, 2),
        "bpc_base": round(total_bits_base / n, 4),
        "bpc_arm": round(total_bits_arm / n, 4),
        "delta_bits": round(delta_bits, 1),
        "delta_bytes": round(delta_bytes, 1),
        "relative_gain_pct": round((delta_bits / total_bits_base) * 100, 2),
        "residual_mean": round(mean_err, 5),
        "residual_variance": round(var_err, 4),
        "autocorrelation": autocorr,
        "num_arm_contexts": len(arm_table),
    }

def main():
    if len(sys.argv) < 2:
        print("Usage: eval_arm_residual_autocorrelation.py <corpus_file> [slice_size]")
        sys.exit(1)

    file_path = sys.argv[1]
    slice_size = int(sys.argv[2]) if len(sys.argv) > 2 else 15000

    with open(file_path, "rb") as f:
        data = f.read(slice_size)

    print(f"Loaded {len(data):,} bytes from {file_path}. Running ARM analysis...")
    res = evaluate_arm(data)

    print("\n============================================================")
    print("      ADAPTIVE RESIDUAL MODELING (ARM) ANALYSIS REPORT")
    print("============================================================")
    print(f"Evaluated bytes:           {res['bytes_evaluated']:,} B ({res['bits_evaluated']:,} bits)")
    print(f"Elapsed time:              {res['elapsed_sec']} s")
    print(f"Base Mixer BPC:            {res['bpc_base']:.4f} bpc ({res['bytes_evaluated'] * res['bpc_base'] / 8:.1f} B)")
    print(f"Corrected ARM BPC:         {res['bpc_arm']:.4f} bpc ({res['bytes_evaluated'] * res['bpc_arm'] / 8:.1f} B)")
    print(f"Entropy Reduction:         {res['bpc_base'] - res['bpc_arm']:.4f} bpc")
    print(f"Net Bit Reduction:         {res['delta_bits']:.1f} bits (-{res['delta_bytes']:.1f} bytes, {res['relative_gain_pct']:.2f}% gain)")
    print("------------------------------------------------------------")
    print(f"Residual Mean (Bias):      {res['residual_mean']:.5f}")
    print(f"Residual Variance:         {res['residual_variance']:.4f}")
    print(f"ARM Active Contexts:       {res['num_arm_contexts']}")
    print("Empirical Autocorrelation R(tau):")
    for lag, val in res['autocorrelation'].items():
        print(f"  {lag:>8}: {val:+.4f}")
    print("============================================================")

if __name__ == "__main__":
    main()
