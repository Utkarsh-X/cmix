import hashlib
import struct
import math
from bitplane_engine import BitPlaneEngine

def test_bitplane():
    print("Testing Bit-Plane Engine...")
    # Test case 1: Array of 32-bit floating point sine wave telemetry
    floats = [math.sin(i * 0.05) * 100.0 for i in range(1000)]
    float_bytes = struct.pack(f"<{len(floats)}f", *floats)

    # Test case 2: Monotonically increasing 32-bit timestamps
    timestamps = [1700000000 + i * 5 for i in range(1000)]
    ts_bytes = struct.pack(f"<{len(timestamps)}I", *timestamps)

    # Test case 3: Constant byte stream with occasional bit flips
    noisy = bytearray(b"\xAA" * 2000)
    for i in range(0, 2000, 20):
        noisy[i] = 0xAB
    noisy_bytes = bytes(noisy)

    test_cases = [
        ("Floating-Point Sine Telemetry", float_bytes),
        ("Monotonic Timestamps", ts_bytes),
        ("Bit-Skewed Noisy Pattern", noisy_bytes),
    ]

    for name, raw in test_cases:
        orig_hash = hashlib.sha256(raw).hexdigest()
        compressed = BitPlaneEngine.compress(raw)
        decompressed = BitPlaneEngine.decompress(compressed)
        dec_hash = hashlib.sha256(decompressed).hexdigest()

        assert orig_hash == dec_hash, f"Hash mismatch in {name}!"
        ratio = len(raw) / len(compressed) if len(compressed) > 0 else 0
        print(f"[{name}] Raw: {len(raw)}B -> Compressed: {len(compressed)}B (Ratio: {ratio:.2f}x) [SHA-256 MATCH]")

    print("\nALL BIT-PLANE ENGINE TESTS PASSED LOSSLESSLY!")

if __name__ == "__main__":
    test_bitplane()
