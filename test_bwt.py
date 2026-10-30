import hashlib
from bwt_engine import BwtEngine

def test_bwt():
    print("Testing BWT + MTF + rANS Engine...")
    test_cases = [
        b"banana",
        b"abracadabra",
        b"mississippi",
        b"the quick brown fox jumps over the lazy dog\n" * 10,
        b"lossless data compression standard benchmark test 2026\n" * 5
    ]

    for raw in test_cases:
        orig_hash = hashlib.sha256(raw).hexdigest()
        compressed = BwtEngine.compress(raw)
        decompressed = BwtEngine.decompress(compressed)
        dec_hash = hashlib.sha256(decompressed).hexdigest()

        assert orig_hash == dec_hash, f"Hash mismatch for {raw[:20]}...!"
        ratio = len(raw) / len(compressed) if len(compressed) > 0 else 0
        print(f"Raw {len(raw)}B -> Compressed {len(compressed)}B (Ratio: {ratio:.2f}x) [SHA-256 MATCH]")

    print("\nALL BWT ENGINE TESTS PASSED LOSSLESSLY!")

if __name__ == "__main__":
    test_bwt()
