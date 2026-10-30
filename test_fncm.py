import hashlib
from fncm_engine import FncEngine

def test_fncm():
    print("Testing Vectorized Fast Nibble Context Mixing (FNCM) Engine...")
    
    test_cases = [
        ("Short Repetitive", b"compresscompresscompresscompress"),
        ("Natural English", b"Lossless data compression algorithms reduce data volume without losing any information. This is achieved by exploiting statistical redundancy."),
        ("Source Code", b"def calculate_entropy(probabilities):\n    return -sum(p * math.log2(p) for p in probabilities if p > 0)\n" * 5),
        ("Mixed JSON", b'{"status": "ok", "timestamp": 1700000000, "metrics": [1.0, 2.5, 3.8, 4.2]} \n' * 8)
    ]

    for name, raw in test_cases:
        orig_hash = hashlib.sha256(raw).hexdigest()
        compressed = FncEngine.compress_block(raw)
        decompressed = FncEngine.decompress_block(compressed)
        dec_hash = hashlib.sha256(decompressed).hexdigest()

        assert orig_hash == dec_hash, f"Hash mismatch in {name}!"
        ratio = len(raw) / len(compressed) if len(compressed) > 0 else 0
        print(f"[{name}] Raw: {len(raw)}B -> Compressed: {len(compressed)}B (Ratio: {ratio:.2f}x) [SHA-256 MATCH]")

    print("\nALL FNCM ENGINE TESTS PASSED LOSSLESSLY!")

if __name__ == "__main__":
    test_fncm()
