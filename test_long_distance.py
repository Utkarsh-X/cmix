import zlib
import bz2
import lzma
import brotli
from zenith_compressor import ZenithCompressor

def test_long_distance():
    print("=" * 90)
    print("STRESS TEST: LONG-DISTANCE REPETITION BEYOND 32KB LZ77 WINDOW")
    print("=" * 90)

    # A 4KB rich complex JSON block
    template = b'{"timestamp": 1700000000, "event_type": "KERNEL_AUDIT_LOG_ALERT", "context": {"subsystem": "security_enclave", "signature": "0xDEADBEEFCAFE", "payload": "ALERT_UNAUTHORIZED_ACCESS_ATTEMPT_DETECTED_ON_SECURE_CHANNEL"}, "status": "FAIL"}\n' * 20
    assert len(template) >= 4000
    template = template[:4000]

    # Distribute identical 4KB template separated by 45 KB of filler (total ~100 KB)
    filler_a = (b"Unique filler block alpha with varied sentences and vocabulary for padding 0123456789. " * 800)[:45000]
    filler_b = (b"Unique filler block beta with another completely different vocabulary 9876543210. " * 800)[:45000]

    # Stream: [Template] [45KB Filler A] [Template] [45KB Filler B] [Template]
    corpus = template + filler_a + template + filler_b + template
    print(f"Corpus size: {len(corpus):,} bytes. Distance between templates: 49,000 bytes (> 32KB zlib window).")

    engines = [
        ("Zenith HyperCompress (Grammar)", lambda d: ZenithCompressor.compress(d, force_mode=ZenithCompressor.MODE_SUCCINCT_GRAMMAR)),
        ("zlib (Deflate L9 - 32KB Window)", lambda d: zlib.compress(d, 9)),
        ("bz2 (BZip2 L9)", lambda d: bz2.compress(d, 9)),
        ("lzma (XZ L9)", lambda d: lzma.compress(d, preset=9)),
        ("brotli (Brotli Q11)", lambda d: brotli.compress(d, quality=11)),
    ]

    print("-" * 90)
    print(f"{'Engine':<35} | {'Compressed Size':<15} | {'Ratio':<10} | {'Space Savings %'}")
    print("-" * 90)

    for name, comp_fn in engines:
        res = comp_fn(corpus)
        ratio = len(corpus) / len(res)
        savings = (1 - len(res) / len(corpus)) * 100.0
        print(f"{name:<35} | {len(res):<15} | {ratio:<10.2f}x | {savings:<8.2f}%")

if __name__ == "__main__":
    test_long_distance()
