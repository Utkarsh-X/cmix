import math
import struct
import zlib
import bz2
import lzma
import brotli

def test_columnar():
    # 10,000 sensor records of 12 bytes each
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
    record_size = 12
    n = len(raw)
    num_records = n // record_size

    # Columnar Shuffle: group byte 0 of all records, then byte 1, etc.
    shuffled = bytearray(n)
    for col in range(record_size):
        for rec in range(num_records):
            shuffled[col * num_records + rec] = raw[rec * record_size + col]

    # Delta XOR within each column
    diff_shuffled = bytearray(n)
    for col in range(record_size):
        offset = col * num_records
        prev = 0
        for i in range(num_records):
            curr = shuffled[offset + i]
            diff_shuffled[offset + i] = curr ^ prev
            prev = curr

    print("=" * 80)
    print("EFFECT OF COLUMNAR STRIDED TRANSPOSE ON SCIENTIFIC TELEMETRY")
    print("=" * 80)
    print(f"Original Raw Size: {len(raw):,} bytes")
    
    # Compress raw vs columnar shuffled with zlib, lzma, brotli
    print("\n--- BEFORE COLUMNAR TRANSPOSE ---")
    print(f"zlib L9:   {len(zlib.compress(raw, 9)):,} bytes (Ratio: {len(raw)/len(zlib.compress(raw, 9)):.2f}x)")
    print(f"lzma L9:   {len(lzma.compress(raw, preset=9)):,} bytes (Ratio: {len(raw)/len(lzma.compress(raw, preset=9)):.2f}x)")
    print(f"brotli Q11: {len(brotli.compress(raw, quality=11)):,} bytes (Ratio: {len(raw)/len(brotli.compress(raw, quality=11)):.2f}x)")

    print("\n--- AFTER COLUMNAR TRANSPOSE + DELTA XOR ---")
    print(f"zlib L9:   {len(zlib.compress(diff_shuffled, 9)):,} bytes (Ratio: {len(raw)/len(zlib.compress(diff_shuffled, 9)):.2f}x)")
    print(f"lzma L9:   {len(lzma.compress(diff_shuffled, preset=9)):,} bytes (Ratio: {len(raw)/len(lzma.compress(diff_shuffled, preset=9)):.2f}x)")
    print(f"brotli Q11: {len(brotli.compress(diff_shuffled, quality=11)):,} bytes (Ratio: {len(raw)/len(brotli.compress(diff_shuffled, quality=11)):.2f}x)")

if __name__ == "__main__":
    test_columnar()
