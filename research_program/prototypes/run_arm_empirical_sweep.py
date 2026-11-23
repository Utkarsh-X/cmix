#!/usr/bin/env python3
"""
INV-004 Empirical Evaluation: Adaptive Residual Modeling (ARM) in Zenith.
Systematically benchmarks ARM parameterizations against the Zenith Champion baseline:
- Pre-APM vs Post-APM
- Bins: 3 vs 5
- Learning Rate: 8, 16, 24, 32, 48, 64
- Error Threshold: 150, 250, 350, 500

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
    "Tier 2 (enwik8_100kb)": r"E:\compress\corpora\enwik8\enwik8_100kb",
}

SCRATCH_DIR = r"E:\compress\scratch\arm_eval"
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

    # Parse output:
    # Compressed size:      32792 bytes
    # Entropy Density:     2.6234 BPC (Bits Per Character)
    # Encode throughput:   1005.0 KB/s (0.10 s)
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
    print("=" * 70)
    print("INV-004: ADAPTIVE RESIDUAL MODELING (ARM) EMPIRICAL SWEEP")
    print("=" * 70)

    base_cfg = load_base_config()
    results = {}

    for fix_name, fix_path in FIXTURES.items():
        print(f"\n>>> Evaluating Fixture: {fix_name} ({os.path.getsize(fix_path)} bytes)")
        results[fix_name] = {}

        # 1. Baseline (ARM disabled)
        cfg_arm_off = dict(base_cfg)
        cfg_arm_off["arm_enabled"] = False
        cfg_arm_off_path = os.path.join(SCRATCH_DIR, "cfg_arm_off.json")
        with open(cfg_arm_off_path, "w") as f:
            json.dump(cfg_arm_off, f, indent=2)

        baseline_res = run_mix_eval(fix_path, cfg_arm_off_path)
        print(f"  [Baseline ARM Off]  Size: {baseline_res['compressed_bytes']} B | BPC: {baseline_res['bpc']:.4f} | Speed: {baseline_res['speed_kbs']:.1f} KB/s")
        results[fix_name]["Baseline (ARM Disabled)"] = baseline_res
        base_size = baseline_res["compressed_bytes"]

        # Grid search over ARM parameters
        sweep_configs = [
            # Pre-APM, 3 bins, rate variations
            {"name": "Pre-APM (bins=3, rate=8, th=300)", "arm_enabled": True, "arm_post_apm": False, "arm_bins": 3, "arm_rate": 8, "arm_threshold": 300},
            {"name": "Pre-APM (bins=3, rate=16, th=300)", "arm_enabled": True, "arm_post_apm": False, "arm_bins": 3, "arm_rate": 16, "arm_threshold": 300},
            {"name": "Pre-APM (bins=3, rate=24, th=300)", "arm_enabled": True, "arm_post_apm": False, "arm_bins": 3, "arm_rate": 24, "arm_threshold": 300},
            {"name": "Pre-APM (bins=3, rate=32, th=300)", "arm_enabled": True, "arm_post_apm": False, "arm_bins": 3, "arm_rate": 32, "arm_threshold": 300},
            {"name": "Pre-APM (bins=3, rate=48, th=300)", "arm_enabled": True, "arm_post_apm": False, "arm_bins": 3, "arm_rate": 48, "arm_threshold": 300},
            {"name": "Pre-APM (bins=3, rate=64, th=300)", "arm_enabled": True, "arm_post_apm": False, "arm_bins": 3, "arm_rate": 64, "arm_threshold": 300},

            # Pre-APM, threshold variations
            {"name": "Pre-APM (bins=3, rate=24, th=150)", "arm_enabled": True, "arm_post_apm": False, "arm_bins": 3, "arm_rate": 24, "arm_threshold": 150},
            {"name": "Pre-APM (bins=3, rate=24, th=250)", "arm_enabled": True, "arm_post_apm": False, "arm_bins": 3, "arm_rate": 24, "arm_threshold": 250},
            {"name": "Pre-APM (bins=3, rate=24, th=400)", "arm_enabled": True, "arm_post_apm": False, "arm_bins": 3, "arm_rate": 24, "arm_threshold": 400},

            # Pre-APM, 5 bins
            {"name": "Pre-APM (bins=5, rate=16, th=250)", "arm_enabled": True, "arm_post_apm": False, "arm_bins": 5, "arm_rate": 16, "arm_threshold": 250},
            {"name": "Pre-APM (bins=5, rate=24, th=250)", "arm_enabled": True, "arm_post_apm": False, "arm_bins": 5, "arm_rate": 24, "arm_threshold": 250},
            {"name": "Pre-APM (bins=5, rate=32, th=250)", "arm_enabled": True, "arm_post_apm": False, "arm_bins": 5, "arm_rate": 32, "arm_threshold": 250},

            # Post-APM
            {"name": "Post-APM (bins=3, rate=16, th=300)", "arm_enabled": True, "arm_post_apm": True, "arm_bins": 3, "arm_rate": 16, "arm_threshold": 300},
            {"name": "Post-APM (bins=3, rate=24, th=300)", "arm_enabled": True, "arm_post_apm": True, "arm_bins": 3, "arm_rate": 24, "arm_threshold": 300},
            {"name": "Post-APM (bins=3, rate=32, th=300)", "arm_enabled": True, "arm_post_apm": True, "arm_bins": 3, "arm_rate": 32, "arm_threshold": 300},
        ]

        best_delta = 0
        best_name = None

        for sc in sweep_configs:
            cfg = dict(base_cfg)
            cfg["arm_enabled"] = sc["arm_enabled"]
            cfg["arm_post_apm"] = sc["arm_post_apm"]
            cfg["arm_bins"] = sc["arm_bins"]
            cfg["arm_rate"] = sc["arm_rate"]
            cfg["arm_threshold"] = sc["arm_threshold"]

            cfg_path = os.path.join(SCRATCH_DIR, "temp_cfg.json")
            with open(cfg_path, "w") as f:
                json.dump(cfg, f, indent=2)

            res = run_mix_eval(fix_path, cfg_path)
            if res:
                delta = res["compressed_bytes"] - base_size
                res["delta_bytes"] = delta
                results[fix_name][sc["name"]] = res
                marker = " [★ GAIN]" if delta < 0 else ""
                print(f"  {sc['name']:<38} Size: {res['compressed_bytes']} B ({delta:+4d} B) | BPC: {res['bpc']:.4f}{marker}")
                if delta < best_delta:
                    best_delta = delta
                    best_name = sc["name"]

        print(f"  >>> Best ARM Configuration for {fix_name}: {best_name} with {best_delta:+d} B savings!")

    # Save summary
    out_json = r"E:\compress\research_program\evaluations\inv004_arm_empirical_sweep_results.json"
    with open(out_json, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nAll results saved to: {out_json}")

if __name__ == "__main__":
    main()
