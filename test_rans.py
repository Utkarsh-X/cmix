import random
from rans import RansCoder

def test_rans():
    print("Testing rANS on 16-symbol alphabet (nibble scale)...")
    symbols_16 = [random.choices(range(16), weights=[50, 20, 10, 5, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])[0] for _ in range(5000)]
    counts_16 = [0] * 16
    for s in symbols_16:
        counts_16[s] += 1
    freqs_16 = RansCoder.normalize_frequencies(counts_16, 16)
    
    encoded_16 = RansCoder.encode_static(symbols_16, freqs_16, 16)
    decoded_16 = RansCoder.decode_static(encoded_16, len(symbols_16), freqs_16, 16)
    assert symbols_16 == decoded_16, "16-symbol decoding mismatch!"
    print(f"16-symbol test passed! Encoded 5000 nibbles (2500 bytes raw) -> {len(encoded_16)} bytes. Ratio: {2500 / len(encoded_16):.2f}x")

    print("\nTesting rANS on 256-symbol alphabet (byte scale)...")
    symbols_256 = [random.choices(range(256), weights=[100 if i < 30 else 1 for i in range(256)])[0] for _ in range(10000)]
    counts_256 = [0] * 256
    for s in symbols_256:
        counts_256[s] += 1
    freqs_256 = RansCoder.normalize_frequencies(counts_256, 256)
    
    encoded_256 = RansCoder.encode_static(symbols_256, freqs_256, 256)
    decoded_256 = RansCoder.decode_static(encoded_256, len(symbols_256), freqs_256, 256)
    assert symbols_256 == decoded_256, "256-symbol decoding mismatch!"
    print(f"256-symbol test passed! Encoded 10000 bytes raw -> {len(encoded_256)} bytes. Ratio: {10000 / len(encoded_256):.2f}x")
    print("\nALL rANS TESTS PASSED WITH 100% BIT-EXACT INVERTIBILITY!")

if __name__ == "__main__":
    test_rans()
