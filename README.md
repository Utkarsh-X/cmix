# Zenith: High-Ratio Balanced Lossless Compression Engine

Zenith is a next-generation lossless compression architecture engineered to break beyond standard 45-year-old sliding-window LZ77 heuristics (Deflate, zstd, Brotli) and bridge the 7-order-of-magnitude chasm between ultra-fast streaming compressors and extreme-ratio slow archivers.

Zenith couples an **Adaptive Poly-Algorithmic Cascade** with **Straight-Line Program (SLP) DAG Grammar Induction**, **Autocorrelation Periodicity Detection (ACPD)**, **Orthogonal Bit-Plane Transposition**, and **32-bit Range Asymmetric Numeral Systems (rANS)**.

---

## Key Innovations

1. **Straight-Line Program (SLP) DAG Grammar Induction**:
   - Replaces recurring multi-scale phrases with virtual non-terminal tokens $(A, B)$ organized in a Directed Acyclic Graph.
   - Eliminates the $\log_2(D)$ spatial distance penalty that burdens sliding-window LZ77; identical phrases 50 MB away cost the exact same token rank as phrases 2 bytes away.
2. **Autocorrelation Periodicity Detection (ACPD) & Strided Columnar Transposition**:
   - Probes candidate strides $k \in \{2, 3, 4, 6, 8, 12, 16, 24, 32\}$ and measures differential XOR entropy.
   - Automatically decouples interleaved multi-channel data (floats, timestamps, structs) into contiguous columns, reducing entropy by up to 4+ bits/byte.
3. **Orthogonal Bit-Plane Slicing (BPT-DDT)**:
   - Slices $N$-byte blocks into 8 orthogonal 1-bit planes with differential XOR, collapsing constant sign/exponent bits into zero-runs.
4. **Range Asymmetric Numeral Systems (rANS)**:
   - Operates with power-of-two normalization ($M = 4096$) on 32-bit integer states, packing fractional bits with Shannon optimality at high streaming speeds.
5. **Zero-Expansion Guard**:
   - Real-time Shannon entropy profiling ($H_0$) bypasses compression on encrypted/random payloads to prevent file expansion.

---

## Directory Structure

```
.
├── zenith/                 # Native Rust production engine
│   ├── Cargo.toml          # Rust package manifest (opt-level = 3, lto = "thin")
│   └── src/
│       ├── main.rs         # Standalone Unix CLI (compress, decompress, inspect, benchmark)
│       ├── block.rs        # Rayon multi-threaded independent block streaming (128 KB)
│       ├── rans.rs         # 32-bit streaming Range Asymmetric Numeral Systems coder
│       ├── grammar.rs      # SLP DAG grammar induction with bit-packed delta rules
│       ├── columnar.rs     # Autocorrelation Periodicity Detector & strided transpose
│       ├── bitplane.rs     # Orthogonal 8-way bit-plane transposition engine
│       └── benchmark.rs    # Living benchmark harness against flate2 (zlib) & brotli
├── rans.py                 # Reference Python rANS entropy coder
├── grammar_engine.py       # Reference Python Re-Pair grammar induction engine
├── succinct_grammar.py     # Reference Python bit-packed Straight-Line Program engine
├── columnar_engine.py      # Reference Python strided columnar engine
├── bitplane_engine.py      # Reference Python bit-plane transposition engine
├── fncm_engine.py          # Reference Python Fast Nibble Context Mixer (FNCM)
├── wgt_engine.py           # Reference Python Online Word-Grammar Transform (WGT)
├── bwt_engine.py           # Reference Python Burrows-Wheeler Transform + MTF
├── zenith_compressor.py    # Reference Python polymorphic cascade dispatcher
├── benchmark_suite.py      # Multi-engine stress-test suite vs zlib, bz2, lzma, brotli, zopfli
└── benchmark_results.json  # Serialized empirical benchmark metrics
```

---

## Native Rust Quickstart

### Build Release Binary
```powershell
cd zenith
cargo build --release
```

### Run Living Benchmark Leaderboard
```powershell
./target/release/zenith benchmark
```

### Inspect File Invariants
```powershell
./target/release/zenith inspect <path_to_file>
```

### Compress & Decompress
```powershell
./target/release/zenith compress <input_file> -o <archive.zh>
./target/release/zenith decompress <archive.zh> -o <restored_file>
```

---

## Extreme-Ratio World-Record Engine (`research/cmix`)

For research on pure compression density targeting the Large Text Compression Benchmark (LTCB) and Hutter Prize on `enwik8` / `enwik9`:
- **Experiments Ledger**: See [`experiments/LEDGER.md`](experiments/LEDGER.md) for empirical trial records, deltas, and SHA-256 verifications.
- **Operating Protocols**: See [`PROTOCOLS.md`](PROTOCOLS.md) for the 3-Tier Gated Verification lifecycle, hardware limits, and research subagent standards.

---

## License
MIT License.
