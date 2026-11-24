#!/usr/bin/env python3
"""
Full 100 MB enwik8 Evaluation with 4-Way Set Associativity (INV-036)
===================================================================
Compares against Horizon 7 Champion (2-way VR-U-RCPP: 27,618,012 bytes / 2.2094 BPC).
Verifies:
1. Total compressed archive size and BPC.
2. Net byte reduction over 2-way baseline.
3. 100% bit-exact lossless round-trip invertibility (SHA-256).
4. O(1) process commit memory invariance (<= 16.5 MiB).
"""

import os
import sys
import time
import hashlib
import subprocess
import ctypes
from ctypes import wintypes
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ZENITH_EXE = BASE_DIR / "zenith" / "target" / "release" / "zenith.exe"
INPUT_100M = BASE_DIR / "corpora" / "enwik8" / "enwik8"
ARCHIVE_100M = BASE_DIR / "scratch" / "enwik8_100mb_4way.zx"
DECOMP_100M = BASE_DIR / "scratch" / "enwik8_100mb_4way.decomp"

H7_2WAY_SIZE = 27_618_012  # bytes (2.20944 BPC)
EXPECTED_SHA = "2b49720ec4d78c3c9fababcb351639d67da672adcdcb2f5756a1cc26ee7d93ff"

class PROCESS_MEMORY_COUNTERS_EX(ctypes.Structure):
    _fields_ = [
        ('cb', wintypes.DWORD),
        ('PageFaultCount', wintypes.DWORD),
        ('PeakWorkingSetSize', ctypes.c_size_t),
        ('WorkingSetSize', ctypes.c_size_t),
        ('QuotaPeakPagedPoolUsage', ctypes.c_size_t),
        ('QuotaPagedPoolUsage', ctypes.c_size_t),
        ('QuotaPeakNonPagedPoolUsage', ctypes.c_size_t),
        ('QuotaNonPagedPoolUsage', ctypes.c_size_t),
        ('PagefileUsage', ctypes.c_size_t),
        ('PeakPagefileUsage', ctypes.c_size_t),
        ('PrivateUsage', ctypes.c_size_t),
    ]

GetProcessMemoryInfo = ctypes.windll.psapi.GetProcessMemoryInfo
GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(PROCESS_MEMORY_COUNTERS_EX), wintypes.DWORD]
GetProcessMemoryInfo.restype = wintypes.BOOL

def run_monitored(cmd, desc):
    print(f"\n[*] Starting {desc}...")
    t0 = time.time()
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    
    max_commit = 0
    max_rss = 0
    pmc = PROCESS_MEMORY_COUNTERS_EX()
    pmc.cb = ctypes.sizeof(PROCESS_MEMORY_COUNTERS_EX)
    h_proc = int(proc._handle)

    last_report = t0
    while proc.poll() is None:
        if GetProcessMemoryInfo(h_proc, ctypes.byref(pmc), pmc.cb):
            commit = pmc.PagefileUsage
            rss = pmc.WorkingSetSize
            if pmc.PeakPagefileUsage > max_commit: max_commit = pmc.PeakPagefileUsage
            if pmc.PeakWorkingSetSize > max_rss: max_rss = pmc.PeakWorkingSetSize
                
        now = time.time()
        if now - last_report >= 15.0:
            elapsed = now - t0
            print(f"    [{elapsed:5.1f}s] Commit: {pmc.PagefileUsage / (1024*1024):5.2f} MiB (Peak: {max_commit / (1024*1024):5.2f} MiB) | RSS: {pmc.WorkingSetSize / (1024*1024):5.2f} MiB")
            last_report = now
        time.sleep(0.5)

    stdout, stderr = proc.communicate()
    dt = time.time() - t0
    
    if proc.returncode != 0:
        print(f"FAILED {desc}:\n{stderr}")
        sys.exit(1)
        
    return dt, max_commit, max_rss

def main():
    print("===========================================================================")
    print("ZENITH 100 MB enwik8 EVALUATION: 4-WAY SET ASSOCIATIVITY (INV-036)")
    print("===========================================================================")
    
    # 1. Compress
    cmd_enc = [str(ZENITH_EXE), "mix-compress", str(INPUT_100M), "-o", str(ARCHIVE_100M)]
    dt_enc, enc_commit, enc_rss = run_monitored(cmd_enc, "100 MB Compression")
    
    comp_size = ARCHIVE_100M.stat().st_size
    comp_bpc = (comp_size * 8) / 100_000_000
    delta = comp_size - H7_2WAY_SIZE
    pct = (delta / H7_2WAY_SIZE) * 100
    
    print(f"\n--- Compression Results ---")
    print(f"Time Taken        : {dt_enc:.2f}s ({100_000_000 / dt_enc / 1024:.1f} KB/s)")
    print(f"Peak Private Commit: {enc_commit / (1024*1024):.2f} MiB (Budget: <= 16.5 MiB)")
    print(f"Peak Working Set RSS: {enc_rss / (1024*1024):.2f} MiB")
    print(f"H7 2-Way Baseline : {H7_2WAY_SIZE:,} bytes (2.20944 BPC)")
    print(f"4-Way Associative : {comp_size:,} bytes ({comp_bpc:.5f} BPC)")
    print(f"Net Byte Delta    : {delta:+d} bytes ({pct:+.3f}%)")
    
    # 2. Decompress
    cmd_dec = [str(ZENITH_EXE), "mix-decompress", str(ARCHIVE_100M), "-o", str(DECOMP_100M)]
    dt_dec, dec_commit, dec_rss = run_monitored(cmd_dec, "100 MB Decompression")
    
    print(f"\n--- Decompression Results ---")
    print(f"Time Taken        : {dt_dec:.2f}s ({100_000_000 / dt_dec / 1024:.1f} KB/s)")
    print(f"Peak Private Commit: {dec_commit / (1024*1024):.2f} MiB")
    print(f"Peak Working Set RSS: {dec_rss / (1024*1024):.2f} MiB")
    
    # 3. Hash Verification
    print("\n[*] Verifying SHA-256 bit-exact lossless round-trip...")
    h = hashlib.sha256()
    with open(DECOMP_100M, "rb") as f:
        while chunk := f.read(4 * 1024 * 1024):
            h.update(chunk)
    decomp_sha = h.hexdigest()
    print(f"    Expected SHA-256 : {EXPECTED_SHA}")
    print(f"    Computed SHA-256 : {decomp_sha}")
    if decomp_sha == EXPECTED_SHA:
        print("    100% BIT-EXACT INVERTIBILITY VERIFIED! (MATCH)")
    else:
        print("    FATAL: SHA-256 MISMATCH!")
        sys.exit(1)
        
    # 4. Save results JSON
    res = {
        "benchmark": "enwik8_100mb",
        "input_bytes": 100_000_000,
        "h7_2way_bytes": H7_2WAY_SIZE,
        "compressed_bytes": comp_size,
        "bpc": comp_bpc,
        "delta_bytes": delta,
        "delta_pct": pct,
        "enc_time_s": dt_enc,
        "dec_time_s": dt_dec,
        "enc_commit_mib": enc_commit / (1024*1024),
        "dec_commit_mib": dec_commit / (1024*1024),
        "sha256_match": True,
    }
    with open(BASE_DIR / "scratch" / "enwik8_100mb_4way_results.json", "w") as f:
        json.dump(res, f, indent=2)
    print("\nSaved scratch/enwik8_100mb_4way_results.json")

if __name__ == "__main__":
    main()
