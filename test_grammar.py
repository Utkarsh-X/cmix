import hashlib
from grammar_engine import GrammarEngine

def test_grammar():
    test_cases = [
        b"abcabcabcabcabcabc",
        b"Hello world! " * 50,
        b'{"name": "Alice", "role": "admin", "permissions": ["read", "write"]} \n' * 30,
        b"ATCG" * 100 + b"GCTA" * 100,
        b"The quick brown fox jumps over the lazy dog. The quick brown fox jumps over the lazy dog."
    ]

    for idx, raw in enumerate(test_cases):
        orig_hash = hashlib.sha256(raw).hexdigest()
        compressed = GrammarEngine.compress(raw)
        decompressed = GrammarEngine.decompress(compressed)
        dec_hash = hashlib.sha256(decompressed).hexdigest()

        assert orig_hash == dec_hash, f"Mismatch in test case {idx}!"
        ratio = len(raw) / len(compressed) if len(compressed) > 0 else 0
        print(f"Test case {idx}: Raw {len(raw)}B -> Compressed {len(compressed)}B (Ratio: {ratio:.2f}x) [SHA256 MATCH]")

    print("\nALL GRAMMAR TESTS PASSED LOSSLESSLY!")

if __name__ == "__main__":
    test_grammar()
