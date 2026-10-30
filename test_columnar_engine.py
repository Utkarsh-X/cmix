import math
import struct
import hashlib
import zlib
import bz2
import lzma
import brotli
from columnar_engine import ColumnarEngine

def test_columnar_engine():
    print("=" * 85)
    print("TESTING ADAPTIVE STRIDED COLUMNAR TRANSPOSITION (ASCT-rANS)")
    print("=" * 85)

    data = bytearray()
    base_time = 1700000000
    temp = 295.15
    pressure = 101325.0

    for i in range(10000):
        t = base_time + i
        temp += math.sin(i * 0.01) * 0.02 + 0.001
        pressure += math.cos(i * 0.01) * 0.5 + 0.01
        data.extend(struct.pack("<Iff", t, temp, pressure))

    raw = bytes(data)
    orig_hash = hashlib.sha256(raw).hexdigest()

    best_stride, gain = ColumnarEngine.detect_optimal_stride(raw)
    print(f"Auto-detected optimal stride: {best_stride} bytes (Entropy reduction: {gain:.2f} bits/byte)")
    assert best_stride == 12, f"Expected 12, got {best_stride}"

    comp = ColumnarEngine.compress(raw)
    decomp = ColumnarEngine.decompress(comp)
    dec_hash = hashlib.sha256(decomp).hexdigest()

    assert orig_hash == dec_hash, "Hash mismatch!"
    print(f"\n[ASCT-rANS] Raw: {len(raw):,}B -> Compressed: {len(comp):,}B (Ratio: {len(raw)/len(comp):.2f}x) [BIT-EXACT]")

    # Compare directly with standard industry compressors on this raw payload:
    zlib_len = len(zlib.compress(raw, 9))
    bz2_len = len(bz2.compress(raw, 9))
    lzma_len = len(lzma.compress(raw, preset=9))
    brotli_len = len(brotli.compress(raw, quality=11))

    print("\n--- HEAD-TO-HEAD COMPARISON ON RAW SENSOR TELEMETRY ---")
    print(f"{'Engine':<32} | {'Compressed Size':<15} | {'Ratio':<10}")
    print("-" * 65)
    print(f"{'Zenith ASCT-rANS (Novel)':<32} | {len(comp):<15,} | {len(raw)/len(comp):<10.2f}x")
    print(f"{'zlib (Deflate L9)':<32} | {zlib_len:<15,} | {len(raw)/zlib_len:<10.2f}x")
    print(f"{'bz2 (BZip2 L9)':<32} | {bz2_len:<15,} | {len(raw)/bz2_len:<10.2f}x")
    print(f"{'lzma (XZ L9)':<32} | {lzma_len:<15,} | {len(raw)/lzma_len:<10.2f}x")
    print(f"{'brotli (Brotli Q11)':<32} | {brotli_len:<15,} | {len(raw)/brotli_len:<10.2f}x")

    ratio_improvement = ((zlib_len - len(comp)) / zlib_len) * 100.0
    print(f"\nZenith ASCT achieves {ratio_improvement:.1f}% smaller file size than standard Deflate/zlib!")

if __name__ == "__main__":
    test_columnar_engine()
