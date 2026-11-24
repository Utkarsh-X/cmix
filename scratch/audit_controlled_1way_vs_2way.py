import os, sys, time, json, hashlib, subprocess, ctypes
from ctypes import wintypes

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

def measure_run(cmd):
    t0 = time.time()
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    out, err = p.communicate()
    dt = time.time() - t0
    pmc = PROCESS_MEMORY_COUNTERS_EX()
    pmc.cb = ctypes.sizeof(PROCESS_MEMORY_COUNTERS_EX)
    GetProcessMemoryInfo(int(p._handle), ctypes.byref(pmc), pmc.cb)
    return {
        "returncode": p.returncode,
        "stdout": out,
        "stderr": err,
        "wall_time_s": dt,
        "peak_rss_bytes": pmc.PeakWorkingSetSize,
        "peak_rss_mib": pmc.PeakWorkingSetSize / (1024 * 1024),
        "peak_pagefile_bytes": pmc.PeakPagefileUsage,
        "peak_pagefile_mib": pmc.PeakPagefileUsage / (1024 * 1024),
    }

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()

def main():
    ZENITH_BIN = r"zenith\target\release\zenith.exe"
    bin_sha = sha256_file(ZENITH_BIN)
    
    # Git commit
    git_rev = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    
    CFG_1WAY = "scratch/test_cfg_1way.json"
    CFG_2WAY = "scratch/test_cfg_2way.json"
    
    with open(CFG_1WAY) as f:
        cfg_1way_data = json.load(f)
    with open(CFG_2WAY) as f:
        cfg_2way_data = json.load(f)
        
    SCRATCH_DIR = "scratch/rcpp_k_sweep"
    fixtures = [
        ("enwik8_0_1mb", "scratch/scaling_eval/slice_1_mb.dat"),
        ("enwik8_25_26mb", f"{SCRATCH_DIR}/enwik8_25mb_1mb.dat"),
        ("enwik8_50_51mb", f"{SCRATCH_DIR}/enwik8_50mb_1mb.dat"),
        ("alice29", "corpora/canterbury/alice29.txt"),
        ("silesia_xml", f"{SCRATCH_DIR}/silesia_xml_1mb.dat"),
        ("silesia_dickens", f"{SCRATCH_DIR}/silesia_dickens_1mb.dat"),
        ("silesia_ooffice", f"{SCRATCH_DIR}/silesia_ooffice_1mb.dat"),
        ("silesia_mr", f"{SCRATCH_DIR}/silesia_mr_1mb.dat"),
        ("silesia_mozilla", f"{SCRATCH_DIR}/silesia_mozilla_1mb.dat"),
        ("silesia_webster", f"{SCRATCH_DIR}/silesia_webster_1mb.dat"),
    ]
    
    results = []
    tot_input_bytes = 0
    tot_1way_bytes = 0
    tot_2way_bytes = 0
    
    print("=" * 100)
    print("CONTEMPORANEOUS PAIRED AUDIT: 1-WAY vs 2-WAY SET-ASSOCIATIVE RETRIEVAL")
    print(f"Git Revision : {git_rev}")
    print(f"Zenith Binary: {ZENITH_BIN} (SHA-256: {bin_sha})")
    print("=" * 100)
    print(f"{'Fixture':<18} | {'Input (B)':<10} | {'1-Way (B)':<10} | {'2-Way (B)':<10} | {'Delta':<10} | {'Outcome':<8} | {'Invertible'}")
    print("-" * 100)
    
    for name, path in fixtures:
        input_size = os.path.getsize(path)
        input_sha = sha256_file(path)
        tot_input_bytes += input_size
        
        # 1-Way run (mix-compress + mix-decompress)
        out_zx_1way = f"scratch/tmp_audit_{name}_1way.zx"
        out_dec_1way = f"scratch/tmp_audit_{name}_1way.decomp"
        
        enc_1way = measure_run([ZENITH_BIN, "mix-compress", path, "-o", out_zx_1way, "-c", CFG_1WAY])
        assert enc_1way["returncode"] == 0, f"1-way enc failed for {name}"
        sz_1way = os.path.getsize(out_zx_1way)
        zx_1way_sha = sha256_file(out_zx_1way)
        
        dec_1way = measure_run([ZENITH_BIN, "mix-decompress", out_zx_1way, "-o", out_dec_1way, "-c", CFG_1WAY])
        assert dec_1way["returncode"] == 0, f"1-way dec failed for {name}"
        dec_1way_sha = sha256_file(out_dec_1way)
        assert dec_1way_sha == input_sha, f"1-way decompression mismatch on {name}!"
        
        # 2-Way run (mix-compress + mix-decompress)
        out_zx_2way = f"scratch/tmp_audit_{name}_2way.zx"
        out_dec_2way = f"scratch/tmp_audit_{name}_2way.decomp"
        
        enc_2way = measure_run([ZENITH_BIN, "mix-compress", path, "-o", out_zx_2way, "-c", CFG_2WAY])
        assert enc_2way["returncode"] == 0, f"2-way enc failed for {name}"
        sz_2way = os.path.getsize(out_zx_2way)
        zx_2way_sha = sha256_file(out_zx_2way)
        
        dec_2way = measure_run([ZENITH_BIN, "mix-decompress", out_zx_2way, "-o", out_dec_2way, "-c", CFG_2WAY])
        assert dec_2way["returncode"] == 0, f"2-way dec failed for {name}"
        dec_2way_sha = sha256_file(out_dec_2way)
        assert dec_2way_sha == input_sha, f"2-way decompression mismatch on {name}!"
        
        delta = sz_2way - sz_1way
        pct = (delta / sz_1way) * 100.0
        outcome = "WIN" if delta < 0 else "LOSS" if delta > 0 else "TIE"
        
        tot_1way_bytes += sz_1way
        tot_2way_bytes += sz_2way
        
        print(f"{name:<18} | {input_size:>10} | {sz_1way:>10} | {sz_2way:>10} | {delta:>+8} B | {outcome:<8} | YES (100%)")
        
        results.append({
            "fixture": name,
            "path": path,
            "input_bytes": input_size,
            "input_sha256": input_sha,
            "1way": {
                "compressed_bytes": sz_1way,
                "archive_sha256": zx_1way_sha,
                "decompressed_sha256": dec_1way_sha,
                "enc_time_s": enc_1way["wall_time_s"],
                "dec_time_s": dec_1way["wall_time_s"],
                "enc_rss_mib": enc_1way["peak_rss_mib"],
                "enc_pagefile_mib": enc_1way["peak_pagefile_mib"],
                "dec_rss_mib": dec_1way["peak_rss_mib"],
                "dec_pagefile_mib": dec_1way["peak_pagefile_mib"],
            },
            "2way": {
                "compressed_bytes": sz_2way,
                "archive_sha256": zx_2way_sha,
                "decompressed_sha256": dec_2way_sha,
                "enc_time_s": enc_2way["wall_time_s"],
                "dec_time_s": dec_2way["wall_time_s"],
                "enc_rss_mib": enc_2way["peak_rss_mib"],
                "enc_pagefile_mib": enc_2way["peak_pagefile_mib"],
                "dec_rss_mib": dec_2way["peak_rss_mib"],
                "dec_pagefile_mib": dec_2way["peak_pagefile_mib"],
            },
            "delta_bytes": delta,
            "delta_pct": pct,
            "outcome": outcome,
        })
        
        # Cleanup temporary files
        for p in [out_zx_1way, out_dec_1way, out_zx_2way, out_dec_2way]:
            if os.path.exists(p):
                os.remove(p)

    tot_delta = tot_2way_bytes - tot_1way_bytes
    tot_pct = (tot_delta / tot_1way_bytes) * 100.0
    wins = sum(1 for r in results if r["outcome"] == "WIN")
    losses = sum(1 for r in results if r["outcome"] == "LOSS")
    ties = sum(1 for r in results if r["outcome"] == "TIE")
    
    print("-" * 100)
    print(f"{'TOTAL SUITE':<18} | {tot_input_bytes:>10} | {tot_1way_bytes:>10} | {tot_2way_bytes:>10} | {tot_delta:>+8} B | W:{wins}/L:{losses}/T:{ties} | ({tot_pct:+.2f}%)")
    print("=" * 100)
    
    summary = {
        "metadata": {
            "git_revision": git_rev,
            "zenith_binary": ZENITH_BIN,
            "binary_sha256": bin_sha,
            "cfg_1way": cfg_1way_data,
            "cfg_2way": cfg_2way_data,
        },
        "aggregate": {
            "total_input_bytes": tot_input_bytes,
            "total_1way_bytes": tot_1way_bytes,
            "total_2way_bytes": tot_2way_bytes,
            "net_delta_bytes": tot_delta,
            "net_delta_pct": tot_pct,
            "wins": wins,
            "losses": losses,
            "ties": ties,
        },
        "fixtures": results,
    }
    
    out_json = "scratch/audit_controlled_1way_vs_2way_results.json"
    with open(out_json, "w") as f:
        json.dump(summary, f, indent=2)
    print(f"Detailed provenance report saved to: {out_json}")

if __name__ == "__main__":
    main()
