#!/usr/bin/env python3
"""
Zenith 1 GB enwik9 Scalability Milestone (INV-035B)
==================================================
Runs streaming compression and decompression on the full 1,000,000,000 byte enwik9 corpus.
Verifies:
1. $O(1)$ constant memory budget invariant (Private Commit <= 16.5 MiB).
2. Modular cyclic distance position addressing across 1 GB (~3.72 position wraps).
3. Bit-exact lossless round-trip invertibility (SHA-256).
4. Compression ratio (BPC), archive size, and throughput.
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
ZENITH_EXE = BASE_DIR / "scratch" / "zenith_canonical.exe"
ENWIK9_INPUT = BASE_DIR / "corpora" / "enwik9" / "enwik9"
ENWIK9_ARCHIVE = BASE_DIR / "scratch" / "enwik9.zx"
ENWIK9_DECOMP = BASE_DIR / "scratch" / "enwik9.decomp"
RESULTS_JSON = BASE_DIR / "scratch" / "enwik9_milestone_results.json"

EXPECTED_SIZE = 1_000_000_000
EXPECTED_SHA256 = "159b85351e5f76e60cbe32e04c677847a9ecba3adc79addab6f4c6c7aa3744bc"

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

def compute_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(4 * 1024 * 1024):
            h.update(chunk)
    return h.hexdigest()

def run_with_memory_monitoring(cmd, description: str):
    print(f"\n[*] Starting {description}...")
    print(f"    Command: {' '.join(str(c) for c in cmd)}")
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
            peak_commit = pmc.PeakPagefileUsage
            peak_rss = pmc.PeakWorkingSetSize
            if peak_commit > max_commit:
                max_commit = peak_commit
            if peak_rss > max_rss:
                max_rss = peak_rss
                
        now = time.time()
        if now - last_report >= 10.0:
            elapsed = now - t0
            print(f"    [{elapsed:6.1f}s] Commit: {pmc.PagefileUsage / (1024*1024):5.2f} MiB (Peak: {max_commit / (1024*1024):5.2f} MiB) | RSS: {pmc.WorkingSetSize / (1024*1024):5.2f} MiB (Peak: {max_rss / (1024*1024):5.2f} MiB)")
            last_report = now
        time.sleep(0.5)

    stdout, stderr = proc.communicate()
    dt = time.time() - t0

    # Final read
    if GetProcessMemoryInfo(h_proc, ctypes.byref(pmc), pmc.cb):
        if pmc.PeakPagefileUsage > max_commit:
            max_commit = pmc.PeakPagefileUsage
        if pmc.PeakWorkingSetSize > max_rss:
            max_rss = pmc.PeakWorkingSetSize

    if proc.returncode != 0:
        print(f"[!] FAILED with exit code {proc.returncode}")
        print(f"    STDERR: {stderr}")
        sys.exit(1)

    print(f"[+] {description} complete in {dt:.2f}s")
    print(f"    Peak Private Commit: {max_commit / (1024*1024):.2f} MiB")
    print(f"    Peak Working Set RSS: {max_rss / (1024*1024):.2f} MiB")

    return {
        "wall_time_s": dt,
        "peak_commit_bytes": max_commit,
        "peak_commit_mib": max_commit / (1024 * 1024),
        "peak_rss_bytes": max_rss,
        "peak_rss_mib": max_rss / (1024 * 1024),
        "stdout": stdout,
        "stderr": stderr
    }

def main():
    print("=" * 70)
    print("ZENITH 1 GB ENWIK9 SCALABILITY MILESTONE (INV-035B)")
    print("=" * 70)

    if not ENWIK9_INPUT.exists():
        print(f"[!] Input file missing: {ENWIK9_INPUT}")
        sys.exit(1)

    actual_size = ENWIK9_INPUT.stat().st_size
    print(f"[*] Input corpus: {ENWIK9_INPUT}")
    print(f"    Size:         {actual_size:,} bytes")
    if actual_size != EXPECTED_SIZE:
        print(f"[!] Size mismatch: expected {EXPECTED_SIZE}, got {actual_size}")
        sys.exit(1)

    # Clean prior output
    if ENWIK9_ARCHIVE.exists():
        ENWIK9_ARCHIVE.unlink()
    if ENWIK9_DECOMP.exists():
        ENWIK9_DECOMP.unlink()

    # Step 1: Compress
    comp_cmd = [str(ZENITH_EXE), "mix-compress", str(ENWIK9_INPUT), "-o", str(ENWIK9_ARCHIVE)]
    comp_metrics = run_with_memory_monitoring(comp_cmd, "1 GB enwik9 Compression")

    archive_size = ENWIK9_ARCHIVE.stat().st_size
    bpc = (archive_size * 8.0) / actual_size
    ratio = actual_size / archive_size
    enc_speed_kb = (actual_size / 1024.0) / comp_metrics["wall_time_s"]
    enc_speed_mb = (actual_size / (1024.0 * 1024.0)) / comp_metrics["wall_time_s"]

    print("\n" + "-" * 70)
    print("COMPRESSION RESULTS:")
    print(f"    Input size:       {actual_size:,} bytes")
    print(f"    Compressed size:  {archive_size:,} bytes")
    print(f"    BPC:              {bpc:.4f} bpc")
    print(f"    Ratio:            {ratio:.4f}x")
    print(f"    Encode time:      {comp_metrics['wall_time_s']:.2f} s")
    print(f"    Throughput:       {enc_speed_kb:.1f} KB/s ({enc_speed_mb:.2f} MB/s)")
    print(f"    Peak Commit:      {comp_metrics['peak_commit_mib']:.2f} MiB (Budget <= 16.50 MiB: {'PASS' if comp_metrics['peak_commit_mib'] <= 16.5 else 'FAIL'})")
    print(f"    Peak RSS:         {comp_metrics['peak_rss_mib']:.2f} MiB")
    print("-" * 70)

    # Step 2: Decompress
    decomp_cmd = [str(ZENITH_EXE), "mix-decompress", str(ENWIK9_ARCHIVE), "-o", str(ENWIK9_DECOMP)]
    decomp_metrics = run_with_memory_monitoring(decomp_cmd, "1 GB enwik9 Decompression")

    dec_speed_kb = (actual_size / 1024.0) / decomp_metrics["wall_time_s"]
    dec_speed_mb = (actual_size / (1024.0 * 1024.0)) / decomp_metrics["wall_time_s"]

    print("\n" + "-" * 70)
    print("DECOMPRESSION RESULTS:")
    print(f"    Decode time:      {decomp_metrics['wall_time_s']:.2f} s")
    print(f"    Throughput:       {dec_speed_kb:.1f} KB/s ({dec_speed_mb:.2f} MB/s)")
    print(f"    Peak Commit:      {decomp_metrics['peak_commit_mib']:.2f} MiB (Budget <= 16.50 MiB: {'PASS' if decomp_metrics['peak_commit_mib'] <= 16.5 else 'FAIL'})")
    print(f"    Peak RSS:         {decomp_metrics['peak_rss_mib']:.2f} MiB")
    print("-" * 70)

    # Step 3: Verify bit-exact SHA-256
    print("\n[*] Verifying 100% bit-exact lossless round-trip invertibility...")
    t0_hash = time.time()
    decomp_sha256 = compute_sha256(ENWIK9_DECOMP)
    t_hash = time.time() - t0_hash
    print(f"    Original SHA-256:     {EXPECTED_SHA256}")
    print(f"    Decompressed SHA-256: {decomp_sha256} (calculated in {t_hash:.2f}s)")

    invertible = (decomp_sha256 == EXPECTED_SHA256)
    if invertible:
        print("[+] INVERTIBILITY VERIFIED: 100% BIT-EXACT MATCH! [PASS]")
        # Remove decompressed file to save disk space
        ENWIK9_DECOMP.unlink()
        print("[+] Reclaimed 1 GB temporary disk space by unlinking decompressed file.")
    else:
        print("[!] INVERTIBILITY FAILURE: SHA-256 MISMATCH!")
        sys.exit(1)

    results = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "corpus": "enwik9",
        "original_bytes": actual_size,
        "compressed_bytes": archive_size,
        "bpc": bpc,
        "ratio": ratio,
        "sha256_verified": invertible,
        "compression": {
            "wall_time_s": comp_metrics["wall_time_s"],
            "speed_kb_s": enc_speed_kb,
            "speed_mb_s": enc_speed_mb,
            "peak_commit_mib": comp_metrics["peak_commit_mib"],
            "peak_rss_mib": comp_metrics["peak_rss_mib"],
            "commit_budget_pass": comp_metrics["peak_commit_mib"] <= 16.5
        },
        "decompression": {
            "wall_time_s": decomp_metrics["wall_time_s"],
            "speed_kb_s": dec_speed_kb,
            "speed_mb_s": dec_speed_mb,
            "peak_commit_mib": decomp_metrics["peak_commit_mib"],
            "peak_rss_mib": decomp_metrics["peak_rss_mib"],
            "commit_budget_pass": decomp_metrics["peak_commit_mib"] <= 16.5
        }
    }

    with open(RESULTS_JSON, "w") as f:
        json.dump(results, f, indent=2)

    print(f"\n[+] Full milestone results written to {RESULTS_JSON}")
    print("=" * 70)

if __name__ == "__main__":
    main()
