import os, subprocess, time

ZENITH_BIN = r"zenith\target\release\zenith.exe"

# Test on 100k and 1MB slices of enwik8
with open("corpora/enwik8/enwik8", "rb") as f:
    raw_100k = f.read(100_000)
    raw_1mb = f.read(1_000_000)

# Dictionary-free reversible XML tag compaction
# Replace verbose boilerplate XML tags with compact reversible tokens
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

# Escape existing 0x1f bytes to ensure 100% invertibility
def encode_xml(data: bytes) -> bytes:
    out = bytearray()
    i = 0
    n = len(data)
    while i < n:
        if data[i] == 0x1f:
            out.extend(b'\x1f\x1f') # Escape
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

def decode_xml(data: bytes) -> bytes:
    out = bytearray()
    i = 0
    n = len(data)
    while i < n:
        if data[i] == 0x1f and i + 1 < n:
            b2 = data[i+1]
            if b2 == 0x1f:
                out.append(0x1f)
                i += 2
                continue
            matched = False
            for tag, tok in TRANSFORMS:
                if tok[1] == b2:
                    out.extend(tag)
                    i += 2
                    matched = True
                    break
            if not matched:
                out.append(data[i])
                i += 1
        else:
            out.append(data[i])
            i += 1
    return bytes(out)

# 1. Verify Invertibility
assert decode_xml(encode_xml(raw_100k)) == raw_100k, "100k preproc invertibility failed!"
assert decode_xml(encode_xml(raw_1mb)) == raw_1mb, "1MB preproc invertibility failed!"
print("PASS: Preprocessing is 100% bit-exact invertible!")

# 2. Measure raw size reduction
prep_100k = encode_xml(raw_100k)
prep_1mb = encode_xml(raw_1mb)

print(f"100 KB Raw  : {len(raw_100k)} B -> Preproc: {len(prep_100k)} B (Delta: {len(prep_100k) - len(raw_100k):>+6} B, {(len(prep_100k)/len(raw_100k)-1)*100:+.2f}%)")
print(f"1 MB   Raw  : {len(raw_1mb)} B -> Preproc: {len(prep_1mb)} B (Delta: {len(prep_1mb) - len(raw_1mb):>+6} B, {(len(prep_1mb)/len(raw_1mb)-1)*100:+.2f}%)")

# 3. Test Zenith Compression with and without Preproc
for label, raw_data, prep_data in [("100 KB", raw_100k, prep_100k), ("1 MB", raw_1mb, prep_1mb)]:
    raw_path = f"scratch/test_{label.replace(' ', '')}_raw.dat"
    prep_path = f"scratch/test_{label.replace(' ', '')}_prep.dat"
    with open(raw_path, "wb") as f: f.write(raw_data)
    with open(prep_path, "wb") as f: f.write(prep_data)
    
    # Run Zenith on raw
    res_raw = subprocess.run([ZENITH_BIN, "mix-eval", raw_path], capture_output=True, text=True)
    sz_raw = None
    for line in res_raw.stdout.splitlines():
        if "Compressed size:" in line:
            sz_raw = int(line.split(":")[1].strip().split()[0])
            
    # Run Zenith on preprocessed
    res_prep = subprocess.run([ZENITH_BIN, "mix-eval", prep_path], capture_output=True, text=True)
    sz_prep = None
    for line in res_prep.stdout.splitlines():
        if "Compressed size:" in line:
            sz_prep = int(line.split(":")[1].strip().split()[0])
            
    delta = sz_prep - sz_raw
    pct = (delta / sz_raw) * 100.0
    outcome = "NET WIN" if delta < 0 else "NET REGRESSION"
    
    print(f"--- {label} Benchmark ---")
    print(f"Zenith Raw Compressed Size : {sz_raw} bytes")
    print(f"Zenith Prep Compressed Size: {sz_prep} bytes")
    print(f"Net Delta                   : {delta:>+6} bytes ({pct:+.2f}%) -> {outcome}")
