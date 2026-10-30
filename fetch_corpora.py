#!/usr/bin/env python3
"""
Zenith Automated Benchmark Corpora Fetcher
==========================================
Downloads and verifies standard compression benchmark corpora:
1. Canterbury Corpus (2,810,784 bytes across 11 files)
   Reference: University of Canterbury (Arnold & Bell, 1997)
   URL: https://corpus.canterbury.ac.nz/resources/cantrbry.zip

2. Silesia Corpus (211,938,580 bytes across 12 files)
   Reference: Sebastian Deorowicz, 2003
   URL: https://sun.aei.polsl.pl/~sdeor/corpus/silesia.zip
"""

import os
import sys
import ssl
import zipfile
import urllib.request
import hashlib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CORPORA_DIR = BASE_DIR / "corpora"

CORPORA_CONFIG = {
    "canterbury": {
        "url": "https://corpus.canterbury.ac.nz/resources/cantrbry.zip",
        "zip_name": "cantrbry.zip",
        "dest_dir": CORPORA_DIR / "canterbury",
        "expected_files": [
            "alice29.txt", "asyoulik.txt", "cp.html", "fields.c", "grammar.lsp",
            "kennedy.xls", "lcet10.txt", "plrabn12.txt", "ptt5", "sum", "xargs.1"
        ],
    },
    "silesia": {
        "url": "https://sun.aei.polsl.pl/~sdeor/corpus/silesia.zip",
        "zip_name": "silesia.zip",
        "dest_dir": CORPORA_DIR / "silesia",
        "expected_files": [
            "dickens", "mozilla", "mr", "nci", "ooffice", "osdb",
            "reymont", "samba", "sao", "webster", "xml", "x-ray"
        ],
    }
}

def download_with_progress(url: str, dest_path: Path):
    print(f"[*] Downloading: {url}")
    print(f"    Target:      {dest_path}")
    ctx = ssl._create_unverified_context()
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    
    with urllib.request.urlopen(req, context=ctx, timeout=30) as response:
        total_size = int(response.headers.get("Content-Length", 0))
        downloaded = 0
        chunk_size = 1024 * 128
        
        with open(dest_path, "wb") as f:
            while True:
                chunk = response.read(chunk_size)
                if not chunk:
                    break
                f.write(chunk)
                downloaded += len(chunk)
                if total_size > 0:
                    pct = (downloaded / total_size) * 100.0
                    mb = downloaded / (1024 * 1024)
                    tot_mb = total_size / (1024 * 1024)
                    print(f"\r    Progress: {mb:.2f} MB / {tot_mb:.2f} MB ({pct:.1f}%)", end="", flush=True)
                else:
                    mb = downloaded / (1024 * 1024)
                    print(f"\r    Downloaded: {mb:.2f} MB", end="", flush=True)
        print()

def extract_and_verify(zip_path: Path, target_dir: Path, expected_files: list) -> bool:
    target_dir.mkdir(parents=True, exist_ok=True)
    print(f"[*] Extracting '{zip_path.name}' to '{target_dir}'...")
    
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(target_dir)
        
    print(f"[+] Extraction complete. Verifying files:")
    all_ok = True
    total_bytes = 0
    for fname in expected_files:
        p = target_dir / fname
        if p.exists():
            size = p.stat().st_size
            total_bytes += size
            print(f"    - {fname:<16}: {size:>10,} bytes [OK]")
        else:
            print(f"    - {fname:<16}: [MISSING]")
            all_ok = False
            
    print(f"[+] Total unpacked size: {total_bytes:,} bytes ({total_bytes / (1024*1024):.2f} MB)")
    return all_ok

def fetch_corpus(name: str):
    if name not in CORPORA_CONFIG:
        print(f"[!] Unknown corpus: {name}. Available: {list(CORPORA_CONFIG.keys())}")
        return False
        
    cfg = CORPORA_CONFIG[name]
    CORPORA_DIR.mkdir(parents=True, exist_ok=True)
    zip_dest = CORPORA_DIR / cfg["zip_name"]
    
    # Download if not present or corrupt
    if not zip_dest.exists() or zip_dest.stat().st_size < 1000:
        download_with_progress(cfg["url"], zip_dest)
    else:
        print(f"[+] Cached archive found: {zip_dest} ({zip_dest.stat().st_size:,} bytes)")
        
    return extract_and_verify(zip_dest, cfg["dest_dir"], cfg["expected_files"])

def main():
    target = sys.argv[1].lower() if len(sys.argv) > 1 else "all"
    
    if target in ("all", "canterbury"):
        print("\n" + "=" * 60)
        print("FETCHING CANTERBURY CORPUS")
        print("=" * 60)
        fetch_corpus("canterbury")
        
    if target in ("all", "silesia"):
        print("\n" + "=" * 60)
        print("FETCHING SILESIA CORPUS")
        print("=" * 60)
        fetch_corpus("silesia")

if __name__ == "__main__":
    main()
