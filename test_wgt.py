import hashlib
from wgt_engine import WgtEngine

def test_wgt():
    print("Testing Online Word-Grammar Transform (WGT) Engine...")
    test_cases = [
        b"the cat sat on the mat and the cat saw another cat on the mat",
        b"function calculateSum(array) {\n  let total = 0;\n  for (let i = 0; i < array.length; i++) {\n    total += array[i];\n  }\n  return total;\n}\n" * 10,
        b'{"status": "success", "data": {"id": 101, "role": "admin", "status": "active"}}\n' * 15
    ]

    for raw in test_cases:
        orig_hash = hashlib.sha256(raw).hexdigest()
        comp = WgtEngine.compress(raw)
        decomp = WgtEngine.decompress(comp)
        dec_hash = hashlib.sha256(decomp).hexdigest()

        assert orig_hash == dec_hash, "Hash mismatch!"
        ratio = len(raw) / len(comp) if len(comp) > 0 else 0
        print(f"Raw: {len(raw)}B -> Compressed: {len(comp)}B (Ratio: {ratio:.2f}x) [BIT-EXACT]")

    print("\nALL WGT TESTS PASSED LOSSLESSLY!")

if __name__ == "__main__":
    test_wgt()
