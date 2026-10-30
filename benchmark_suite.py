"""
Comprehensive Benchmarking and Stress-Testing Suite for Zenith HyperCompress vs Industry Standards.

Compares:
- Zenith HyperCompress (OG-ANS / FNCM / BPT / BWT Poly-Engine)
- zlib (Deflate Level 9)
- bz2 (BZip2 Level 9)
- lzma (LZMA2 / XZ Level 9)
- brotli (Brotli Quality 11)
- zopfli (Google Ultra Deflate)

Evaluates on 7 distinct data modalities:
1. Structured JSON / Source Code
2. Natural Language Prose (Calgary-style English text)
3. DNA Genomic Sequence (Tandem & Interspersed Repeats)
4. Scientific Float / Telemetry Time-Series
5. Binary Bytecode / Assembly Emulation
6. Scale-Free Recursive Grammar Patterns
7. High-Entropy Encrypted / Random Payload

Verifies 100% Bit-Exact SHA-256 Integrity.
"""

import time
import math
import struct
import hashlib
import json
import zlib
import bz2
import lzma
import brotli
import zopfli.zlib

from zenith_compressor import ZenithCompressor

def generate_datasets():
    datasets = {}

    # 1. Structured JSON / Web Payload
    record = '{"id": %d, "user": "user_%d@service.internal", "action": "AUTH_LOGIN_SUCCESS", "timestamp": %d, "meta": {"region": "us-east-1", "retries": 0, "status": 200}}\n'
    json_data = "".join(record % (i, i % 25, 1700000000 + i * 15) for i in range(120)).encode("utf-8")
    datasets["1. Structured JSON"] = json_data

    # 2. Natural Language Prose (Silesia / Calgary style)
    prose = (
        "Lossless data compression algorithms exploit statistical redundancy to represent information using fewer bits "
        "than the original representation. In information theory, the fundamental theoretical lower bound is given by the "
        "Shannon entropy of the source distribution. While universal compression algorithms like Lempel-Ziv parsing asymptotically "
        "approach entropy for stationary ergodic processes, real-world data contains non-local grammar hierarchies, orthogonal bit "
        "correlations, and high-order context transitions that sliding-window dictionary coders cannot capture efficiently. "
        "By decomposing the source into structural grammars, multi-plane bit transpositions, and vectorized context mixtures, "
        "next-generation compression engines surpass classical industry heuristics.\n"
    ) * 15
    datasets["2. Natural Language Text"] = prose.encode("utf-8")

    # 3. DNA Genomic Sequence (Long tandem repeats and nested motifs)
    motif_a = "ATGCGATCGATCGATC"
    motif_b = "CGATCGTAGCTAGCTA"
    motif_c = "TTTAAAGGGCCCATGC"
    dna_str = (motif_a * 8 + motif_b * 6 + motif_a * 4 + motif_c * 10) * 12
    datasets["3. DNA Genomic Sequence"] = dna_str.encode("ascii")

    # 4. Scientific Float / Sensor Telemetry (32-bit floats + 32-bit timestamps)
    telemetry = bytearray()
    for i in range(600):
        ts = 1700000000 + i * 2
        val1 = math.sin(i * 0.08) * 45.0 + 100.0
        val2 = math.cos(i * 0.08) * 12.0
        telemetry.extend(struct.pack("<Iff", ts, val1, val2))
    datasets["4. Scientific Telemetry (Floats)"] = bytes(telemetry)

    # 5. Binary Bytecode / Assembly Pattern
    # Repeated instruction idioms: [MOV EAX, imm32; PUSH EAX; CALL rel32; ADD ESP, 4; RET]
    bytecode = bytearray()
    for i in range(150):
        bytecode.extend(b"\xB8\x00\x10\x00\x00\x50\xE8\x20\x04\x00\x00\x83\xC4\x04\xC3")
        bytecode.extend(b"\x90\x90\x90\x90") # NOP padding
    datasets["5. Binary Bytecode"] = bytes(bytecode)

    # 6. Scale-Free Recursive Grammar (Thue-Morse & Fibonacci pattern)
    # Beyond LZ sliding window: hierarchical token doubling
    fib_a = "alpha_beta_gamma_"
    fib_b = "delta_epsilon_zeta_"
    s0, s1 = fib_a, fib_b
    for _ in range(7):
        s0, s1 = s1, s0 + s1
    datasets["6. Scale-Free Grammar Pattern"] = s1.encode("utf-8")

    # 7. High-Entropy Random Payload (Simulates encrypted packet or compressed container)
    import os
    datasets["7. High-Entropy Noise"] = os.urandom(2048)

    return datasets


def benchmark_engine(name, compress_fn, decompress_fn, raw_data):
    orig_len = len(raw_data)
    orig_hash = hashlib.sha256(raw_data).hexdigest()

    # Measure compression
    t0 = time.perf_counter()
    compressed = compress_fn(raw_data)
    t_comp = (time.perf_counter() - t0) * 1000.0 # ms

    comp_len = len(compressed)
    ratio = orig_len / comp_len if comp_len > 0 else 0.0
    space_savings = ((orig_len - comp_len) / orig_len) * 100.0

    # Measure decompression
    t1 = time.perf_counter()
    decompressed = decompress_fn(compressed)
    t_decomp = (time.perf_counter() - t1) * 1000.0 # ms

    dec_hash = hashlib.sha256(decompressed).hexdigest()
    verified = (orig_hash == dec_hash)

    return {
        "engine": name,
        "orig_len": orig_len,
        "comp_len": comp_len,
        "ratio": ratio,
        "space_savings": space_savings,
        "t_comp_ms": t_comp,
        "t_decomp_ms": t_decomp,
        "verified": verified
    }


def run_full_benchmark():
    datasets = generate_datasets()

    engines = [
        ("Zenith HyperCompress (Novel)", ZenithCompressor.compress, ZenithCompressor.decompress),
        ("zlib (Deflate L9)", lambda d: zlib.compress(d, 9), zlib.decompress),
        ("bz2 (BZip2 L9)", lambda d: bz2.compress(d, 9), bz2.decompress),
        ("lzma (XZ / LZMA2 L9)", lambda d: lzma.compress(d, preset=9), lzma.decompress),
        ("brotli (Brotli Q11)", lambda d: brotli.compress(d, quality=11), brotli.decompress),
        ("zopfli (Ultra Deflate)", lambda d: zopfli.zlib.compress(d), zlib.decompress),
    ]

    all_results = {}

    print("=" * 105)
    print("ZENITH HYPERCOMPRESS vs INDUSTRY STANDARDS: EMPIRICAL STRESS TEST")
    print("=" * 105)

    for ds_name, data in datasets.items():
        print(f"\n>>> DATASET: {ds_name} (Original Size: {len(data):,} bytes)")
        print("-" * 105)
        print(f"{'Engine':<32} | {'Size (B)':<10} | {'Ratio':<8} | {'Savings %':<10} | {'Comp (ms)':<10} | {'Decomp (ms)':<11} | {'Verified'}")
        print("-" * 105)

        ds_results = []
        for eng_name, comp_fn, decomp_fn in engines:
            try:
                res = benchmark_engine(eng_name, comp_fn, decomp_fn, data)
                ds_results.append(res)
                v_str = "OK (Bit-Exact)" if res["verified"] else "FAIL"
                print(f"{eng_name:<32} | {res['comp_len']:<10} | {res['ratio']:<8.2f}x | {res['space_savings']:<9.1f}% | {res['t_comp_ms']:<10.2f} | {res['t_decomp_ms']:<11.2f} | {v_str}")
            except Exception as e:
                print(f"{eng_name:<32} | ERROR: {str(e)[:40]}")

        all_results[ds_name] = ds_results

    # Summary analysis
    print("\n" + "=" * 105)
    print("SUMMARY COMPARISON & AVERAGE METRICS")
    print("=" * 105)

    with open("e:/compress/benchmark_results.json", "w") as f:
        json.dump(all_results, f, indent=2)

    return all_results

if __name__ == "__main__":
    run_full_benchmark()
