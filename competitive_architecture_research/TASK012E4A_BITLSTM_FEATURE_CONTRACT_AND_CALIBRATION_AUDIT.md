# TASK012E4A — BITLSTM FEATURE-CONTRACT AND CALIBRATION DECISION AUDIT

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `012E4A` — Stage 3 Feature Contract and Calibration Decision Audit  
**Baseline Pinned Upstream:** `/root/cmix-neif-2.0-src/` (`35d1957a5074db802fc134126afc77b76d931761`)  
**Production Reference Binaries (Unchanged):** `R2` (`3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea`), `R3` (`118b1afd3f567e272c5dda5ab82e660b50b778ffebc0f40cdae60170e5715604`)  
**Execution Mode:** Strictly read-only source inspection and offline trace analysis (no source edits, no builds, no runtime execution)

---

## 1. Executive Summary

Independent recalculation of all `433,110` (`100KB`) and `4,619,573` (`1MB`) coder decisions from the `012E3-DIAG` binary traces confirms every attribution metric: Stage 3 `R3` (`TF1 + FastWeights + BITLSTM`) produces bit-identical `base_p` values to `R2`, matches encoder/decoder probability traces with `0` mismatches, shifts `61.7905%` (`100KB`) and `50.3874%` (`1MB`) of coder decisions via `bit_head::Adjust()`, saves `-79.84` ideal Shannon bytes in extreme confidence tails (`<0.1` and `>=0.9`) on `1MB`, and loses `+240.51` B in intermediate-confidence mixer-path predictions (`[0.1, 0.9)`), yielding net ideal Shannon penalties of **`+37.072` B (`100KB`, actual `+37` B)** and **`+160.673` B (`1MB`, actual `+161` B)** broadly distributed across `105/147` (`1MB`) and `12/14` (`100KB`) `4,096`-byte blocks.

Three competing explanations and candidate interventions were evaluated:
1. **Workstream B (`hidC` Temporal Cadence — Path A):** Classified **`POTENTIAL MISMATCH — RUNTIME/TRAINING EVIDENCE REQUIRED`**. While `bit_head::Adjust()` caches `hidC` under active-bit key `(s.i >> 3)` (`33,531` recomputations across `55,608` stream bytes on `100KB`; `291,442` across `599,778` on `1MB`) and `Tf1Engine::Step()` advances `LastHidden()` once per transformed byte, `bit_head.cpp:1030-1034` explicitly documents *"recomputed once every eight bits the head sees"* and offline trace training code is absent from the repository. Altering `hidC` cadence without training-pipeline confirmation risks shifting out of distribution relative to Slot 1 weights.
2. **Workstream C (SEMCACHE Feature-Only — Path C):** Structurally feasible only with intrusive surgical decoupling (`SemSetInput`/`SemSetStage1` must also be isolated or `sem_.ux` would leak into `layers_[0]` and `layers_[1]` and corrupt the `R2` baseline), and imposes a `2,096.00 MiB` (`2.047 GiB`) `mmap` allocation (`~1.0–2.05 GiB` expected RSS growth on top of `~5.41 GiB` baseline RSS toward a `7.00 GiB` ceiling on a `9.71 GiB` host).
3. **Workstream D (Quantization-Aware Calibration Sensitivity — Path B):** Offline counterfactual analysis of `p_alpha = sigmoid(logit(p_base) + alpha * delta)` (`alpha in {0.00, 0.25, 0.50, 0.75, 1.00}`), proven trajectory-exact by `Predictor::Perceive()` isolation (`bit_head.h:27-28`) and computed with strict mathematical intervals `[d_lo, d_hi]` plus worst-case ambiguous-decision bounds, demonstrates that **`alpha = 0.50`** eliminates the overconfident variance penalty across **every confidence bin** on both `1MB DEV` (`Blocks 0..72`, `[-122.798, -119.447]` B) and unseen **`1MB HOLDOUT` (`Blocks 73..146`, `[-119.200, -116.065]` B)**, cutting `1MB` ideal code length by **`[-241.997, -235.512]` B vs `R2`** (`~-396 to -403` B vs `R3`) with worst-case quantization spread of only `6.48` B, winning in **`138/147` (`93.9%`) blocks** and across all four quartiles, and replicating cleanly on `100KB` (`[-19.344, -18.507]` B).

**Integrated Decision (Path B) & Final Verdict:** **`GO — A SINGLE CONTROLLED FOLLOW-UP EXPERIMENT IS JUSTIFIED`** — authorize a single isolated calibration experiment testing `alpha = 0.50` logit scaling on `BITLSTM32` (`d -> 0.5f * d`), holding `TF1`, `FastWeights`, `hidC` cadence, `SEMCACHE`, `Gate`, `Prompt`, `Z3`, and `vocab=208` completely fixed.

---

## 2. Evidence Integrity and Reproduction

**[SOURCE FACT]** All `012E3-DIAG` integrity claims were verified directly from `/root/cmix-neif-2.0-neural-stage3-diagnostics-validation/`:
- **Manifest Verification:** Verified **19** top-level reports/binaries/patch/CSV/asset records and **128** per-run artifacts across all 8 diagnostic run directories (`100kb_{r2d,r3d}_{comp,dec}`, `1mb_{r2d,r3d}_{comp,dec}`) against `TASK012E3_DIAG_INTEGRITY_MANIFEST.md` with **`0` size or SHA-256 mismatches**.
- **Binary & Source Baselines Verified Unchanged:**
  - `/root/cmix-neif-2.0-src/`: commit `35d1957a5074db802fc134126afc77b76d931761`, tree `0084a8876b81e7eac41903337dbb8b4762f0e6c7`, clean.
  - Production `R2`: `444,344` B, `SHA-256 = 3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea`.
  - Production `R3`: `499,896` B, `SHA-256 = 118b1afd3f567e272c5dda5ab82e660b50b778ffebc0f40cdae60170e5715604`.
  - Diagnostic `R2D`/`R3D` and patch `neural_bitlstm_diagnostics.patch` (`51,140` B, `004a8cb360f8ecadfe19b446d9cdb928dd0ba35b4658818af94b77f5c58bfbe1`) verified intact.
- **Trace Schema (`neural_bitlstm_diagnostics.patch`):** Each decision writes `p32_final` (`uint32` little-endian), `base_p` (`uint16`), `coded_bit` (`uint8`), and `cur_byte_pos` (`uint32`), giving exact decision counts (`433,110` on `100KB`, `4,619,573` on `1MB`).

---

## 3. Independent Attribution Validation

Independent recalculation directly from the raw `.bin` trace arrays reproduces `TASK012E3_DIAG` cleanly across every metric:

| Metric | `100KB` Independent Recalc | `1MB` Independent Recalc | Matches `012E3-DIAG`? |
|---|---:|---:|---|
| Total coder decisions | `433,110` | `4,619,573` | **YES** (exact) |
| Encoder == Decoder trace equality (`R2D` & `R3D`) | `True` / `True` | `True` / `True` | **YES** |
| `R2D` vs `R3D` `base_p16`, `bits`, `byte_pos` equal | `True` | `True` | **YES** |
| Decisions differing (`p32_R2 != p32_R3`) | `267,621` (`61.790538%`) | `2,327,683` (`50.387406%`) | **YES** (exact) |
| Equal decisions: `floor_` altered (`p32_R2 != base_p<<16`) | `164,397` (`adepth_skipped`) | `2,287,476` (`adepth_skipped`) | Matches `diag_summary.json` |
| Equal decisions: ambiguous (`p32_R2 == p32_R3 == base_p<<16`) | `1,092` (`465` skipped + `627` `q==base_p`) | `4,414` (`563` skipped + `3,851` `q==base_p`) | Explains `268,248 - 267,621 = 627` & `2,331,534 - 2,327,683 = 3,851` |
| Helpful decisions / bits saved (`dll < 0`) | `146,332` (`-6,210.2836` bits) | `1,076,083` (`-55,867.4691` bits) | **YES** (exact) |
| Harmful decisions / bits lost (`dll > 0`) | `121,289` (`+6,506.8600` bits) | `1,251,600` (`+57,152.8562` bits) | **YES** (exact) |
| **Total ideal Shannon log-loss delta (`R3 - R2`)** | **`+296.576419` bits (`+37.072052` B)** | **`+1,285.387103` bits (`+160.673388` B)** | **YES** (exact) |
| Sum of 4,096-byte block totals | `+296.576419` bits (`14` blks, `12` losing) | `+1,285.387103` bits (`147` blks, `105` losing) | **YES** (0 rounding drift) |
| Actual arithmetic-coded archive delta (`R3 - R2`) | `+37` B (`13,317 - 13,280`) | `+161` B (`119,826 - 119,665`) | `-0.072` B / `+0.327` B coder interval residual |

### Confidence-Regime Breakdown (`p2 = p32_R2 / 2^32`)
- **`100KB` (`+37.0721` B total):** `<0.01`: `-4.9818` B; `[0.01,0.1)`: `+4.5306` B; `[0.1,0.3)`: `+8.4646` B; `[0.3,0.7)`: `+22.0537` B; `[0.7,0.9)`: `+4.5821` B; `[0.9,0.99)`: `+2.2868` B; `>=0.99`: `+0.1360` B.
- **`1MB` (`+160.6734` B total):** `<0.01`: `-20.9172` B; `[0.01,0.1)`: `-37.8820` B (`<0.1` combined = `-58.799` B); `[0.1,0.3)`: `+48.6801` B; `[0.3,0.7)`: `+147.8696` B; `[0.7,0.9)`: `+43.9612` B (`[0.1,0.9)` combined = `+240.511` B); `[0.9,0.99)`: `-7.4429` B; `>=0.99`: `-13.5954` B (`>=0.9` combined = `-21.038` B).

*Note on terminology:* Per-decision ideal Shannon delta sums `-log2(p_R3(bit)) + log2(p_R2(bit))`; it accurately attributes predictive degradation (~`0.07–0.33` B of the actual range-coder archive delta), while exact byte count depends on discrete 32-bit range renormalization (`floor_stage::Mid`). Notice also `TASK012E3_DIAG` binned by `p32_R2 / 2^32` (confirmed by exact match of counts `1,816,678` etc.), not raw `base_p16 / 65536`.

---

## 4. `hidC` and TF1 Temporal Alignment

### Exact Cadence Mechanics (Source Facts)
1. **TF1 (`Tf1Engine::LastHidden()`):** `Predictor::Perceive(bit)` (`src/predictor.cpp:1762-1764`) invokes `tf1_engine_->Step(...)` once on `byte_update` (completion of every transformed byte), updating `impl_->xn` (`192` floats). Before byte 0 completes, `xn` is zero (`8` leading zeros per `kHid[0..31]` in `TASK012E3_DIAG_FEATURE_STATS.csv`). Even on `ChrForced()` bytes (where `Encoder::Encode` skips `bit_head::Adjust`/`Observe`), `Perceive()` still runs `Tf1Engine::Step()` and advances `LastHidden()`.
2. **BITLSTM `hidC` Refresh (`bit_head::Adjust()`, `src/bit_head.cpp:1035-1050`):** Recomputes `hidC = hidP * aux_hid` only when `(s.i >> 3) != s.hid_byte`. Because `s.i` increments inside `bit_head::Observe()` (`line 1100`), it advances ONLY on BITLSTM-active bits (`!ChrForced() && !AdepthSkipped()`).
3. **Observed Desynchronization Rate:**
   - `100KB`: `55,608` stream bytes vs `33,531` `hidC` recomputations (`60.30%` of stream bytes; `268,248` active bits / `433,110` total).
   - `1MB`: `599,778` stream bytes vs `291,442` `hidC` recomputations (`48.59%` of stream bytes; `2,331,534` active bits / `4,619,573` total).
   - Diagnostic note: `neural_diag.cpp:764` checked `(s.i & 7ULL) != 0ULL` (`hid_recompute_misaligned_count = 0`), which only tested bit-clock divisibility by 8 rather than alignment to transformed stream bytes.

### Answers to Workstream B Questions
1. **Does TF1 hidden state advance every byte or bit?** Once per transformed byte (`Perceive`, `byte_update == true`).
2. **Does `LastHidden()` change while BITLSTM is skipped?** **YES** — whenever skipped bits complete a byte (`ChrForced` or `adepth_.skip` on LSB bits).
3. **Does `hidC` reuse older TF1 projections after TF1 advances?** **YES** — whenever `s.i >> 3` does not advance across a completed stream byte, `hidC` holds an earlier byte's TF1 state while `tf1_slot`, `fw_slot`, and `tf_path` come from the *current* byte, and refreshes mid-byte whenever `s.i` crosses a multiple of 8 at `bpos > 0`.
4. **Is active-bit clock intentional?** `src/bit_head.cpp:1030-1034` explicitly documents *"recomputed once every eight bits the head sees and held in between"* as a speedup (`factor 3.0 -> 1.4` at `k=16`), alongside `s.hid_byte` commented `"byte hidC belongs to"` (`line 433`).
5. **Source evidence of offline training cadence:** Insufficient. `bit_head.h:77` (`"the trace output is not part of this build"`) and `encoder.cpp:101` (`BeginTraceByte` stub) omit the offline trace dumper/trainer, so whether offline training used `s.i >> 3` or stream-byte indexing is `UNKNOWN`.
6. **Impact of changing `hidC` to stream-byte key:** Would approximately double `hidP * aux_hid` recomputations on `1MB` (`291k -> ~600k`) and shift `x[50..81]` timing whenever prior bytes had skipped bits.

**Workstream B Classification:** **`POTENTIAL MISMATCH — RUNTIME/TRAINING EVIDENCE REQUIRED`**

---

## 5. Adaptive-Depth Interaction

- **[SOURCE FACT]** `src/adaptive_depth.h:56-62` explains that on `adepth_.skip` (`|adepth_z| > 7.0`), `mixer_1_` is skipped, leaving `layers_[1].Inputs()` stale; hence `bit_head` MUST be skipped (`!p_->AdepthSkipped()`).
- **[SOURCE FACT]** Measured skip rates (`diag_summary.json`): `38.06%` (`164,862 / 433,110`) on `100KB`, `49.53%` (`2,288,039 / 4,619,573`) on `1MB`. Moreover, `bpos_onehot[0..7]` means in `TASK012E3_DIAG_FEATURE_STATS.csv` show non-uniform skipping across bit positions (`bpos=0`: `8.55%`, `bpos=1`: `16.32%`, `bpos=4`: `16.05%`, `bpos=7`: `10.70%`), confirming that `adepth_` frequently skips parts of bytes without resetting `s.i % 8`.

---

## 6. SEMCACHE Feature Contract

- **[SOURCE FACT]** `SemAppend()` (`src/predictor.cpp:1608-1626` upstream / `1625-1643` Stage 3) appends 4 columns (`x[33..36]`) to `bitl_stage1_`:
  - `x[33]` (`s.rx`): `log((m1 / wsum + 0.01) / (m0 / wsum + 0.01))` — consistent-neighbour cache bit log-odds
  - `x[34]` (`s.rc`): `(m0 + m1) / wsum` — consistent neighbour mass fraction
  - `x[35]` (`s.b_smax`): `clamp((smax0 - 0.9) * 10.0, -1.0, 1.0)` — scaled top cosine similarity
  - `x[36]` (`s.agr`): `topb == t1 ? 1.0f : -1.0f` — agreement with TF1 top-1 byte
  All 4 are `0.0f` when `s.rok == 0` (proven `0` non-zeros across all `268,248` and `2,331,534` calls in `R3D`).
- **[SOURCE FACT]** Slot 1's `kSlotCols[1]` (`src/bit_head_weights.h:3097`) enables bits `33..36` (`0xff` for bytes `4`), confirming Slot 1 expects non-zero `x[33..36]` on bytes with TF1 entropy high enough to trigger SEMCACHE lookups (`p1 < 0.990`). However, no training metadata establishes how much of Slot 1's `+240.51` B `[0.1, 0.9)` excess cross-entropy comes from missing SEMCACHE vs overall logit overconfidence.

---

## 7. SEMCACHE Feature-Only Feasibility

*(Detailed breakdown in Deliverable 3: `TASK012E4A_SEMCACHE_FEATURE_ONLY_FEASIBILITY.md`.)*
- **Structurally possible, but NOT as simple as calling `SemByteStart()` + `SemPredBit()`:**
  1. **Critical Leakage Hazard (`SemSetInput` / `SemSetStage1`):** In Stage 2/3, `Predictor::SemSetInput()` (`predictor.cpp:587`) and `SemSetStage1()` (`619`) are **unguarded** — only `SemPredBit()` returning `sem_.ux = 0.0` keeps SEMCACHE out of `layers_[0]` (`mixer_0_[0..19]`) and `layers_[1]` (`mixer_1_[0]`). Enabling `SemPredBit()` without guarding `SemSetInput` / `SemSetStage1` would feed `s.ux` directly into `base_p`, breaking `R2` equivalence and confounding BITLSTM evaluation.
  2. **Helper Coupling (`TreffByteStart` & `SemUtByte`):** `SemByteStart()` (`862, 928, 1233`) depends on `treff_.a1` (TF1 top-1 byte computed by `TreffByteStart`), and calls `SemUtByte()` which computes `s.gm`, `s.gb`, `s.ngr` needed by `SemPredBit()` (`1432-1441`). Meanwhile `SemCorrect()`/`SemLearn()` and `TreffCorrect()`/`TreffLearn()` can remain gated off under `NEURAL_HARNESS`.
  3. **Memory Hazard:** `SemInit()` allocates **`2,096.00 MiB` (`2.047 GiB`)** across `s.key`, `s.val`, `s.slot`, `s.epos`, `s.hist`.

---

## 8. Resource Budget Assessment

| Configuration / Allocation | Source / Measured Basis | Size |
|---|---|---:|
| Host WSL2 Capacity (`/proc/meminfo`) | Observed `MemTotal` / `MemAvailable` | `9.711 GiB` (`10,182,308 KiB`) / `9.00 GiB` avail |
| Stage 3 `R3D` `1MB` Peak RSS (`time_v`) | Measured (`TASK012E3-DIAG`) | `5,532,976 KiB` (`5.277 GiB`) |
| Stage 2 `R2` `10MB` Peak RSS (`time_v`) | Measured (`TASK012D2`) | `5,677,052 KiB` (`5.414 GiB`) |
| `BITLSTM32` Incremental Allocation (`R3 - R2`) | `49,218` B `.rodata` + `73,568` B calloc (`TASK012E0`) | `122,786` B (`~0.12 MiB` — negligible) |
| SEMCACHE `SemTable` `mmap` (`s.key/val/slot/epos/hist`) | Source exact (`semantic_cache.h:51-58, 76`, `predictor.cpp:805-809`) | **`2,197,815,296` B (`2,096.00 MiB` = `2.047 GiB`)** |
| SEMCACHE End-Stage `State` inside `Predictor` | Source exact (`semantic_cache.h:83-86, 194-196`) | `2,088,960` B weights + `~140 KiB` index (`~2.2 MiB` inline) |
| Estimated RSS with SEMCACHE Feature-Only (`1MB` / `10MB` / Steady) | Baseline `~5.3–5.4 GiB` + partial/full `SemTable` touch (`aux_build`: `ppmd_page::raum == 0`, demand-faulted) | **`~6.4–6.8 GiB`** (`1MB/10MB`) to **`~7.46 GiB`** steady state (near/above `7.00 GiB` safety threshold) |
| **`alpha = 0.50` Calibration Adjustment (`d -> 0.5f * d`)** | **Scalar float multiply in `bit_head::Adjust()`** | **`0` B heap, `0` B `.rodata`, `0` B RSS delta** |

---

## 9. Quantization-Aware Calibration Sensitivity

### Mathematical Validity & Exact Interval Formulation (`bit_head.cpp:989-1069`)
1. **Exact Trajectory Invariance (`[SOURCE FACT]`):** By `bit_head.h:27-28`, `Predictor::Perceive()` never reads BITLSTM's adjusted probability. When `frozen = 1` and `SEMCACHE = OFF` (`kFMax = 0` in `floor_stage.h`), `floor_.P32`, `floor_.Update`, `head::h/c`, `s.i`, `s.nbuf`, and `s.prev_bit` are **100% invariant to `alpha * delta`**. Every counterfactual `alpha` runs on identical underlying predictions `base_p` and identical recurrent states `s.delta`.
2. **Exact Recovery Bounds from Trace Pairs (`diag_trace_base_p16.bin`, `diag_trace_p32.bin`):**
   - `t = ln((base_p / 65536) / (1 - base_p / 65536))` is **exact** (no quantization gap on `t` because `Adjust()` computes `t` directly from `base_p`).
   - **Set 1 (`p32_R3 != p32_R2`):** BITLSTM strictly active (`267,621` on `100KB`, `2,327,683` on `1MB`). `q = p32_R3 >> 16`. The exact `d = clamp(delta, -8, 8)` interval producing `q = trunc(1 + 65534 * sigmoid(t + d))` is:
     - `d_lo = -8.0` if `q <= 1` else `max(-8.0, logit((q - 1) / 65534) - t)`
     - `d_hi = +8.0` if `q >= 65534` else `min(+8.0, logit(q / 65534) - t)`
     Verification check: across all `267,621 + 2,327,683` decisions, reconstructing `q` at `alpha = 1.00` gave **`0` mismatches**.
   - **Set 2 (`p32_R3 == p32_R2 != (base_p << 16)`):** Proven `AdepthSkipped()` (`164,397` on `100KB`, `2,287,476` on `1MB`); `dll = 0` with zero uncertainty for all `alpha`.
   - **Set 3 (`p32_R3 == p32_R2 == (base_p << 16)`):** Ambiguous between `AdepthSkipped()` (`floor_P32` coincidentally exact) and BITLSTM `q == base_p` (`1,092` decisions = `0.252%` on `100KB`; `4,414` = `0.096%` on `1MB`). Bounds take `[min, max]` over BOTH branches!

### Aggregate Calibration Sensitivity Results (Ideal Shannon Bytes Delta vs `alpha = 0.00` / `R2`)

| Fixture & Split | Decisions | `alpha = 0.00` (`R2`) | `alpha = 0.25` `[lo, hi]` B | `alpha = 0.50` `[lo, hi]` B | `alpha = 0.75` `[lo, hi]` B | `alpha = 1.00` (`R3`) |
|---|---:|---:|---:|---:|---:|---:|
| **`100KB ALL`** *(repl)* | `433,110` | `+0.000` | **`[-19.599, -19.164]`** | **`[-19.344, -18.507]`** | `[-0.429, +0.773]` | `+37.072` |
| **`1MB DEV`** (`blks 0..72`) | `2,304,955` | `+0.000` | `[-104.293, -102.582]` | **`[-122.798, -119.447]`** | `[-58.403, -53.391]` | `+90.651` |
| **`1MB HOLDOUT`** (`73..146`) | `2,314,618` | `+0.000` | `[-98.126, -96.537]` | **`[-119.200, -116.065]`** | `[-64.284, -59.501]` | `+70.023` |
| **`1MB ALL`** (`147` blks) | `4,619,573` | `+0.000` | `[-202.419, -199.119]` | **`[-241.997, -235.512]`** | `[-122.686, -112.891]` | `+160.673` |

*Exact quantization ambiguity:* Maximum interval width on `q_alpha` across all differing decisions is `{0.25: 4..5, 0.50: 3, 0.75: 2}` integer steps out of `65536`. On `1MB`, worst-case total quantization spread at `alpha = 0.50` is only `6.48` B (`2.7%` of the `-235.5` B worst-case saving).

---

## 10. Development/Holdout Analysis (`1MB` Predeclared Split)

Inside `1MB` (`147` contiguous `4,096`-byte blocks), blocks `0..72` form the contiguous **DEV** half (`2,304,955` decisions) and blocks `73..146` form the contiguous **HOLDOUT** half (`2,314,618` decisions). Full per-regime details live in `TASK012E4A_ALPHA_SENSITIVITY.csv`.

1. **Every Confidence Regime Turns Beneficial at `alpha = 0.50` on Both DEV and HOLDOUT:**
   - **`DEV` `alpha = 0.50` `[lo, hi]` B:** `<0.01`: `[-12.31, -11.78]`; `[0.01,0.1)`: `[-31.52, -30.97]`; `[0.1,0.3)`: `[-17.11, -16.72]`; `[0.3,0.7)`: `[-11.02, -10.47]`; `[0.7,0.9)`: `[-18.43, -18.08]`; `[0.9,0.99)`: `[-23.87, -23.34]`; `>=0.99`: `[-8.53, -8.09]`. (**`67/73` blocks win**.)
   - **`HOLDOUT` `alpha = 0.50` `[lo, hi]` B:** `<0.01`: `[-7.77, -7.36]`; `[0.01,0.1)`: `[-35.02, -34.49]`; `[0.1,0.3)`: `[-20.83, -20.44]`; `[0.3,0.7)`: `[-8.82, -8.26]`; `[0.7,0.9)`: `[-14.85, -14.49]`; `[0.9,0.99)`: `[-24.68, -24.16]`; `>=0.99`: `[-7.23, -6.88]`. (**`71/74` blocks win**.)
2. **Spatial & Quartile Robustness on `1MB`:**
   - At `alpha = 1.00`: all four quartiles lose (`+69.24`, `+20.01`, `+34.96`, `+36.46` B); `105/147` blocks lose.
   - At `alpha = 0.50`: **all four quartiles win substantially** (`[-55.45,-53.67]`, `[-65.82,-64.29]`, `[-61.65,-60.05]`, `[-59.07,-57.50]` B), with only `9/147` losing blocks (`6` DEV, `3` HOLDOUT).
   - At `alpha = 0.25`: `144–145/147` blocks win (`2–3` losing), yielding `[-202.42, -199.12]` B (`-33.69` B in `[0.3,0.7)`, slightly softer in `[0.01,0.1)` and `[0.9,0.99)` than `0.50`).
3. **100KB Replication:** Both `alpha = 0.25` (`[-19.60, -19.16]` B) and `alpha = 0.50` (`[-19.34, -18.51]` B) save `~19` B over `R2` (`~56` B over `R3`), confirming zero overfitting to DEV.

---

## 11. Competing Causal Explanations

| Explanation | Supporting Evidence | Gaps / Risks | Conclusion |
|---|---|---|---|
| **1. Overconfident Logit Scale (`~2x` Optimal Gain)** | U-shaped log-loss across `alpha`: `alpha = 0.50` improves **all 7 confidence bins** across `DEV`, `HOLDOUT`, and `100KB` (`-235.5` to `-242.0` B vs `R2` on `1MB`); explains `46.2%` wins / `53.8%` losses with quadratic KL variance dominating `[0.1, 0.9)`. | `R2` vs `R3_cal` actual arithmetic-coded runtime delta on `1MB` & `10MB` still needs clean runtime verification (`0.50` vs `1.00`). | **Primary actionable cause supported by direct trace evidence.** |
| **2. Zeroed SEMCACHE (`x[33..36] == 0.0f`)** | Verified `100%` zero on `4` Slot-1 active columns. May shift weights/biases somewhat. | Would cost `2.05 GiB` mmap (`~6.4–7.5 GiB` RSS on `9.7 GiB` host), requires decoupling `SemSetInput`/`SemSetStage1`, and `SEMCACHE` is a separate future stage. | **Do not prioritize before testing `alpha = 0.50`.** |
| **3. `hidC` Refresh Phase Lag (`s.i >> 3`)** | Confirmed only `48.6%` (`1MB`) of stream bytes trigger `hidC` refresh (`adepth` skips `49.5%`). | Training script absent (`UNKNOWN` if trained with `s.i >> 3`); changing cadence risks weight mismatch; even with `s.i >> 3`, `alpha = 0.50` ALREADY produces strong positive gain (`-235` to `-242` B) on `1MB`. | **Hold (`UNKNOWN` training cadence); do not mix with Path B.** |

---

## 12. Recommended Next Experiment

**Authorize Path B — Single Isolated Calibration Experiment (`BITLSTM` `alpha = 0.50` vs `R2` & Unscaled `R3`):**
- **Exact Scope (One Variable Only):** Multiply clamped logit residual `d` in `bit_head::Adjust()` (`src/bit_head.cpp:1062-1065`) by macro-gated `0.5f` (`NEURAL_BITLSTM_SCALE` = `0.5f` vs default `1.0f`). Zero changes to `weights`, `SEMCACHE` (`OFF`), `hidC` cadence (`s.i >> 3`), `TF1`, `FastWeights`, `Gate` (`kZoneNone`), `Prompt`, `Z3`, or `CMIX_NEURAL_VOCAB=208`.
- **Predeclared Evaluation Plan:** Compare clean `R2` (`alpha=0`), unscaled `R3` (`alpha=1.0`), and calibrated `R3_cal` (`alpha=0.50`) on `100KB` and `1MB` first (including lossless decode verification and RSS gate check), before any larger fixture authorization (`4MB`/`10MB`).
- **Predeclared Success Criterion:** `R3_cal` (`alpha=0.50`) must compress **strictly smaller than `R2`** (`<= -15` B on `100KB`, `<= -220` B on `1MB`) with zero encode/decode mismatch and `<= 0.1 GiB` RSS delta over `R2`.

---

## 13. Risks and Unknowns

1. **Runtime Arithmetic Renormalization Drift (`[RUNTIME VERIFICATION REQUIRED]`):** Shannon cross-entropy predicts `~ -235.5` to `-242.0` B on `1MB` over `R2`; exact integer byte count on an actual binary run (`cmix_neural_r3_cal`) has `~0.1–0.5` B coder-drift uncertainty.
2. **Scale Extrapolation Beyond `1MB` (`[UNKNOWN]`):** `1MB` holdout (`Blocks 73..146`, bytes `~300KB–600KB` compressed WRT / `~500KB–1MB` raw) validates generalization across the second half of `1MB`, but compression behavior on `10MB+` (diverse encyclopedia structure) requires empirical testing after clean `100KB/1MB` confirmation.
3. **Offline Training Cadence & SEMCACHE Gap (`[UNKNOWN]`):** Whether unscaled `alpha = 1.0` fails *solely* because of zeroed SEMCACHE / absent `enwik9` Gate or because of inherent BITLSTM variance remains unverified until `SEMCACHE` reaches its own stage.

---

## 14. Final Engineering Verdict

**`GO — A SINGLE CONTROLLED FOLLOW-UP EXPERIMENT IS JUSTIFIED`**

Quantization-aware offline sensitivity analysis across `4,619,573` (`1MB`) and `433,110` (`100KB`) coder decisions proves that frozen Slot-1 `BITLSTM32` carries genuine predictive signal that is currently masked by ~2× logit overshoot in `[0.1, 0.9)`. Scaling `delta` by `alpha = 0.50` turns all 7 confidence regimes net-beneficial simultaneously on both `DEV` (`[-122.80, -119.45]` B) and unseen `HOLDOUT` (`[-119.20, -116.07]` B) at zero memory cost (`0` B extra RAM) and exact trajectory invariance. Authorizing Path B (`alpha = 0.50` isolated experiment) cleanly resolves the Stage 3 regression decision without entangling `hidC` or `2.05 GiB` `SEMCACHE` changes.
