#!/usr/bin/env python3
"""
Retrieval Micro-Architecture Benchmark: 1-Way vs 2-Way vs 4-Way vs 2-Choice Skewed (INV-036)
=============================================================================================
Strict 4.00 MiB Memory Parity Evaluation across 10 Canonical Fixtures & Multi-Scale enwik8.
"""

import os
import sys
import time
import json
import hashlib
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ZENITH_EXE = BASE_DIR / "zenith" / "target" / "release" / "zenith.exe"
RESULTS_JSON = BASE_DIR / "scratch" / "associativity_benchmark_results.json"

SCRATCH_DIR = BASE_DIR / "scratch" / "rcpp_k_sweep"
CANONICAL_FIXTURES = [
    ("enwik8_0_1mb", BASE_DIR / "corpora" / "enwik8" / "enwik8_1mb", 1_000_000),
    ("enwik8_25_26mb", SCRATCH_DIR / "enwik8_25mb_1mb.dat", 1_000_000),
    ("enwik8_50_51mb", SCRATCH_DIR / "enwik8_50mb_1mb.dat", 1_000_000),
    ("alice29", BASE_DIR / "corpora" / "canterbury" / "alice29.txt", 152_089),
    ("silesia_xml", SCRATCH_DIR / "silesia_xml_1mb.dat", 1_000_000),
    ("silesia_dickens", SCRATCH_DIR / "silesia_dickens_1mb.dat", 1_000_000),
    ("silesia_ooffice", SCRATCH_DIR / "silesia_ooffice_1mb.dat", 1_000_000),
    ("silesia_mr", SCRATCH_DIR / "silesia_mr_1mb.dat", 1_000_000),
    ("silesia_mozilla", SCRATCH_DIR / "silesia_mozilla_1mb.dat", 1_000_000),
    ("silesia_webster", SCRATCH_DIR / "silesia_webster_1mb.dat", 1_000_000),
]

MODES = [
    ("1-Way Direct-Mapped", 1, {"rcpp_2way_associative": False, "rcpp_assoc_mode": 1}),
    ("2-Way Associative (Champion)", 2, {"rcpp_2way_associative": True, "rcpp_assoc_mode": 2}),
    ("4-Way Associative", 4, {"rcpp_2way_associative": True, "rcpp_assoc_mode": 4}),
    ("2-Choice Skewed Associative", 5, {"rcpp_2way_associative": True, "rcpp_assoc_mode": 5}),
]

def ensure_fixture(name, path, length):
    if path.exists() and path.stat().st_size == length:
        return True
    
    path.parent.mkdir(parents=True, exist_ok=True)
    if "enwik8" in name:
        enwik8_full = BASE_DIR / "corpora" / "enwik8" / "enwik8"
        if not enwik8_full.exists():
            return False
        with open(enwik8_full, "rb") as f:
            if "10_11mb" in name:
                f.seek(10_000_000)
            elif "50_51mb" in name:
                f.seek(50_000_000)
            elif "0_1mb" in name:
                f.seek(0)
            data = f.read(length)
        with open(path, "wb") as f:
            f.write(data)
        return True
    elif "silesia" in name:
        base_name = name.split("_")[1]
        silesia_file = BASE_DIR / "corpora" / "silesia" / base_name
        if not silesia_file.exists():
            return False
        with open(silesia_file, "rb") as f:
            data = f.read(length)
        with open(path, "wb") as f:
            f.write(data)
        return True
    return False

def run_compression_eval(fixture_path, config_dict, temp_suffix):
    cfg_path = BASE_DIR / "scratch" / f"temp_cfg_{temp_suffix}.json"
    archive_path = BASE_DIR / "scratch" / f"temp_out_{temp_suffix}.zx"
    decomp_path = BASE_DIR / "scratch" / f"temp_decomp_{temp_suffix}.dat"

    # Write config
    full_cfg = {
        "moe_enabled": True,
        "moe_regimes": 7,
        "moe_base_lr": 20,
        "moe_delta_lr": 20,
        "moe_apm_per_regime": True,
        "urcpp_enabled": True,
        "rcpp_vr_enabled": True,
        "rcpp_min_len": 6,
        "rcpp_confidence_factor": 45,
        "rcpp_window_size": 4194304
    }
    full_cfg.update(config_dict)
    with open(cfg_path, "w") as f:
        json.dump(full_cfg, f)

    # Compress
    t0 = time.time()
    comp_cmd = [str(ZENITH_EXE), "mix-compress", str(fixture_path), "-o", str(archive_path), "-c", str(cfg_path)]
    p_comp = subprocess.run(comp_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    t_comp = time.time() - t0
    if p_comp.returncode != 0:
        print(f"[!] Compression failed for {fixture_path.name}: {p_comp.stderr}")
        return None

    comp_size = archive_path.stat().st_size

    # Decompress
    t0_dec = time.time()
    dec_cmd = [str(ZENITH_EXE), "mix-decompress", str(archive_path), "-o", str(decomp_path), "-c", str(cfg_path)]
    p_dec = subprocess.run(dec_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    t_dec = time.time() - t0_dec
    if p_dec.returncode != 0:
        print(f"[!] Decompression failed for {fixture_path.name}: {p_dec.stderr}")
        return None

    # Verify bit-exact SHA-256
    orig_hash = hashlib.sha256(fixture_path.read_bytes()).hexdigest()
    decomp_hash = hashlib.sha256(decomp_path.read_bytes()).hexdigest()
    verified = (orig_hash == decomp_hash)

    # Cleanup
    if archive_path.exists():
        archive_path.unlink()
    if decomp_path.exists():
        decomp_path.unlink()
    if cfg_path.exists():
        cfg_path.unlink()

    return {
        "compressed_bytes": comp_size,
        "encode_time_s": t_comp,
        "decode_time_s": t_dec,
        "verified": verified
    }

def main():
    print("=" * 80)
    print("RETRIEVAL MICRO-ARCHITECTURE BENCHMARK (INV-036)")
    print("Strict 4.00 MiB Memory Parity: 1-Way vs 2-Way vs 4-Way vs 2-Choice Skewed")
    print("=" * 80)

    # 1. Verify fixtures
    for name, path, length in CANONICAL_FIXTURES:
        if not ensure_fixture(name, path, length):
            print(f"[!] Fixture missing or cannot be built: {name}")
            sys.exit(1)

    all_results = {}
    totals = {mode_name: 0 for mode_name, _, _ in MODES}
    wins_vs_2way = {mode_name: 0 for mode_name, _, _ in MODES}

    print(f"\n{'Fixture':<22} | {'1-Way':<10} | {'2-Way (Champ)':<13} | {'4-Way':<10} | {'2-Choice Skew':<13}")
    print("-" * 80)

    for fix_name, fix_path, orig_len in CANONICAL_FIXTURES:
        fixture_row = {}
        row_str = f"{fix_name:<22} |"
        sizes = {}

        for mode_name, mode_id, cfg_dict in MODES:
            res = run_compression_eval(fix_path, cfg_dict, f"{mode_id}_{fix_name}")
            if res is None or not res["verified"]:
                print(f"[!] FAILED on {fix_name} mode {mode_name}")
                sys.exit(1)
            comp_sz = res["compressed_bytes"]
            sizes[mode_name] = comp_sz
            totals[mode_name] += comp_sz
            fixture_row[mode_name] = res

        champ_sz = sizes["2-Way Associative (Champion)"]
        for mode_name, _, _ in MODES:
            sz = sizes[mode_name]
            diff = sz - champ_sz
            if diff < 0:
                wins_vs_2way[mode_name] += 1
            if mode_name == "2-Way Associative (Champion)":
                row_str += f" {sz:>11,} |"
            else:
                row_str += f" {sz:>10,} ({diff:+4d}) |"

        print(row_str)
        all_results[fix_name] = fixture_row

    print("=" * 80)
    print("SUMMARY OF TOTALS (10 Canonical Fixtures, 9,152,089 bytes):")
    champ_total = totals["2-Way Associative (Champion)"]
    for mode_name, _, _ in MODES:
        tot = totals[mode_name]
        diff = tot - champ_total
        pct = (diff / champ_total) * 100.0
        bpc = (tot * 8.0) / 9_152_089
        print(f"  - {mode_name:<28}: {tot:>10,} bytes ({diff:+6d} B / {pct:+.3f}%) | {bpc:.4f} BPC | Wins vs 2-Way: {wins_vs_2way[mode_name]}/10")

    summary_data = {
        "totals": totals,
        "wins_vs_2way": wins_vs_2way,
        "fixtures": all_results
    }
    with open(RESULTS_JSON, "w") as f:
        json.dump(summary_data, f, indent=2)

    print(f"\n[+] Detailed benchmark results saved to {RESULTS_JSON}")

if __name__ == "__main__":
    main()
