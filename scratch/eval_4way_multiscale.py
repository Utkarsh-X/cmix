#!/usr/bin/env python3
"""
Multi-Scale Evaluation of 4-Way Set Associativity vs 2-Way Champion (INV-036)
=============================================================================
Tests enwik8 at 100 KB, 1 MB, 5 MB, and 10 MB under strict 4.00 MiB memory parity.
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
ENWIK8_FULL = BASE_DIR / "corpora" / "enwik8" / "enwik8"

SLICES = [
    ("100 KB", 100_000, BASE_DIR / "corpora" / "enwik8" / "enwik8_100kb"),
    ("1 MB", 1_000_000, BASE_DIR / "corpora" / "enwik8" / "enwik8_1mb"),
    ("5 MB", 5_000_000, BASE_DIR / "scratch" / "enwik8_5mb.dat"),
    ("10 MB", 10_000_000, BASE_DIR / "corpora" / "enwik8" / "enwik8_10mb"),
]

def ensure_slices():
    with open(ENWIK8_FULL, "rb") as f:
        data_10m = f.read(10_000_000)
    for name, length, path in SLICES:
        if not path.exists() or path.stat().st_size != length:
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "wb") as f:
                f.write(data_10m[:length])

def run_eval(slice_path, assoc_mode):
    cfg_path = BASE_DIR / "scratch" / f"temp_cfg_m{assoc_mode}.json"
    out_path = BASE_DIR / "scratch" / f"temp_out_m{assoc_mode}.zx"
    decomp_path = BASE_DIR / "scratch" / f"temp_decomp_m{assoc_mode}.dat"

    cfg = {
        "moe_enabled": True,
        "moe_regimes": 7,
        "moe_base_lr": 20,
        "moe_delta_lr": 20,
        "moe_apm_per_regime": True,
        "urcpp_enabled": True,
        "rcpp_vr_enabled": True,
        "rcpp_2way_associative": True,
        "rcpp_assoc_mode": assoc_mode,
        "rcpp_min_len": 6,
        "rcpp_confidence_factor": 45,
        "rcpp_window_size": 4194304
    }
    with open(cfg_path, "w") as f:
        json.dump(cfg, f)

    t0 = time.time()
    p_comp = subprocess.run([str(ZENITH_EXE), "mix-compress", str(slice_path), "-o", str(out_path), "-c", str(cfg_path)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    t_comp = time.time() - t0
    assert p_comp.returncode == 0, f"Comp failed: {p_comp.stderr}"
    sz = out_path.stat().st_size

    t0_dec = time.time()
    p_dec = subprocess.run([str(ZENITH_EXE), "mix-decompress", str(out_path), "-o", str(decomp_path), "-c", str(cfg_path)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    t_dec = time.time() - t0_dec
    assert p_dec.returncode == 0, f"Decomp failed: {p_dec.stderr}"

    # Verify sha256
    orig_hash = hashlib.sha256(slice_path.read_bytes()).hexdigest()
    dec_hash = hashlib.sha256(decomp_path.read_bytes()).hexdigest()
    assert orig_hash == dec_hash, "SHA256 mismatch!"

    # Clean
    out_path.unlink()
    decomp_path.unlink()
    cfg_path.unlink()

    return sz, t_comp, t_dec

def main():
    print("=" * 80)
    print("MULTI-SCALE EVALUATION: 2-WAY CHAMPION vs 4-WAY ASSOCIATIVITY")
    print("Strict 4.00 MiB Memory Parity")
    print("=" * 80)
    ensure_slices()

    print(f"{'Scale':<10} | {'Input Size':<12} | {'2-Way Champ':<12} | {'4-Way Assoc':<12} | {'Delta':<10} | {'Outcome'}")
    print("-" * 80)

    for name, length, path in SLICES:
        sz_2way, t_c2, t_d2 = run_eval(path, 2)
        sz_4way, t_c4, t_d4 = run_eval(path, 4)
        delta = sz_4way - sz_2way
        pct = (delta / sz_2way) * 100.0
        outcome = "WIN (-)" if delta < 0 else ("TIE" if delta == 0 else "LOSS (+)")
        print(f"{name:<10} | {length:>10,} B | {sz_2way:>10,} B | {sz_4way:>10,} B | {delta:+8d} B ({pct:+.3f}%) | {outcome}")

    print("=" * 80)

if __name__ == "__main__":
    main()
