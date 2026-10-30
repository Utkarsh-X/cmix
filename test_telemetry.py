import math
import struct
import zlib
import bz2
import lzma
import brotli
from bitplane_engine import BitPlaneEngine

def test_telemetry():
    print("=" * 90)
    print("STRESS TEST: HIGH-RESOLUTION SCIENTIFIC / SENSOR TELEMETRY")
    print("=" * 90)

    # 10,000 sensor readings: timestamp + smoothly varying temperature + pressure
    # 12 bytes per reading = 120,000 bytes total
    data = bytearray()
    base_time = 1700000000
    temp = 295.15 # Kelvin (~22 C)
    pressure = 101325.0 # Pascal

    for i in range(10000):
        t = base_time + i
        # Smooth random walk
        temp += math.sin(i * 0.01) * 0.02 + 0.001
        pressure += math.cos(i * 0.01) * 0.5 + 0.01
        data.extend(struct.pack("<Iff", t, temp, pressure))

    raw = bytes(data)
    print(f"Corpus: 10,000 sensor telemetry records ({len(raw):,} bytes).")

    engines = [
        ("Zenith BitPlane (BPT-DDT)", BitPlaneEngine.compress),
        ("zlib (Deflate L9)", lambda d: zlib.compress(d, 9)),
        ("bz2 (BZip2 L9)", lambda d: bz2.compress(d, 9)),
        ("lzma (XZ L9)", lambda d: lzma.compress(d, preset=9)),
        ("brotli (Brotli Q11)", lambda d: brotli.compress(d, quality=11)),
    ]

    print("-" * 90)
    print(f"{'Engine':<35} | {'Compressed Size':<15} | {'Ratio':<10} | {'Space Savings %'}")
    print("-" * 90)

    for name, comp_fn in engines:
        res = comp_fn(raw)
        ratio = len(raw) / len(res)
        savings = (1 - len(res) / len(raw)) * 100.0
        print(f"{name:<35} | {len(res):<15} | {ratio:<10.2f}x | {savings:<8.2f}%")

if __name__ == "__main__":
    test_telemetry()
