# TASK015C — Brainfreeze v1.0 Build and Provenance

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK015C` — Brainfreeze v1.0 Reproduction and Controlled Head-to-Head Screen  
**Status:** `BUILD VERIFIED` (with isolated diagnostic screen hook `bf_screen_hook.patch`, `BF_SCREEN_DIAG=1`)  
**Repository:** `https://github.com/Utkarsh-X/cmix` (`exp/task015c-brainfreeze-screen` at `1c2470773fc5779bfc3d70db03a6909cdd5f493d`)

---

## 1. Upstream Competitor Source & Release Assets

| Asset | Value |
|---|---|
| Upstream repository | `https://github.com/RileyLeff/cmix-neif-brainfreeze` |
| Pinned tag | `v1.0` |
| Pinned commit SHA | `d4a1b800d38d66d0ed4509bd6e55ef8bd1553345` |
| Model weights asset | `bf_weights.bin` (`3,223,848` bytes) |
| Model weights SHA-256 | `06e64067bbbf113f0c4b547074ed54b9373f228bb62f6a73b603cbeac83a5508` |
| Canonical `enwik9` SHA-256 | `159b85351e5f76e60cbe32e04c677847a9ecba3adc79addab6f4c6c7aa3744bc` |

Brainfreeze v1.0 source is cloned read-only at pinned commit `d4a1b800d38d66d0ed4509bd6e55ef8bd1553345` inside an isolated build workspace on the GitHub-hosted `ubuntu-24.04` runner. The original Brainfreeze algorithm, weights, and release assets are preserved unmodified.

---

## 2. Build Configuration & Diagnostic Screen Hook

- **Compiler:** `Ubuntu clang version 18.1.3 (1ubuntu1)` (`x86_64-pc-linux-gnu`)
- **Build system:** `GNU Make 4.3`
- **Target:** `comp9` (`AUX_BUILD=0` production build)
- **Diagnostic screen hook:** `competitive_architecture_research/bf_screen_hook.patch`
  - Size: `4,490` bytes (LF)
  - LF SHA-256: `de5721be04de7b12ed6ac85a7094b06b3e2f57aac95d8f919e268bd2ec64192f`
  - Purpose: Adds `CMX_STOP_AT` early-stop, `CMX_DUMP_CODER_STREAM`, and `CMX_USE_CODER_STREAM` diagnostic/stream-reuse hooks to `src/runner.cpp` (defaulting `#define BF_SCREEN_DIAG 1` in `src/runner.cpp` because Brainfreeze's `makefile` ignores `$(CFLAGS_DEFINES)` in `CPPFLAGS_PART-THAT-IS-COLD` / `CPPFLAGS_PART-THAT-CAN-BE-SLOW`).
  - **Algorithmic neutrality:** Does not alter any predictor, mixer, FastWeights, SEMCACHE, BITLSTM, PPMd, or entropy-coder computation; only stops the coder loop cleanly after `CMX_STOP_AT` input bytes and reports `[CMX_STOP_AT] input_bytes_consumed=... coder_out_bytes=...`.

---

## 3. Built Binary & Runner Verification

| Metric | Value |
|---|---|
| `brainfreeze_v1` `comp9` binary SHA-256 | `f6ab2af9b38b74df5dcaf9853cc1ae95c9fba98fa680737e0ec92b754d6fda1d` |
| Frozen `prod_p2_fw12` `comp9` binary SHA-256 | `9ce34ba9a59223c9e9d2cb4e568d5193eceee35fe9eaeb25f9b39ef598d6ecb2` |
| `prod_p2_fw12` `weights_sha256` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |
| Runner OS | `Ubuntu 24.04.5 LTS` (`ubuntu-24.04`) |
| Runner vCPUs | `4` |
| Runner RAM (`MemTotal`) | `16,078,388` – `16,367,504` KiB (~15.3 – 15.6 GiB) |

---

## 4. Verdict

- **Build status:** `BUILD VERIFIED` — `brainfreeze_v1` (`d4a1b800d38d66d0ed4509bd6e55ef8bd1553345`) built cleanly with `clang++ 18.1.3` on `ubuntu-24.04` in both the preprocessing equivalence run (`49156940473`), the 10 MB pilot (`49160709435`), and both repeats of the 35 MB screen (`49165080082`), producing identical binary SHA-256 (`f6ab2af9b38b74df5dcaf9853cc1ae95c9fba98fa680737e0ec92b754d6fda1d`) across all runs.
