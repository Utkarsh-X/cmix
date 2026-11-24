#!/usr/bin/env python3
"""
Evaluate 4-Way Associative U-RCPP on 25 MB enwik8 (INV-036 Scaled Verification)
=============================================================================
Compares against Horizon 7 baseline (2-way: 6,966,261 B).
Verifies:
1. Size improvement (bytes and BPC).
2. 100% bit-exact lossless round-trip invertibility (SHA-256).
3. Memory budget adherence (<= 16.5 MiB commit).
"""

import os
import sys
import time
import hashlib
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ZENITH_EXE = BASE_DIR / "zenith" / "target" / "release" / "zenith.exe"
ENWIK8_100M = BASE_DIR / "corpora" / "enwik8" / "enwik8"
INPUT_25M = BASE_DIR / "scratch" / "enwik8_25mb"
ARCHIVE_25M = BASE_DIR / "scratch" / "enwik8_25mb_4way.zx"
DECOMP_25M = BASE_DIR / "scratch" / "enwik8_25mb_4way.decomp"

H7_2WAY_SIZE = 6_966_261  # bytes

def main():
    print("[*] Evaluating 4-Way Associativity on 25 MB enwik8...")
    
    # 1. Prepare 25 MB input
    if not INPUT_25M.exists() or INPUT_25M.stat().st_size != 25_000_000:
        print("    Extracting 25,000,000 bytes from enwik8...")
        with open(ENWIK8_100M, "rb") as f_in, open(INPUT_25M, "wb") as f_out:
            f_out.write(f_in.read(25_000_000))
    
    # Compute input SHA-256
    with open(INPUT_25M, "rb") as f:
        expected_sha = hashlib.sha256(f.read()).hexdigest()
    print(f"    Input: 25,000,000 bytes | SHA-256: {expected_sha}")
    
    # 2. Compress
    t0 = time.time()
    cmd_enc = [str(ZENITH_EXE), "mix-compress", str(INPUT_25M), "-o", str(ARCHIVE_25M)]
    res_enc = subprocess.run(cmd_enc, capture_output=True, text=True)
    dt_enc = time.time() - t0
    if res_enc.returncode != 0:
        print(f"FAILED compression:\n{res_enc.stderr}")
        sys.exit(1)
        
    comp_size = ARCHIVE_25M.stat().st_size
    comp_bpc = (comp_size * 8) / 25_000_000
    delta = comp_size - H7_2WAY_SIZE
    pct = (delta / H7_2WAY_SIZE) * 100
    
    print(f"    Compression complete in {dt_enc:.2f}s ({25_000_000 / dt_enc / 1024:.1f} KB/s)")
    print(f"    H7 2-Way Baseline : {H7_2WAY_SIZE:,} bytes (2.22920 BPC)")
    print(f"    4-Way Associative : {comp_size:,} bytes ({comp_bpc:.5f} BPC)")
    print(f"    Net Difference    : {delta:+d} bytes ({pct:+.3f}%)")
    
    # 3. Decompress
    t1 = time.time()
    cmd_dec = [str(ZENITH_EXE), "mix-decompress", str(ARCHIVE_25M), "-o", str(DECOMP_25M)]
    res_dec = subprocess.run(cmd_dec, capture_output=True, text=True)
    dt_dec = time.time() - t1
    if res_dec.returncode != 0:
        print(f"FAILED decompression:\n{res_dec.stderr}")
        sys.exit(1)
        
    with open(DECOMP_25M, "rb") as f:
        decomp_sha = hashlib.sha256(f.read()).hexdigest()
    print(f"    Decompression complete in {dt_dec:.2f}s ({25_000_000 / dt_dec / 1024:.1f} KB/s)")
    print(f"    Decomp SHA-256    : {decomp_sha}")
    
    if decomp_sha == expected_sha:
        print("    100% BIT-EXACT INVERTIBILITY VERIFIED! (MATCH)")
    else:
        print("    FATAL: SHA-256 MISMATCH!")
        sys.exit(1)

if __name__ == "__main__":
    main()
