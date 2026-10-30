import hashlib
from succinct_grammar import SuccinctGrammarEngine

def test_succinct():
    test_data = (
        b"Lossless data compression algorithms exploit statistical redundancy. "
        b"Grammar induction finds smallest grammar problem approximations. "
    ) * 20

    orig_hash = hashlib.sha256(test_data).hexdigest()
    comp = SuccinctGrammarEngine.compress(test_data)
    decomp = SuccinctGrammarEngine.decompress(comp)
    dec_hash = hashlib.sha256(decomp).hexdigest()

    assert orig_hash == dec_hash, "Hash mismatch!"
    print(f"Raw: {len(test_data)}B -> Compressed: {len(comp)}B (Ratio: {len(test_data)/len(comp):.2f}x) [BIT-EXACT]")

if __name__ == "__main__":
    test_succinct()
