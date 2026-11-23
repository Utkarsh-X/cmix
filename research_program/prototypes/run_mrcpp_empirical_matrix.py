#!/usr/bin/env python3
"""
INV-007 / Horizon 2 Empirical Evaluation: Multi-Scale RCPP (M-RCPP) in Zenith.
Benchmarks variable-length retrieval thresholds K_min in [8, 10, 12, 16] across:
1. Tier 1 (test_15k.dat)
2. enwik8 Partition 1 (Offset 0, 100 KB)
3. enwik8 Partition 2 (Offset 25 MB, 100 KB)
4. enwik8 Partition 3 (Offset 50 MB, 100 KB)
5. enwik8 Partition 4 (Offset 75 MB, 100 KB)

Verifies 100% bit-exact lossless round-trip compression and decompression.
"""

import os
import sys
import json
import subprocess
import time

ZENITH_BIN = r"E:\compress\zenith\target\release\zenith.exe"
BASE_CHAMPION_CFG = r"E:\compress\research_program\evaluations\zenith_rcpp_champion_enwik8_100kb.json"

FIXTURES = {
    "Tier 1 (test_15k.dat)": r"E:\compress\test_15k.dat",
    "enwik8 Partition 1 (0 MB, 100 KB)": r"E:\compress\corpora\enwik8\enwik8_100kb",
    "enwik8 Partition 2 (25 MB, 100 KB)": r"E:\compress\scratch\enwik8_25mb_100k.dat",
    "enwik8 Partition 3 (50 MB, 100 KB)": r"E:\compress\scratch\enwik8_50mb_100k.dat",
    "enwik8 Partition 4 (75 MB, 100 KB)": r"E:\compress\scratch\enwik8_75mb_100k.dat",
}

SCRATCH_DIR = r"E:\compress\scratch\mrcpp_eval"
os.makedirs(SCRATCH_DIR, exist_ok=True)

def load_base_config():
    with open(BASE_CHAMPION_CFG, "r") as f:
        return json.load(f)

def run_mix_eval(input_path, config_path):
    cmd = [
        ZENITH_BIN,
        "mix-eval",
        input_path,
        "--config", config_path
    ]
    t0 = time.time()
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    elapsed = time.time() - t0

    if res.returncode != 0 or "PASS!" not in res.stdout:
        print(f"FAILED!\nOutput:\n{res.stdout}")
        return None

    size = None
    bpc = None
    speed = None
    for line in res.stdout.splitlines():
        if "Compressed size:" in line:
            parts = line.split(":")[-1].strip().split()
            size = int(parts[0])
        elif "Entropy Density:" in line:
            parts = line.split(":")[-1].strip().split()
            bpc = float(parts[0])
        elif "Encode throughput:" in line:
            parts = line.split(":")[-1].strip().split()
            speed = float(parts[0])

    return {
        "compressed_bytes": size,
        "bpc": bpc,
        "speed_kbs": speed,
        "elapsed_s": elapsed,
        "lossless_pass": True
    }

def main():
    print("=" * 75)
    print("HORIZON 2: MULTI-SCALE RCPP (M-RCPP) EMPIRICAL MATRIX")
    print("=" * 75)

    base_cfg = load_base_config()
    results = {}

    for fix_name, fix_path in FIXTURES.items():
        if not os.path.exists(fix_path):
            print(f"Skipping missing fixture: {fix_path}")
            continue

        print(f"\n>>> Evaluating Fixture: {fix_name} ({os.path.getsize(fix_path)} bytes)")
        results[fix_name] = {}

        # Baseline: K_min = 16 (Current Champion)
        cfg_16 = dict(base_cfg)
        cfg_16["rcpp_min_len"] = 16
        cfg_16_path = os.path.join(SCRATCH_DIR, "cfg_k16.json")
        with open(cfg_16_path, "w") as f:
            json.dump(cfg_16, f, indent=2)

        res_16 = run_mix_eval(fix_path, cfg_16_path)
        base_size = res_16["compressed_bytes"]
        results[fix_name]["Baseline (K_min=16)"] = res_16
        print(f"  [Baseline K_min=16]  Size: {res_16['compressed_bytes']} B | BPC: {res_16['bpc']:.4f} | Speed: {res_16['speed_kbs']:.1f} KB/s")

        # Evaluate K_min in [14, 12, 10, 8]
        for k in [14, 12, 10, 8]:
            cfg_k = dict(base_cfg)
            cfg_k["rcpp_min_len"] = k
            cfg_k_path = os.path.join(SCRATCH_DIR, f"cfg_k{k}.json")
            with open(cfg_k_path, "w") as f:
                json.dump(cfg_k, f, indent=2)

            res_k = run_mix_eval(fix_path, cfg_k_path)
            if res_k:
                delta = res_k["compressed_bytes"] - base_size
                res_k["delta_vs_k16"] = delta
                results[fix_name][f"M-RCPP (K_min={k})"] = res_k
                marker = " [★ RECORD GAIN]" if delta < 0 else ""
                print(f"  M-RCPP (K_min={k:2d})      Size: {res_k['compressed_bytes']} B ({delta:+4d} B) | BPC: {res_k['bpc']:.4f} | Speed: {res_k['speed_kbs']:.1f} KB/s{marker}")

    # Save summary
    out_json = r"E:\compress\research_program\evaluations\mrcpp_empirical_matrix_results.json"
    with open(out_json, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nAll results saved to: {out_json}")

if __name__ == "__main__":
    main()
