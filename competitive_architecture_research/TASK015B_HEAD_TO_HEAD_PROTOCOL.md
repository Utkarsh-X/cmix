# TASK015B — Head-to-Head Evaluation Protocol (`P2 + FWK12` vs `Brainfreeze v1.0`)

## 1. Critical Validity Rule
Do **not** compare equal-length internal `coder_stream.bin` bytes across different compressors unless their preprocessing pipelines produce bit-identical streams. For full qualification, each compressor **independently** processes the exact same `1,000,000,000`-byte canonical `enwik9` input through its own complete official pipeline.

## 2. Experiment A — Non-Official Development Screen (`$0`, Bounded)
- **Label:** Explicitly **NON-OFFICIAL DEVELOPMENT SCREEN** (never reported as a Hutter Prize score).
- **Inputs:** Identical raw fixture (e.g., `enwik8` prefix `1 MB` or `10 MB`) OR, strictly because Brainfreeze v1.0 forks `35d1957` and uses identical preprocessing, verify first whether Brainfreeze's `coder_stream.bin` SHA-256 matches `c35d3073eeba70f22a2e08a50202b53eb95466e3e9f1f2702f6f9b3f96fd8718` before any coder-stream comparison.
- **Purpose:** Verify clean compilation, smoke-test runtime/RSS, and confirm Brainfreeze's `v1.0` build reproduces without modifying production source.

## 3. Experiment B — Full-Corpus Official Qualification (`enwik9`)
- **Input:** Canonical `enwik9` (`1,000,000,000` B, SHA-256 `159b85351e5f76e60cbe32e04c677847a9ecba3adc79addab6f4c6c7aa3744bc`).
- **Execution (each compressor in its own isolated directory on identical hardware class):**
  1. `./comp9 -e enwik9 archive9`
  2. `./archive9` (in a clean verification directory)
  3. Verify reconstructed output is `1,000,000,000` B with SHA-256 `159b85351e5f76e60cbe32e04c677847a9ecba3adc79addab6f4c6c7aa3744bc`.
- **Recorded Metrics:** `comp9` bytes + SHA-256, `archive9` bytes + SHA-256, `comp9.args` bytes, **Total `S = comp9 + archive9 + comp9.args`**, encode wall time, decode wall time, peak `VmRSS` / `VmHWM` / `VmSwap`, and peak temp disk.
- **Reference Check:** Compare our self-built `Brainfreeze v1.0` result against the published `v1.0` release score (`92,377,889` B).
