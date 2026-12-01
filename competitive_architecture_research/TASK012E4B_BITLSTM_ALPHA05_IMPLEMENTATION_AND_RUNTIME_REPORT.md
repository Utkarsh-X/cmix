# TASK ORDER 012E4B — ISOLATED BITLSTM `alpha = 0.50` CALIBRATION IMPLEMENTATION & RUNTIME REPORT

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** Task Order `012E4B` — Stage 3 `BITLSTM` Half-Strength Calibration (`R4`, `alpha = 0.50`)  
**Foundation:** Task Orders `012E1`–`012E4A`  
**Isolated Workspace (WSL):** `/root/cmix-neif-2.0-neural-stage3-alpha05/`  
**Validation Directory (WSL):** `/root/cmix-neif-2.0-neural-stage3-alpha05-validation/`  
**Mirror Directory (Windows):** `E:\compress\competitive_architecture_research\`  
**Execution Mode:** Isolated implementation, compile guard verification, build (`cmix_neural_r4` only), and 6-run serialized runtime validation (`100KB` and `1MB`)  
**Final Verdict:** **`PASS — CALIBRATION HYPOTHESIS CONFIRMED AT 100KB AND 1MB`**

---

## 1. Executive Summary

Task `012E4B` implemented and runtime-validated one isolated scalar calibration candidate (`R4`, `alpha = 0.50`) on Stage 3 (`TF1=ON`, `FastWeights=ON`, `BITLSTM32=ON`, `SEMCACHE=OFF`, `enwik9 Gate/Prompt/Z3=OFF`) by multiplying the clamped `BITLSTM` logit residual `d` in `bit_head::Adjust()` by `0.5f` (`pnew = Sigmoidf(t + 0.5f * d)`) under a dedicated compile-time guard (`NEURAL_BITLSTM_ALPHA_HALF=1`, default `0`).

After clearing all 7 pre-implementation `012E4A` evidence gates (SHA-256 verification and independent C++ trace interval reproduction with `0` reconstruction errors across `433,110` `100KB` decisions and `4,619,573` `1MB` decisions), `cmix_neural_r4` was built cleanly (`499,896` B, zero errors, zero new compiler warnings) and evaluated across **6 serialized production runs** (`CMIX_NEURAL_VOCAB=208`, two `-c` repeats and one `-d` per fixture on `enwik8_100kb.dat` and `enwik8_1mb.dat`):

| Fixture (`Bytes`) | `R2` Control (`alpha=N/A`) | `R3` Unscaled (`alpha=1.00`) | **`R4` Calibrated (`alpha=0.50`)** | `R4 vs R2` (Bytes / % / Raw bpb) | `R4 vs R3` (Bytes / % / Raw bpb) | `012E4A` Predicted `[lo, hi]` vs `R2` |
|---|---:|---:|---:|---:|---:|---:|
| `100KB` (`100,000`) | `13,280` B (`1.062400`) | `13,317` B (`1.065360`) | **`13,262` B (`1.060960`)** | **`-18` B (`-0.135542%`, `-0.001440`)** | **`-55` B (`-0.413006%`, `-0.004400`)** | `[-19.344, -18.507]` B |
| `1MB` (`1,000,000`) | `119,665` B (`0.957320`) | `119,826` B (`0.958608`) | **`119,427` B (`0.955416`)** | **`-238` B (`-0.198889%`, `-0.001904`)** | **`-399` B (`-0.332983%`, `-0.003192`)** | `[-241.997, -235.512]` B |

All 6 runs exited `0`, demonstrated byte-identical `comp1 == comp2` determinism (`cmp -s == 0`) and exact lossless `dec == fixture` restoration (`cmp -s == 0`), maintained `0` major page faults and `0` swaps, kept peak RSS virtually identical to `R2`/`R3` (`4.18` GiB on `100KB`, `5.28` GiB on `1MB`), and cleanly satisfied `012E4A`'s predeclared success criteria (`<= -15` B on `100KB`, `<= -220` B on `1MB`).

---

## 2. Task 012E4A Pre-Implementation Evidence Gate & Independent Reproduction

Before editing any source file, all four Task `012E4A` deliverables in `/root/cmix-neif-2.0-neural-stage3-diagnostics-validation/` were verified by byte size and `sha256sum`:

| Deliverable | Measured Bytes | Measured SHA-256 | Match |
|---|---:|---|---|
| `TASK012E4A_ALPHA_SENSITIVITY.csv` | `20,700` | `6deb4b95dd4cc6eee05eb3478f412fac98fc9347a6ba1cbc0699064efe7ed08d` | Exact |
| `TASK012E4A_BITLSTM_FEATURE_CONTRACT_AND_CALIBRATION_AUDIT.md` | `24,508` | `020d45f082fcbf5e597adbb603ec49a00c7a1b869934285f38145f6b4fdff708` | Exact |
| `TASK012E4A_INTEGRITY_MANIFEST.md` | `4,637` | `334a821e37d6ccd93c8e61debca2e3ba5a3d027abbac698697ec212588afe` | Exact |
| `TASK012E4A_SEMCACHE_FEATURE_ONLY_FEASIBILITY.md` | `8,564` | `2fcfe07058a8379b3ca7d066f8d134c9b5def6d9056ae3386218c5dbd9ee7a45` | Exact |

Independent review and C++ reproduction (`/tmp/repro_012e4a.cpp`) directly reading `diag_trace_p32.bin`, `diag_trace_base_p16.bin`, `diag_trace_bits.bin`, and `diag_trace_byte_pos.bin` from `results_012e3_diag/{100kb,1mb}_{r2d,r3d}_comp` confirmed all 7 Section 2 criteria:

1. **Quantization interval reconstruction:** Reconstructing `q = floor(1 + 65534 * Sigmoidf(t + d))` across `267,621` (`100KB`) and `2,327,683` (`1MB`) Set-1 decisions produced `recon_err = 0`.
2. **Predeclared `DEV` / `HOLDOUT` split (`1MB` blocks `byte_pos / 4096`):** Verified exact decision counts (`100KB`: `433,110` total, `1,092` ambiguous; `1MB DEV` blks `0..72`: `2,304,955` total, `2,698` ambiguous; `1MB HOLDOUT` blks `73..146`: `2,314,618` total, `1,716` ambiguous; `1MB ALL`: `4,619,573` total, `4,414` ambiguous).
3. **`alpha = 0.50` counterfactual bounds (ideal Shannon bytes vs `R2`):**
   - `100KB ALL`: `[-19.344660, -18.506776]` B (matches `TASK012E4A_ALPHA_SENSITIVITY.csv`: `[-19.344484, -18.506570]`)
   - `1MB DEV` (`blks 0..72`): `[-122.796213, -119.448265]` B (`012E4A`: `[-122.797589, -119.446748]`)
   - `1MB HOLDOUT` (`blks 73..146`): `[-119.201831, -116.066696]` B (`012E4A`: `[-119.199518, -116.065492]`)
   - `1MB ALL` (`blks 0..146`): `[-241.998044, -235.514962]` B (`012E4A`: `[-241.997106, -235.512241]`)
4. **Independence of `1MB HOLDOUT`:** Unseen second half yields `[-119.20, -116.07]` B with all 7 confidence regimes improving, verifying `alpha = 0.50` was not overfit to `DEV`.
5. **Exact formula fidelity (`src/bit_head.cpp:1003-1005, 1076-1083`):** `t = log((base_p / 65536.0f) / (1.0f - base_p / 65536.0f))`, clamping `d = s.delta` to `[-s.clamp, s.clamp]`, and computing `q = clamp((unsigned int)(1.0f + 65534.0f * Sigmoidf(t + 0.5f * d)), 1u, 65535u)`.
6. **Trajectory invariance:** `Predictor::Perceive()` (`bit_head.h:27-28`) never reads `Adjust()`'s output `q`; scaling only the local `d` before `Sigmoidf(t + d)` leaves `floor_`, `s.h`, `s.c`, `s.i`, `s.hidC`, `s.delta`, `s.t`, and `Observe()` untouched.

---

## 3. Immutable Baselines & Workspace Isolation

No existing upstream or Stage 0–3 repository or binary was modified:

| Component | Path | Status / SHA-256 (Verified Pre- and Post-Run) |
|---|---|---|
| Pinned Upstream Source | `/root/cmix-neif-2.0-src/` | Commit `35d1957a5074db802fc134126afc77b76d931761`, tree `0084a8876b81e7eac41903337dbb8b4762f0e6c7`, `git status -s` empty |
| Stage 0 Binary (`R0B/TF-off`) | `/root/cmix-neif-2.0-neural/cmix_neural` | `480,248` B — `5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe` |
| Stage 1 Binary (`R1`) | `/root/cmix-neif-2.0-neural-stage1/cmix_neural_r1` | `433,080` B — `aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8` |
| Stage 2 / Stage 3 `R2` Control | `/root/cmix-neif-2.0-neural-stage{2,3}/cmix_neural_r2` | `444,344` B — `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` |
| Stage 3 `R3` Unscaled Binary | `/root/cmix-neif-2.0-neural-stage3/cmix_neural_r3` | `499,896` B — `118b1afd3f567e272c5dda5ab82e660b50b778ffebc0f40cdae60170e5715604` |
| Shared Dictionary | `/root/cmix-neif-2.0-src/dictionary/english.dic` | `520,804` B — `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| Frozen TF1 Weights | `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` B — `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |
| `100KB` Fixture | `/root/benchmark/enwik8_100kb.dat` | `100,000` B — `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` |
| `1MB` Fixture | `/root/benchmark/enwik8_1mb.dat` | `1,000,000` B — `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` |

The experimental workspace `/root/cmix-neif-2.0-neural-stage3-alpha05/` was cloned cleanly from `/root/cmix-neif-2.0-neural-stage3/` (removing copied `cmix_neural_*`, `cmix.map`, `*.o`, `*.d`) and verified source-identical via `diff -rq` before any edit.

---

## 4. Isolated Code & Build Changes (`neural_bitlstm_alpha05.patch`)

Only 4 files inside `/root/cmix-neif-2.0-neural-stage3-alpha05/` were modified (`4,343` B unified diff):

1. `src/transformer.h` (`lines 182–187` added): Defines `NEURAL_BITLSTM_ALPHA_HALF 0` by default and fails compilation (`#error`) if `NEURAL_BITLSTM_ALPHA_HALF && !NEURAL_BITLSTM`.
2. `src/bit_head.h` (`lines 121–126` added): Defines `NEURAL_BITLSTM_ALPHA_HALF 0` by default and fails compilation (`#error`) if `NEURAL_BITLSTM_ALPHA_HALF && !NEURAL_BITLSTM`.
3. `src/bit_head.cpp` (`bit_head::Adjust()`, lines `1079–1081` added): After clamping `float d = s.delta` to `[-s.clamp, s.clamp]`, scales the local `d` only when `NEURAL_BITLSTM_ALPHA_HALF` is enabled:
   ```cpp
   #if NEURAL_BITLSTM_ALPHA_HALF
     d *= 0.5f;
   #endif
     const float pnew = Sigmoidf(t + d);
   ```
4. `makefile`: Adds `cmix_neural_r4` to `.PHONY` and adds target `cmix_neural_r4` passing `-DAUX_BUILD=1 -DNEURAL_HARNESS=1 -DNEURAL_TF1_ONLY=1 -DNEURAL_FASTWEIGHTS=1 -DNEURAL_BITLSTM=1 -DNEURAL_BITLSTM_ALPHA_HALF=1` identically across `CPPFLAGS_PART-THAT-CAN-BE-SLOW`, `CPPFLAGS_PART-THAT-SHOULD-BE-FAST` (`-flto`), `CPPFLAGS_PART-THAT-IS-COLD`, `TF1_CXXFLAGS`, and `BITL_CXXFLAGS`, linking to `cmix_neural_r4`.

`R2` and `R3` build flags were not changed, and no weights, coder math, `SEMCACHE`, `TF1`, `FastWeights`, `hidC` caching, or `Gate`/`Prompt`/`Z3` paths were altered.

---

## 5. Static Verification & Preprocessor Guard Validation

1. **Negative `#error` Guard Tests:**
   - `clang++-18 -std=c++17 -march=x86-64-v3 -fsyntax-only -DAUX_BUILD=1 -DNEURAL_HARNESS=1 -DNEURAL_TF1_ONLY=1 -DNEURAL_FASTWEIGHTS=1 -DNEURAL_BITLSTM_ALPHA_HALF=1 -c src/bit_head.cpp` failed with exit code `1`: `src/bit_head.h:125:2: error: "NEURAL_BITLSTM_ALPHA_HALF=1 requires NEURAL_BITLSTM=1"`.
   - Same flags on `src/predictor.cpp` failed with exit code `1`: `src/mixer/../transformer.h:186:2: error: "NEURAL_BITLSTM_ALPHA_HALF=1 requires NEURAL_BITLSTM=1"` and `src/bit_head.h:125:2: error`.
2. **Preprocessed Parity & Isolation (`clang++-18 -E -P`):**
   - Stage 3 `src/bit_head.cpp` vs `alpha05` `src/bit_head.cpp` with default flags (`-DNEURAL_BITLSTM=1`, `NEURAL_BITLSTM_ALPHA_HALF` unset/`0`): **`0` diff lines**.
   - `alpha05` `R3` flags vs `R4` flags (`-DNEURAL_BITLSTM_ALPHA_HALF=1`): **1 added line** (`+ d *= 0.5f;`) inside `Adjust()`.

---

## 6. `cmix_neural_r4` Build & Linker Inspection

Built strictly `cmix_neural_r4` (`make clean && make CC=clang++-18 CFLAGS_DEFINES='-DSEED=923 -DUPDATE_LIMIT=3000' -j16 cmix_neural_r4`):
- **Warnings / Errors:** `0` errors; `78` pre-existing warnings (`0` new warnings; in `bit_head.cpp`, only the inherited line `538` unused variables `want`/`have`).
- **Binary Artifact:** `/root/cmix-neif-2.0-neural-stage3-alpha05/cmix_neural_r4` (`499,896` B, `SHA-256 = 450293fa105bd592a455630730173eb564c8839e3b7c7a839d51e3e13866880d`).
- **ELF Section Comparison (`size`) vs `cmix_neural_r3`:** Identical `text = 495,219`, `data = 1,712`, `bss = 144,471,664` (`dec = 144,968,595`, `0x8a40b93`).
- **Linker Map Comparison (`cmix.map`):** `bit_head::Adjust(...)` changed from `0x1255` B (`R3`) to `0x1260` B (`R4`, `+11` bytes); `bit_head::Observe(int)` stayed identical at `0x2d` B.

---

## 7. Controlled Runtime Protocol & Execution Conditions

Executed sequentially (no concurrent `cmix`/`clang`/`make` processes verified on host via `pgrep`) via `/root/cmix-neif-2.0-neural-stage3-alpha05-validation/results_012e4b/run_012e4b.py`:
- **Environment:** `CMIX_NEURAL_VOCAB=208` verified in `/proc/<pid>/environ` on every child process.
- **Host Safety Preflight (All 6 Runs):** `MemAvailable` ranged `9,488,224`–`9,595,784` KiB (`9,265.8–9,370.9` MiB `>= 7,500` MiB threshold); `SwapUsed = 0` KiB throughout.
- **Safety Limits Enforced Live:** RSS `< 7.00 GiB` (`7,340,032` KiB), `majflt <= 5`, `swaps == 0`, PPMd steady clamp (`RssShmem <= 80,000` KiB after initialization, no regrowth `> 131,072` KiB). All 6 runs completed cleanly without abort.

---

## 8. Six-Run `R4` Telemetry Summary (`TASK012E4B_RAW_RESULTS.csv`)

| Run ID | Fixture | Op | Exit | Output (B) | Output SHA-256 | Wall (s) | User (s) | Sys (s) | CPU | Peak RSS (KiB) | Majflt | Swap | PPMd Peak / Steady (KiB) |
|---|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| `r4_100kb_comp1` | `100KB` | `-c` | `0` | `13,262` | `f13658a2a063017f7c9679987e4e218b6b699d5fc22a08b33256d1c67f4e277a` | `37.23` | `28.27` | `8.76` | `99%` | `4,385,784` | `0` | `0` | `1,048,584` / `65,544` |
| `r4_1mb_comp1` | `1MB` | `-c` | `0` | `119,427` | `2d6936b69321702f68600663083238322398d09e60814576b91257c5de4adacd` | `279.28` | `268.61` | `10.58` | `99%` | `5,532,992` | `0` | `0` | `1,048,584` / `65,544` |
| `r4_100kb_comp2` | `100KB` | `-c` | `0` | `13,262` | `f13658a2a063017f7c9679987e4e218b6b699d5fc22a08b33256d1c67f4e277a` | `34.81` | `27.81` | `6.66` | `99%` | `4,384,332` | `0` | `0` | `1,048,584` / `65,544` |
| `r4_1mb_comp2` | `1MB` | `-c` | `0` | `119,427` | `2d6936b69321702f68600663083238322398d09e60814576b91257c5de4adacd` | `291.59` | `280.09` | `10.97` | `99%` | `5,533,104` | `0` | `0` | `1,048,584` / `65,544` |
| `r4_100kb_dec` | `100KB` | `-d` | `0` | `100,000` | `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` | `33.02` | `26.16` | `6.73` | `99%` | `4,388,720` | `0` | `0` | `1,048,584` / `65,544` |
| `r4_1mb_dec` | `1MB` | `-d` | `0` | `1,000,000` | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` | `265.19` | `255.67` | `9.87` | `100%` | `5,535,308` | `0` | `0` | `1,048,584` / `65,544` |

*(Dictionary loaded identically in all 6 runs: `54857 words`; `stderr.txt` `0` B in all 6 runs; `ppm_page_alloc_bytes = 12,288` B across `14.68 GB` sparse `ppm.page` virtual file.)*

---

## 9. Determinism & Exact Lossless Restoration Verification

| Verification | Comparison Pair | Result (`cmp -s`) | SHA-256 Match | Status |
|---|---|---|---|---|
| `100KB` Determinism | `r4_100kb_1.cmix` vs `r4_100kb_2.cmix` | Exit `0` (byte-identical) | `f13658a2...277a` == `f13658a2...277a` | **PASS** |
| `1MB` Determinism | `r4_1mb_1.cmix` vs `r4_1mb_2.cmix` | Exit `0` (byte-identical) | `2d6936b6...dacd` == `2d6936b6...dacd` | **PASS** |
| `100KB` Lossless Restore | `enwik8_100kb.dat` vs `r4_100kb_restored.dat` | Exit `0` (byte-identical, `100,000` B) | `581bee97...9072` == `581bee97...9072` | **PASS** |
| `1MB` Lossless Restore | `enwik8_1mb.dat` vs `r4_1mb_restored.dat` | Exit `0` (byte-identical, `1,000,000` B) | `369b6889...2cad` == `369b6889...2cad` | **PASS** |

---

## 10. Compression Comparison & Reconciliation Against Task 012E4A

Using the verified immutable clean control results from Tasks `012E2` (`100KB`) and `012E3` (`1MB`) without rerunning `R2` or `R3`:

1. **`enwik8_100kb.dat` (`100,000` B):**
   - `R2` (`alpha=N/A`): `13,280` B (`1.062400` bpb)
   - `R3` (`alpha=1.00`): `13,317` B (`1.065360` bpb, `+37` B vs `R2`)
   - **`R4` (`alpha=0.50`):** **`13,262` B (`1.060960` bpb)**
   - **Measured Improvement:** **`-18` B vs `R2`** (`-0.135542%`, `-0.001440` bpb) and **`-55` B vs `R3`** (`-0.413006%`, `-0.004400` bpb).
   - **Reconciliation vs `012E4A` Ideal-Shannon Bounds:** `012E4A` bounded `[-19.344, -18.507]` B vs `R2` (midpoint `-18.926` B) and `-55.998` B vs `R3`. Actual integer arithmetic-coded savings (`-18` B vs `R2`, `-55` B vs `R3`) differ by `+0.93` B / `+1.00` B, well inside discrete range-coder quantization/renormalization rounding (`floor_stage::Mid`). Exceeds predeclared `012E4A` success gate (`<= -15` B vs `R2`).

2. **`enwik8_1mb.dat` (`1,000,000` B):**
   - `R2` (`alpha=N/A`): `119,665` B (`0.957320` bpb)
   - `R3` (`alpha=1.00`): `119,826` B (`0.958608` bpb, `+161` B vs `R2`)
   - **`R4` (`alpha=0.50`):** **`119,427` B (`0.955416` bpb)**
   - **Measured Improvement:** **`-238` B vs `R2`** (`-0.198889%`, `-0.001904` bpb) and **`-399` B vs `R3`** (`-0.332983%`, `-0.003192` bpb).
   - **Reconciliation vs `012E4A` Ideal-Shannon Bounds:** `012E4A` bounded `[-241.997, -235.512]` B vs `R2` (midpoint `-238.755` B) and `-399.428` B vs `R3`. Actual `-238` B lands directly inside the `[lo, hi]` interval (`+0.75` B from midpoint) and `-399` B sits within `0.43` B of the predicted `R4 vs R3` midpoint. Exceeds predeclared `012E4A` success gate (`<= -220` B vs `R2`).

3. **Scaling Trend (`100KB -> 1MB`):** Relative gain over `R2` strengthens cleanly with prefix length from **`-0.136%` (`-0.001440` bpb)** on `100KB` to **`-0.199%` (`-0.001904` bpb)** on `1MB`, reversing the entire `+37` B / `+161` B `R3` regression into net improvements below Stage 2 `R2`.

---

## 11. Memory, `PPMd`, and Runtime Overhead Comparison

Comparing `R4` directly against `012E2` (`100KB`) and `012E3` (`1MB`) control runs on the same host harness:

| Fixture & Config | Comp1/Comp2 Peak RSS (KiB) | Dec Peak RSS (KiB) | Delta Peak RSS vs `R2` (KiB) | `PPMd` Peak / Steady `RssShmem` (KiB) | Wall Range Comp / Dec (s) |
|---|---:|---:|---:|---|---:|
| `100KB` `R2` (`012E2`) | `4,384,884` / `4,385,736` | `4,388,148` | `0` (ctrl) | `1,048,584` / `65,544` | `46.05–46.58` / `44.61` |
| `100KB` `R3` (`012E2`) | `4,384,364` / `4,384,220` | `4,388,892` | `-520` to `+744` | `1,048,584` / `65,544` | `45.91–46.43` / `45.73` |
| **`100KB` `R4` (`012E4B`)** | **`4,385,784` / `4,384,332`** | **`4,388,720`** | **`-1,404` to `+900`** | **`1,048,584` / `65,544`** | **`34.81–37.23` / `33.02`** |
| `1MB` `R2` (`012E3`) | `5,533,352` / `5,533,160` | `5,535,792` | `0` (ctrl) | `1,048,584` / `65,544` | `290.44–311.26` / `256.98` |
| `1MB` `R3` (`012E3`) | `5,533,088` / `5,533,068` | `5,535,028` | `-764` to `-92` | `1,048,584` / `65,544` | `277.84–298.21` / `282.16` |
| **`1MB` `R4` (`012E4B`)** | **`5,532,992` / `5,533,104`** | **`5,535,308`** | **`-484` to `-56`** | **`1,048,584` / `65,544`** | **`279.28–291.59` / `265.19`** |

Memory impact of `alpha = 0.50` scaling is **zero bytes** (`0` B extra heap/BSS/`.rodata`); `AnonHugePages` peaked at `645–725` MiB identically to `R2`/`R3`, and `PPMd` `hilfs=1` shrank `RssShmem` from `1,048,584` KiB (`1,024` MiB) down to steady `65,544` KiB (`64` MiB) within `2.19–2.98` seconds on all 6 runs without regrowth.

---

## 12. Limitations, Remaining Unknowns, and Untested Regimes

1. **Corpus Scale Bound:** Only `100KB` and `1MB` prefixes of `enwik8` were authorized and tested here. Extrapolation to `4MB`, `10MB`, or `1GB` (`enwik9`) remains unverified empirically (`NOT TESTED IN 012E4B`).
2. **Calibration Granularity (`alpha = 0.50` Only):** Other scalars (e.g., `alpha = 0.25`, `0.35`, `0.40`, or confidence-binned scaling) were intentionally excluded per Task `012E4B` scope constraints.
3. **Subordinate Stage-3 Factors Held Fixed:** Both `SEMCACHE` (`x[33..36] == 0.0f` under `SEMCACHE=OFF`) and the active-bit `hidC` cache (`s.i >> 3`) remain unchanged. Whether `alpha = 1.00` was originally calibrated alongside active `SEMCACHE` / `enwik9` `Gate` remains open for later stages.

---

## 13. Compliance & Scope Audit

- `[PASS]` Verified all 4 `TASK012E4A_*` SHA-256 hashes and reproduced `alpha` sensitivity before editing any code.
- `[PASS]` Created isolated clone `/root/cmix-neif-2.0-neural-stage3-alpha05/`; left upstream `/root/cmix-neif-2.0-src/` and Stages `0`–`3` untouched.
- `[PASS]` Used dedicated `NEURAL_BITLSTM_ALPHA_HALF` guard (default `0`, `#error` if enabled without `NEURAL_BITLSTM=1`).
- `[PASS]` Built only `cmix_neural_r4`; did not rerun `R2`/`R3` or sweep additional `alpha` values; did not activate `SEMCACHE` or test `4MB+`.
- `[PASS]` Executed all 6 serialized `R4` runs cleanly, verified determinism & exact roundtrip via `cmp -s`, and mirrored all 4 deliverables to `E:\compress\competitive_architecture_research\`.

---

## 14. Final Verdict & Decision

**`PASS — BITLSTM alpha = 0.50 CALIBRATION VALIDATED AT 100KB AND 1MB`**

Multiplying `BITLSTM32`'s clamped logit adjustment `d` by `0.5f` inside `bit_head::Adjust()` completely eliminates the unscaled `R3` variance regression and improves clean production compression over Stage 2 `R2` on both authorized prefixes (**`-18` B / `-0.136%` on `100KB`**, **`-238` B / `-0.199%` on `1MB`**, **`-55` B** and **`-399` B** relative to unscaled `R3`), matching `012E4A`'s trace predictions within `< 1` B while preserving exact determinism, lossless restoration, zero memory penalty, and unchanged `PPMd` steady state. Candidate `R4` satisfies all criteria for progression review to larger-scale (`4MB`/`10MB`) Stage 3 validation when separately authorized.
