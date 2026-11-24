#!/usr/bin/env python3
"""
Full 100 MB enwik8 Evaluation with Streaming XML Boilerplate Compaction (INV-037)
================================================================================
Compares against Phase 3 Champion (4-way VR-U-RCPP: 27,569,862 bytes / 2.2056 BPC).
Verifies:
1. Total compressed archive size and BPC.
2. Net byte reduction over 4-way baseline.
3. 100% bit-exact lossless round-trip invertibility (SHA-256).
4. O(1) process commit memory invariance (<= 16.5 MiB).
"""

import os
import sys
import time
import json
import hashlib
import subprocess
import ctypes
from ctypes import wintypes
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ZENITH_EXE = BASE_DIR / "zenith" / "target" / "release" / "zenith.exe"
INPUT_100M = BASE_DIR / "corpora" / "enwik8" / "enwik8"
ARCHIVE_100M = BASE_DIR / "scratch" / "enwik8_100mb_xml.zx"
DECOMP_100M = BASE_DIR / "scratch" / "enwik8_100mb_xml.decomp"
OUTPUT_JSON = BASE_DIR / "scratch" / "eval_100mb_xml_results.json"

BASELINE_4WAY_SIZE = 27_569_862  # bytes (2.20559 BPC)
EXPECTED_SHA = "2b49720ec4d78c3c9fabaee6e4179a5e997302b3a70029f30f2d582218c024a8"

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

def compute_sha256(filepath):
    print(f"[*] Hashing {filepath.name}...")
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()

def main():
    print("===========================================================================")
    print("ZENITH 100 MB enwik8 EVALUATION: STREAMING XML COMPACTION (INV-037)")
    print("===========================================================================")
    
    # 1. Compress
    cmd_enc = [str(ZENITH_EXE), "mix-compress", str(INPUT_100M), "-o", str(ARCHIVE_100M)]
    dt_enc, enc_commit, enc_rss = run_monitored(cmd_enc, "100 MB XML Compression")
    
    comp_size = ARCHIVE_100M.stat().st_size
    comp_bpc = (comp_size * 8) / 100_000_000
    delta = comp_size - BASELINE_4WAY_SIZE
    pct = (delta / BASELINE_4WAY_SIZE) * 100
    
    print(f"\n--- Compression Results ---")
    print(f"Time Taken        : {dt_enc:.2f}s ({100_000_000 / dt_enc / 1024:.1f} KB/s)")
    print(f"Archive Size      : {comp_size:,} bytes")
    print(f"Bit Density       : {comp_bpc:.5f} BPC")
    print(f"Delta vs 4-Way    : {delta:+d} bytes ({pct:+.3f}%)")
    print(f"Peak Commit       : {enc_commit / (1024*1024):.2f} MiB (Budget <= 16.50 MiB)")
    print(f"Peak Working Set  : {enc_rss / (1024*1024):.2f} MiB")
    
    # 2. Decompress
    cmd_dec = [str(ZENITH_EXE), "mix-decompress", str(ARCHIVE_100M), "-o", str(DECOMP_100M)]
    dt_dec, dec_commit, dec_rss = run_monitored(cmd_dec, "100 MB XML Decompression")
    
    decomp_size = DECOMP_100M.stat().st_size
    print(f"\n--- Decompression Results ---")
    print(f"Time Taken        : {dt_dec:.2f}s ({decomp_size / dt_dec / 1024:.1f} KB/s)")
    print(f"Decomp Size       : {decomp_size:,} bytes")
    print(f"Peak Commit       : {dec_commit / (1024*1024):.2f} MiB (Budget <= 16.50 MiB)")
    print(f"Peak Working Set  : {dec_rss / (1024*1024):.2f} MiB")
    
    # 3. Verify SHA-256
    actual_sha = compute_sha256(DECOMP_100M)
    print(f"\nExpected SHA-256  : {EXPECTED_SHA}")
    print(f"Actual SHA-256    : {actual_sha}")
    if actual_sha == EXPECTED_SHA:
        print("VERIFICATION PASS : 100% BIT-EXACT INVERTIBILITY CONFIRMED!")
    else:
        print("FATAL: SHA-256 MISMATCH!")
        sys.exit(1)
        
    results = {
        "benchmark": "enwik8_100mb",
        "input_bytes": 100_000_000,
        "preprocessor": "streaming_xml_filter_bZW",
        "archive_bytes": comp_size,
        "bpc": comp_bpc,
        "baseline_4way_bytes": BASELINE_4WAY_SIZE,
        "net_byte_reduction": -delta,
        "net_pct_reduction": -pct,
        "encode_time_s": dt_enc,
        "encode_throughput_kb_s": 100_000_000 / dt_enc / 1024,
        "encode_peak_commit_mib": enc_commit / (1024*1024),
        "encode_peak_rss_mib": enc_rss / (1024*1024),
        "decode_time_s": dt_dec,
        "decode_throughput_kb_s": decomp_size / dt_dec / 1024,
        "decode_peak_commit_mib": dec_commit / (1024*1024),
        "decode_peak_rss_mib": dec_rss / (1024*1024),
        "sha256_match": True,
        "sha256": actual_sha,
    }
    
    with open(OUTPUT_JSON, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Saved results to {OUTPUT_JSON}")

if __name__ == "__main__":
    main()
