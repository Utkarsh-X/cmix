import os, time, ctypes, hashlib, subprocess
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

def measure(cmd):
    t0 = time.time()
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    out, err = p.communicate()
    dt = time.time() - t0
    pmc = PROCESS_MEMORY_COUNTERS_EX()
    pmc.cb = ctypes.sizeof(PROCESS_MEMORY_COUNTERS_EX)
    GetProcessMemoryInfo(int(p._handle), ctypes.byref(pmc), pmc.cb)
    return p.returncode, dt, pmc.PeakWorkingSetSize / (1024*1024), pmc.PeakPagefileUsage / (1024*1024), out, err

ZENITH_BIN = r"zenith\target\release\zenith.exe"
enwik8_path = "corpora/enwik8/enwik8"
assert os.path.exists(enwik8_path), "enwik8 file missing!"

orig_size = os.path.getsize(enwik8_path)
print(f"Original enwik8 size: {orig_size} bytes")

# Compute original SHA-256 in blocks
h = hashlib.sha256()
with open(enwik8_path, "rb") as f:
    while chunk := f.read(1024 * 1024):
        h.update(chunk)
orig_sha256 = h.hexdigest()
print(f"Original enwik8 SHA-256: {orig_sha256}")

comp_path = "scratch/enwik8_100mb.zx"
decomp_path = "scratch/enwik8_100mb.decomp"

# 1. Compress
print(f"Starting 100 MB enwik8 compression via bounded streaming engine...")
rc, dt_enc, rss_enc, commit_enc, out, err = measure([ZENITH_BIN, "mix-compress", enwik8_path, "-o", comp_path])
assert rc == 0, f"Compression failed: {err}"

comp_sz = os.path.getsize(comp_path)
bpc = (comp_sz * 8.0) / orig_size
speed_enc = (orig_size / 1024.0) / dt_enc

print("=" * 60)
print(f"100 MB COMPRESSION RESULTS:")
print(f"Compressed Size  : {comp_sz} bytes")
print(f"Compression Ratio: {orig_size / comp_sz:.3f}x")
print(f"Entropy Density  : {bpc:.4f} BPC")
print(f"Encode Time      : {dt_enc:.2f} s ({speed_enc:.1f} KB/s)")
print(f"Peak RSS (Enc)   : {rss_enc:.2f} MiB")
print(f"Peak Commit (Enc): {commit_enc:.2f} MiB")
print("=" * 60)

# 2. Decompress
print(f"Starting 100 MB enwik8 decompression via bounded streaming engine...")
rc, dt_dec, rss_dec, commit_dec, out, err = measure([ZENITH_BIN, "mix-decompress", comp_path, "-o", decomp_path])
assert rc == 0, f"Decompression failed: {err}"

decomp_sz = os.path.getsize(decomp_path)
speed_dec = (decomp_sz / 1024.0) / dt_dec

print("=" * 60)
print(f"100 MB DECOMPRESSION RESULTS:")
print(f"Decompressed Size: {decomp_sz} bytes")
print(f"Decode Time      : {dt_dec:.2f} s ({speed_dec:.1f} KB/s)")
print(f"Peak RSS (Dec)   : {rss_dec:.2f} MiB")
print(f"Peak Commit (Dec): {commit_dec:.2f} MiB")
print("=" * 60)

# 3. Verify SHA-256 in blocks
h_dec = hashlib.sha256()
with open(decomp_path, "rb") as f:
    while chunk := f.read(1024 * 1024):
        h_dec.update(chunk)
decomp_sha256 = h_dec.hexdigest()

print(f"Decompressed SHA-256: {decomp_sha256}")
assert orig_sha256 == decomp_sha256, "FATAL: 100 MB SHA-256 mismatch!"
print(">>> 100% BIT-EXACT LOSSLESS INVERTIBILITY VERIFIED ON FULL 100 MB ENWIK8! <<<")

# Save results json
import json
results = {
    "orig_size": orig_size,
    "comp_size": comp_sz,
    "ratio": orig_size / comp_sz,
    "bpc": bpc,
    "dt_enc": dt_enc,
    "speed_enc_kbs": speed_enc,
    "rss_enc_mib": rss_enc,
    "commit_enc_mib": commit_enc,
    "dt_dec": dt_dec,
    "speed_dec_kbs": speed_dec,
    "rss_dec_mib": rss_dec,
    "commit_dec_mib": commit_dec,
    "orig_sha256": orig_sha256,
    "decomp_sha256": decomp_sha256,
    "verified": True,
}
with open("scratch/enwik8_100mb_results.json", "w") as f:
    json.dump(results, f, indent=2)

# Remove temporary decompressed file to save 100 MB disk space
if os.path.exists(decomp_path):
    os.remove(decomp_path)
    print("Cleaned up temporary 100 MB decompressed file.")
