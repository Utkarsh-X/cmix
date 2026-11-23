#!/usr/bin/env python3
"""
INV-007 Multi-Partition Benchmark Matrix Runner
Evaluates Zenith Context Mixing with and without Live RCPP across 5 diverse text partitions.
Records compressed size, BPC, throughput, and lossless invertibility.
"""

import subprocess
import json
import os
import re

ZENITH_BIN = r"E:\compress\zenith\target\release\zenith.exe"
CFG_DISABLED = r"E:\compress\research_program\evaluations\zenith_rcpp_disabled.json"
CFG_CHAMPION = r"E:\compress\research_program\evaluations\zenith_rcpp_champion_enwik8_100kb.json"

FIXTURES = [
    ("Tier 1 Fixture (15 KB)", r"E:\compress\test_15k.dat"),
    ("enwik8 Partition 1 (Offset 0, 100 KB)", r"E:\compress\corpora\enwik8\enwik8_100kb"),
    ("enwik8 Partition 2 (Offset 25 MB, 100 KB)", r"E:\compress\scratch\enwik8_25mb_100k.dat"),
    ("enwik8 Partition 3 (Offset 50 MB, 100 KB)", r"E:\compress\scratch\enwik8_50mb_100k.dat"),
    ("enwik8 Partition 4 (Offset 75 MB, 100 KB)", r"E:\compress\scratch\enwik8_75mb_100k.dat"),
]

CONFIGS = [
    ("Baseline (9 Models, RCPP Disabled)", CFG_DISABLED),
    ("Live RCPP Default (10 Models)", None),
    ("Live RCPP Calibrated Champion (10 Models)", CFG_CHAMPION),
]

def run_eval(fixture_path, config_path):
    cmd = [ZENITH_BIN, "mix-eval", fixture_path]
    if config_path:
        cmd.extend(["-c", config_path])
    
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        print(f"FAILED: {proc.stderr}")
        return None
    
    out = proc.stdout
    # Parse compressed size
    m_size = re.search(r"Compressed size:\s+(\d+)\s+bytes", out)
    m_bpc = re.search(r"Entropy Density:\s+([\d\.]+)\s+BPC", m_size.string if m_size else out)
    m_speed = re.search(r"Encode throughput:\s+([\d\.]+)\s+KB/s\s+\(([\d\.]+)\s+s\)", out)
    m_pass = "PASS!" in out
    
    return {
        "compressed_bytes": int(m_size.group(1)) if m_size else None,
        "bpc": float(m_bpc.group(1)) if m_bpc else None,
        "speed_kbs": float(m_speed.group(1)) if m_speed else None,
        "time_s": float(m_speed.group(2)) if m_speed else None,
        "lossless_pass": m_pass,
    }

def main():
    results = {}
    print("=" * 80)
    print("STARTING INV-007 MULTI-PARTITION EMPIRICAL BENCHMARK MATRIX")
    print("=" * 80)

    for fix_name, fix_path in FIXTURES:
        print(f"\n>>> Fixture: {fix_name} ({fix_path})")
        results[fix_name] = {}
        for cfg_name, cfg_path in CONFIGS:
            res = run_eval(fix_path, cfg_path)
            results[fix_name][cfg_name] = res
            status = "PASS" if res and res["lossless_pass"] else "FAIL"
            if res:
                print(f"  [{cfg_name}]: {res['compressed_bytes']:,} B | {res['bpc']:.4f} BPC | {res['speed_kbs']:.1f} KB/s ({res['time_s']:.2f}s) | Invertible: {status}")
            else:
                print(f"  [{cfg_name}]: RUN FAILED")

    out_json = r"E:\compress\research_program\evaluations\inv007_benchmark_matrix_results.json"
    with open(out_json, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nSaved raw benchmark matrix results to {out_json}")

if __name__ == "__main__":
    main()
