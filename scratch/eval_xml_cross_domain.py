import os
import glob

TRANSFORMS = [
    (b'<text xml:space="preserve">', b'\x1f\x01'),
    (b'</text>', b'\x1f\x02'),
    (b'<contributor>', b'\x1f\x03'),
    (b'</contributor>', b'\x1f\x04'),
    (b'<revision>', b'\x1f\x05'),
    (b'</revision>', b'\x1f\x06'),
    (b'<timestamp>', b'\x1f\x07'),
    (b'</timestamp>', b'\x1f\x08'),
    (b'<username>', b'\x1f\x09'),
    (b'</username>', b'\x1f\x0a'),
    (b'<minor />', b'\x1f\x0b'),
]

def encode_xml(data: bytes) -> bytes:
    out = bytearray()
    i = 0
    n = len(data)
    while i < n:
        if data[i] == 0x1f:
            out.extend(b'\x1f\x1f')
            i += 1
            continue
        matched = False
        for tag, tok in TRANSFORMS:
            if data[i:i+len(tag)] == tag:
                out.extend(tok)
                i += len(tag)
                matched = True
                break
        if not matched:
            out.append(data[i])
            i += 1
    return bytes(out)

fixtures = sorted(glob.glob('scratch/silesia_*_1mb.dat') + glob.glob('scratch/enwik8_10_11mb.dat') + glob.glob('scratch/enwik8_50_51mb.dat'))
for fpath in fixtures:
    with open(fpath, 'rb') as f:
        data = f.read()
    enc = encode_xml(data)
    delta = len(enc) - len(data)
    count_1f = data.count(b'\x1f')
    print(f"{os.path.basename(fpath):25s}: {len(data):,} -> {len(enc):,} B (Delta: {delta:>+6} B, {delta/len(data)*100:+.2f}%) [0x1f count: {count_1f}]")
