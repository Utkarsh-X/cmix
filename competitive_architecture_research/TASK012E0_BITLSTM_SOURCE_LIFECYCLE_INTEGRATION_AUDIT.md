# TASK012E0 — BITLSTM SOURCE, LIFECYCLE AND INTEGRATION AUDIT

**Programme:** Hutter Prize — Competitive Architecture Research  
**Sprint:** Stage 3 Research Preparation  
**Task:** 012E0 — BITLSTM (`BITLSTM32` / `bit_head`) Read-Only Architecture Audit  
**Baseline Pinned Upstream:** `/root/cmix-neif-2.0-src/` (commit `35d1957a5074db802fc134126afc77b76d931761`, tree `0084a8876b81e7eac41903337dbb8b4762f0e6c7`)  
**Stage 2 Reference Workspace:** `/root/cmix-neif-2.0-neural-stage2/` (`cmix_neural_r2` = `444,344` B, SHA-256 `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea`)  
**Execution Mode:** Strictly read-only (zero source edits, zero builds, zero compression/decompression runs)  

---

## 1. Executive Summary

**[SOURCE FACT]** `BITLSTM32` is implemented in `src/bit_head.h`, `src/bit_head.cpp`, and `src/bit_head_weights.h` under namespace `bit_head` as a frozen (`frozen = 1`), single-layer `32`-cell SiLU-projected LSTM bit-probability corrector that adds a clamped scalar logit delta `delta in [-8.0, +8.0]` to `t = log(p1 / (1 - p1))` immediately after `Discretize(Predictor::Predict())` and before `floor_stage::Stage::P32`, `Predictor::SemCorrect`, and `floor_stage::Mid` in both `Encoder::Encode` and `Decoder::Decode`.

**[SOURCE FACT]** In Stage 2 (`cmix_neural_r2`, built with `-DNEURAL_HARNESS=1 -DNEURAL_TF1_ONLY=1 -DNEURAL_FASTWEIGHTS=1`), `BITLSTM32` is disabled exclusively by preprocessor overrides in `src/bit_head.h` (`Enabled() -> false`, `AuxOff() -> true` when `NEURAL_HARNESS != 0`). Its upstream feature builders (`MlAppend()`, `SemAppend()`, `bitl_hid_`, `bitl_m1raw_`, `bitl_override_`, and `bitl_zone_`) and the `bit_head.cpp` translation unit remain compiled and wired in `src/predictor.cpp` and `makefile`.

**[ENGINEERING INTERPRETATION]** Four critical architectural findings govern Stage 3 readiness:

1. **Slot 0 Trap Under Stage 2 Stubbed Gate (`kZoneNone`):** `[SOURCE FACT]` `g_head.slot` initializes to `0` (`src/bit_head.cpp:437`), where Slot 0 uses only `16` cells and `26` sparse inputs (omitting all FastWeights/path/SEMCACHE/TF1-hidden columns), and only transitions `0 -> 1` when `tf_gate::ctx.zone == 3` is observed and then exited (`src/bit_head.cpp:962-964`). Because Stage 2 `src/tf1/tf1_gate.cpp` holds `tf_gate::ctx` permanently at `{0, 0, 0}`, flipping `Enabled()` alone would trap `BITLSTM32` in Slot 0 permanently. Stage 3 must initialize `s.slot = 1` (Text 1, `32` cells, all `82` active input columns) directly while keeping `ctx.pages == 0` so Slot `1 -> 2` remains inert.
2. **Actual Input Dimensionality is `82` (Padded to `88`), Not `81`:** `Head::nin = 81` is commented `"// features without prev_bit"` (`src/bit_head.cpp:349`). `prev_bit` at `x[49]` and `hidC[0..31]` at `x[50..81]` produce `82` active inputs padded with `6` zeros to `inw = 88`, verified independently by `kSlotCols[1]` having bits `0..81` all `1` (`82 * 32 = 2,624` live `win` weights).
3. **Offline BF16 Weights, Runtime `fp32` Execution, Zero Online Learning:** `kBlobW` stores split-planar BF16 offline weights (`49,158` B for `24,579` values across 3 slots), unpacked once at initialization into `float` (`fp32`) arrays (`Head::prec = 0`, `Head::frozen = 1`). Neither online learning nor runtime BF16 rounding occurs.
4. **Disabled SEMCACHE Columns Already Tolerated by Stage 2 Layout:** In Stage 2 `src/predictor.cpp:623-627`, `SemAppend()` runs unconditionally (producing `n_stage1 == 39`) while `SemByteStart` is disabled by `NEURAL_HARNESS`, cleanly zero-filling `x[33..36] = 0.0f` without tripping `bit_head::Adjust()`'s `n_stage1 != 39` abort guard (`src/bit_head.cpp:950`). `[HYPOTHESIS]` Because `kSlotCols[1]` enables bits `33..36`, Slot 1's pretrained `win` weights expect live SEMCACHE statistics when active, so Stage 3 empirical compression delta with zeroed SEMCACHE columns is `[RUNTIME VERIFICATION REQUIRED]`.

**Final Engineering Verdict:** **`GO — STAGE 3 IMPLEMENTATION DESIGN READY`**

---

## 2. Scope and Immutable Baselines

**[SOURCE FACT]** All evidence was collected strictly read-only from:
- **Pinned upstream:** `/root/cmix-neif-2.0-src/` at commit `35d1957a5074db802fc134126afc77b76d931761`, tree `0084a8876b81e7eac41903337dbb8b4762f0e6c7`, `git status -s` empty.
- **Stage 2 workspace:** `/root/cmix-neif-2.0-neural-stage2/`, unmodified baseline with Stage 2 binaries:
  - `R1` (`cmix_neural_r1`, `433,080` B, SHA-256 `aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8`): `TF1=ON`, `FastWeights=OFF`, `BITLSTM=OFF`, `SEMCACHE=OFF`.
  - `R2` (`cmix_neural_r2`, `444,344` B, SHA-256 `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea`): `TF1=ON`, `FastWeights=ON`, `BITLSTM=OFF`, `SEMCACHE=OFF`.
- **Validated Stage 2 10MB Baseline Context (`TASK012D2`):** On `enwik8_10mb.dat` (`10,000,000` B) with `CMIX_NEURAL_VOCAB=208`, `R1` achieved `1,204,847` B and `R2` achieved `1,201,592` B (`-3,255` B / `-0.270159%`), both passing lossless decode verification with Peak RSS ~`5.41 GiB`.

**Out-of-scope / Must remain OFF in Stage 3:** `SEMCACHE`, `CoderGate` (`kZoneNone`, `ctx={0,0,0}`), `CoderPrompt`, `CoderZ3`, `enwik9` metadata automata (`AUX_BUILD=1` / `MetablockInert()`), `PPMd` changes, `TF1` redesign, `FastWeights` redesign, and `256`-vocab alterations (`CMIX_NEURAL_VOCAB=208` stays fixed).

---

## 3. Source Inventory

| Repo-Relative Path | Symbol / Construct | Lines | Role & Source Fact |
|---|---|---|---|
| `src/bit_head.h` | `Enabled()`, `AuxOff()`, `MetaOff()`, `Init()`, `SetAux()`, `SetTf()`, `SetZone()`, `Adjust()`, `Observe()`, `Shutdown()` | 50–159 (upstream); 109–125 (Stage 2) | Declares public API, compile-time guards (`51–102`), and Stage 2 `NEURAL_HARNESS` suppression (`112–120` in Stage 2). |
| `src/bit_head.cpp` | `Exp8`, `Sigmoid8`, `Tanh8`, `DotPadded`, `Bf16`, `Rng`, `Head`, `g_head`, `LoadBlob`, `NextSlot`, `Forward`, `Init`, `Adjust`, `Observe` | 1–1104 | Complete `BITLSTM32` engine. Note: `BackwardT`, `BackwardWindow`, `FinishGroup`, `ApplyT`, `Bf16` are dead at runtime because `frozen=1`, `prec=0`. |
| `src/bit_head_weights.h` | `kBlobW[49158]`, `kBlobN`, `kSlotOff[3]`, `kSlotH[3]`, `kSlotCols[3][11]`, `kBlobTafelN[3]` | 1–3101 | Offline-trained split-planar BF16 parameter blob for Slots 0, 1, 2. |
| `src/predictor.h` | `bitl_stage1_`, `bitl_n_stage1_`, `bitl_m1raw_`, `bitl_override_`, `bitl_hid_`, `bitl_n_hid_`, `bitl_tf_`, `bitl_n_tf_`, `bitl_zone_` | 35, 56–76 | Staging fields bridging `Predictor` to `bit_head`. |
| `src/predictor.cpp` | `AddMixers()`, `MlAppend()`, `SemAppend()`, `FwSetStage1()`, `SemSetStage1()`, `Predict()`, `Perceive()`, `ObserveKnownBit()` | 170–230, 275–288, 410–427, 614–668, 858–862, 1401–1415, 1483–1490, 1621–1643, 1685–1798 | Populates `bitl_hid_`, `bitl_n_hid_=192`, `bitl_zone_`, `bitl_stage1_` (`39` cols), `bitl_m1raw_`, `bitl_override_`. `SemAppend()` stays active even under Stage 2 `NEURAL_HARNESS`. |
| `src/coder/encoder.cpp` | `Encoder::Encoder`, `Encoder::Encode`, `Encoder::EncodeRawBit`, `Encoder::ObserveKnownByte` | 3–16, 34–75 (Stage 2) | Registers `SetAux/SetTf/SetZone/Init`; calls `Adjust()` & `Observe()` on non-forced, non-adepth-skipped coded bits. |
| `src/coder/decoder.cpp` | `Decoder::Decoder`, `Decoder::Decode` | 3–16, 29–77 (Stage 2) | Mirrors `Encoder` registration, `Adjust()`, and `Observe()` in identical order. |
| `src/floor_stage.h` | `Stage::P32`, `Stage::Update`, `floor_stage::Mid` | 180–269 | Receives `p` modified by `bit_head::Adjust()` and `bb_bitl`; splits arithmetic interval. |
| `src/tf1/tf1_engine.cpp` | `LastHidden()`, `HiddenSize()`, `Step()` | 447–600 | Exposes `192`-float `impl_->xn` to `Predictor::bitl_hid_`. |
| `src/tf1/opt/model_opt.cpp` | `TransformerOptImpl::xn`, `begin()` | 857–863, 1240–1245 | Allocates/updates `xn` (`192` floats) after RMSNorm; `begin()` does NOT clear `xn`. |
| `src/tf1/tf1_gate.h`, `tf1_gate.cpp` | `tf_gate::ctx`, `GateCtx::zone`, `GateCtx::pages` | `tf1_gate.h:35`; `tf1_gate.cpp:48, 72, 221` (Stage 2) | Stubbed `{0,0,0}` in Stage 2; `tf1_gate.h:35` static_asserts `kHDRBLOCK == 3` matching `bit_head.cpp:963`. |
| `makefile` | `BITL_CXXFLAGS`, `BITL_DEP`, `cmix_neural_r2` | 29, 118–119, 169–223 (Stage 2) | Compiles `src/bit_head.cpp` with `-O3 ... -ffp-model=precise -ffp-contract=off` and NO `-flto`. |

---

## 4. BITLSTM Architecture Reconstruction

### 4.1 Intended vs Actual Implementation & Source Discrepancies
- **[SOURCE FACT]** Forward pass (`Head::Forward()`, `src/bit_head.cpp:649-689`) implements a single-layer `C = 32`-cell `LSTM` preceded by a `SiLU` input projection (`x -> in_proj -> z*sigmoid(z) -> a -> LSTM -> wout*h + bout -> delta`).
- **Discrepancy 1 (Input Width `81` vs `82`):** `[SOURCE FACT]` `Head::nin = 81` (`src/bit_head.cpp:349`) explicitly counts `"// features without prev_bit"` (`37 + 12 + 0 + 32 + 0 + 0 = 81`). Including `prev_bit` at `x[49]`, the active feature vector spans `x[0..81]` (`82` dimensions), padded to `inw = 88`.
- **Discrepancy 2 (Dead `ndrop` Guards):** `[SOURCE FACT]` `src/bit_head.h:58-63` static-asserts column-drop bounds `3..16`, and `src/bit_head.cpp:328-329` declares `ndrop = 14`. However, `Head::n1keep = n1 - 2 = 37` (`line 333`) and `Adjust()` (`lines 1000-1005`) only skip `j == 0` and `j == kBposCol (23)`. Columns `3..16` are **NOT** dropped; `ndrop` is dead code.
- **Discrepancy 3 (`LoadBlob` Hardcodes `SlotHas(0)` Check):** `[SOURCE FACT]` `Head::Build()` (`src/bit_head.cpp:602`) writes `if (SlotHas(0)) LoadBlob();`, while `LoadBlob()` indexes `kSlotOff[slot]`. Harmless only because `kBlobTafelN[0] != 0` and `kBlobTafelN[1] != 0`; checking `SlotHas(slot)` is cleaner when initializing at `slot = 1`.
- **Discrepancy 4 (`SetZone` / `aux_zone` Unused):** `[SOURCE FACT]` `bit_head::SetZone(p_->bitl_zone_)` sets `g_head.aux_zone` (`bit_head.cpp:939`), which is never read; `Adjust()` reads `tf_gate::ctx.zone` and `tf_gate::ctx.pages` globals directly (`lines 962-967`).

### 4.2 Forward Equations (`Head::Forward()`, `src/bit_head.cpp:649-688`)
For `C = 32`, `inw = 88`:
1. Input projection: `z[r] = DotPadded(win + r*inw, x, 88) + bin[r]` for `r in 0..31`.
2. SiLU nonlinearity: `sg[r] = Sigmoid8(z[r])`, `a[r] = z[r] * sg[r]`.
3. LSTM pre-activations (`k in 0..127` = `4*C` stacked `[i, f, g, o]`): `pre[k] = DotPadded(wih + k*32, a, 32) + DotPadded(whh + k*32, hprev, 32) + bg[k]`.
4. Gates & state update (`r in 0..31`): `gi = Sigmoid8(pre[0..31])`, `gf = Sigmoid8(pre[32..63])`, `gg = Tanh8(pre[64..95])`, `go = Sigmoid8(pre[96..127])`; `c = gf * cprev + gi * gg`; `tc = Tanh8(c)`; `h = go * tc`.
5. Logit residual output: `delta = DotPadded(wout, h, 32) + bout`.

### 4.3 Multi-Slot Blob Organization (`src/bit_head_weights.h:3094-3098`)
| Slot | Intended Zone | Cells (`kSlotH`) | Offset (`kSlotOff`) | Active Input Cols (`kSlotCols`) | Live Weights | Role in Stage 3 |
|---|---|---:|---:|---|---:|---|
| `0` | Metablock | `16` | `0` | `26` cols (`[1..5,8,12,14,15,17,19..21,37..49]` — NO `MlAppend`, NO `SEMCACHE`, NO `hidC`) | `2,561` | **Skip (trap if `ctx.zone == 0`)** |
| `1` | Text 1 (`pages < 143227`) | `32` | `2,561` | `82` cols (`0..81` all active) | `11,009` | **Active Target** |
| `2` | Text 2 (`pages >= 143227`) | `32` | `13,570` | `82` cols (`0..81` all active) | `11,009` | Inactive (`ctx.pages == 0`) |

Verification: For Slot 1/2 (`C=32`, `nin_active=82`): `32*82 + 32 + 4096 + 4096 + 128 + 32 + 1 = 11,009`; `2561 + 11009 + 11009 = 24,579 == kBlobN`. Total `kBlobW` = `2 * 24,579 = 49,158` bytes.

---

## 5. 81-Dimensional Input Analysis

**[SOURCE FACT]** `Adjust()` (`src/bit_head.cpp:947, 989-1053`) constructs `s.x[0..87]` (`inw = 88`) on every non-forced, non-adepth-skipped coded bit. Here `s.xscale = 0` -> `xs = 1.0f`, `s.feat = 0` -> `kFeatSse = 0` (`nsse = 0`), `nzone = 0`, `ntf = 0`:

| `x[]` Index | Source Expression / Col | Count | Type / Normalization | Upstream Subsystem | Available in Stage 2/3 (`R2/R3`)? |
|---|---|---:|---|---|---|
| `x[0..18]` | `stage1[1..19]` | `19` | Continuous logits: stretched `mixer_0_[1..19]` outputs (`stage1[0]` = `mixer_0_[0]` `mx9` excluded) | Layer-0 Mixers (`Predictor::Predict`) | **YES** (live) |
| `x[19]` | `stage1[20]` | `1` | Continuous logit: `aux_aux_in` (`aux_fxcm_input`) | FXCM (`predictor.cpp:614`) | **YES** (live) |
| `x[20]` | `stage1[21]` | `1` | Continuous logit: stretched `tf1_slot` output | TF1 (`predictor.cpp:615`) | **YES** (live) |
| `x[21]` | `stage1[22]` = `MlAppend o[0]` | `1` | Continuous logit: `layers_[1].Inputs()[22]` (`FwSetStage1` stretched `fw_slot_output`) | FastWeights (`predictor.cpp:418, 618`) | **YES** (live in `R2/R3`) |
| `x[22..27]` | `stage1[24..29]` = `MlAppend o[2..7]` | `6` | Binary 6-hot (`0.0f / 1.0f`) `tf_path::st.ps` rank bucket (`0..5`); skipped index `23` (`kBposCol`) | TF1 Path State (`MlPath`, `predictor.cpp:422`) | **YES** (live) |
| `x[28..31]` | `stage1[30..33]` = `MlAppend o[8..11]` | `4` | Binary 4-hot (`0.0f / 1.0f`) `tf_path::st.conf` confidence bucket (`0..3`) | TF1 Path State (`MlPath`, `predictor.cpp:423`) | **YES** (live) |
| `x[32]` | `stage1[34]` = `MlAppend o[12]` | `1` | Bipolar signed (`-1.0f / +1.0f`, or `0.0f` if `!st.live`) `tf_path::st.d` | TF1 Path State (`MlPath`, `predictor.cpp:424`) | **YES** (live) |
| `x[33..36]` | `stage1[35..38]` = `SemAppend o[0..3]` | `4` | Continuous/bipolar (`rx, rc, b_smax, agr?1:-1`) when `sem_.rok`, else `0.0f` | SEMCACHE (`predictor.cpp:1625-1643`) | **ZERO-FILLED (`0.0f`)** (`SemByteStart` gated out) |
| `x[37]` | `m1raw * xs` (`xs=1.0f`) | `1` | Continuous raw logit before `Sigmoid::Logistic` (`end_z_` = `MxsBayMix(mixer_1_[0].Mix()+KtxAddMix())`) | Final Mixer (`predictor.cpp:621, 628`) | **YES** (live) |
| `x[38]` | `t / 12.203f` | `1` | Normalized terminal pre-BITLSTM logit: `t = log(p1 / (1 - p1))`, `p1 = base_p / 65536.0f` | `Discretize(Predict())` -> `Adjust` (`bit_head.cpp:989-1009`) | **YES** (live) |
| `x[39]` | `(t / 12.203f)^2` | `1` | Squared normalized logit (uncertainty/magnitude feature) | Derived in `Adjust` (`bit_head.cpp:1010`) | **YES** (live) |
| `x[40]` | `Sgn(t)` | `1` | Sign (`-1, 0, +1`) of `t` | Derived in `Adjust` (`bit_head.cpp:1011`) | **YES** (live) |
| `x[41..48]` | `bp = clamp((int)stage1[23], 0, 7)` | `8` | Binary 8-hot intra-byte bit position (`0 = MSB .. 7 = LSB`) | `manager_.bit_context_` via `MlAppend o[1]` (`bit_head.cpp:1012-1018`) | **YES** (live) |
| `x[49]` | `s.prev_bit` | `1` | `0.5f` after `Init()`/`NextSlot()`, then `(float)last_coded_bit` (`0.0f / 1.0f`) | `Observe()` (`bit_head.cpp:1029, 1099`) | **YES** (live) |
| `x[50..81]` | `hidC[0..31]` | `32` | Continuous Rademacher projection `hidP[32x192] * aux_hid[192]` (`±1/sqrt(192)`), seed `0x4849445052` (`"HIDPR"`) | `Tf1Engine::LastHidden()` = `impl_->xn` (`bit_head.cpp:552-561, 1035-1050`) | **YES** (live; `0` before byte 0) |
| `x[82..87]` | Zero padding | `6` | Constant `0.0f` for 8-float AVX2 alignment (`inw = 88`) | Zero-set per call (`bit_head.cpp:994`) | **YES** (`0.0f`) |

---

## 6. Numerical Representation and Model Execution

- **[SOURCE FACT]** Offline Storage (`src/bit_head_weights.h`): `kBlobW[49158]` encodes `kBlobN = 24,579` parameters in split-planar BF16 (`e[0]` = 8-bit exponent in `[0..kBlobN-1]`, `e[kBlobN]` = sign + 7-bit mantissa in `[kBlobN..2*kBlobN-1]`).
- **[SOURCE FACT]** Unpacking (`LoadBlob()`, `src/bit_head.cpp:624-631`): Once at initialization, each live parameter reconstructs an IEEE-754 `fp32` bit pattern via `(s & 0x80) << 24 | e[0] << 23 | (s & 0x7f) << 16`; unused cells/columns receive `0.0f`.
- **[SOURCE FACT]** Runtime Arithmetic: `Head::prec = 0` (`bit_head.cpp:359`), `Head::frozen = 1` (`line 435`). `Bf16()` and `Bf16_8()` rounding only execute inside backward update templates when `PREC != 0` (`lines 281, 291`). Runtime `Forward()` runs strictly in **`fp32` AVX2/FMA** (`DotPadded`, `Exp8`, `Sigmoid8`, `Tanh8`).
- **[SOURCE FACT]** Compiler Determinism Guard (`makefile:29, 118-119` & `src/bit_head.cpp:4-7`): `bit_head.cpp` is compiled as its own translation unit (`BITL_CXXFLAGS`) with `-O3 -march=x86-64-v3 -mtune=znver2 -ffp-model=precise -ffp-contract=off -fno-math-errno -fno-builtin`, explicitly **without `-flto`**, and both `Adjust` and `Observe` carry `__attribute__((noinline))`. Thus encoder and decoder execute the exact same machine code without cross-TU FMA fusion divergence.
- **[SOURCE FACT]** Alignment Assumptions: `DotPadded` uses unaligned `_mm256_loadu_ps` and padded length `inw = 88` (multiple of 8), `C = 32` (multiple of 16, guarded by `bit_head.h:82`). No 32-byte alignment is required on `calloc` pointers.

---

## 7. Recurrent State Lifecycle

| State Field | Initialization | Inference Mutation (`Adjust`) | Learning/Update Mutation (`Observe`) | Article Reset (`begin_article`) | Encoder/Decoder Symmetry |
|---|---|---|---|---|---|
| `h[0..31], c[0..31]` | **YES** (`calloc` zeroed; also zeroed in `Adjust` when `nbuf == 0` at `973-975`) | **YES** (`nbuf == 0` reset; `Forward()` computes new `h, c` at `674, 676`) | **NO** | **NO** (resets every `seq = 1024` coded bits, NOT at TF1 article boundaries) | **YES** (identical `nbuf` and `s.i` increments; proven from source) |
| `hprev, cprev` | **YES** (`calloc` zeroed at `567`) | **YES** (`memcpy(hprev, h)`, `memcpy(cprev, c)` at `985-986`) | **NO** | **NO** | **YES** |
| `nbuf` | **YES** (zeroed in `g_head` `.bss`) | **NO** | **YES** (`++s.nbuf`, wraps to `0` at `wlen = 1024` at `1081-1085`) | **NO** | **YES** |
| `prev_bit` | **YES** (`0.5f` at `Init():916`, `NextSlot():643`) | **NO** (read at `1029`) | **YES** (`s.prev_bit = (float)bit` at `1099`) | **NO** | **YES** (updates from decoded/encoded `bit`) |
| `s.i` | **YES** (`0` in `.bss`) | **NO** (read at `950, 1037`) | **YES** (`s.i = s.i + 1` at `1100`) | **NO** | **YES** |
| `hid_byte`, `hidC[0..31]` | **YES** (`hid_byte = ~0ULL` at `917`; `hidC` zeroed) | **YES** (recomputed when `(s.i >> 3) != hid_byte` at `1037-1046`) | **NO** | **NO** (sees stale `xn` on first byte of new article) | **YES** (causal `aux_hid`, deterministic `hidP`, symmetric `s.i`) |
| `slot, seen3, trig` | **YES** (`0` by default; Stage 3 sets `slot = 1`) | **YES** (Slot switching checked at `962-969`; inert in Stage 3 if `slot = 1` and `pages == 0`) | **NO** | **NO** | **YES** |
| Weights (`win..bout`) | **YES** (`LoadBlob()` at `602, 605-632`) | **NO** | **NO** (`frozen = 1`) | **NO** | **YES** |
| Optimizer / TBPTT (`m1*, m2*, bx..wsc`) | **NO** (never allocated when `frozen = 1`) | **NO** | **NO** | **NO** | **YES** |
| `sd_ring, sd_sum, pend_sd` | `sd_ring` alloc zeroed; `sd_sum=0` | `pend_sd = t - m1raw` written (`1022`), unused | **NO** (`feat = 0`, `kFeatSse = 0`) | **NO** | **YES** |
| `aux_hid` (`Tf1Engine::xn[192]`) | **YES** (zeroed in `TransformerOptImpl`) | **NO** (updated once per byte in `Perceive -> Tf1Engine::Step`) | **NO** | **NO** (`begin_article()` resets KDA/KV/`t`, NOT `xn`) | **YES** |

### Lifecycle Ordering & Subtle Findings
1. **Coder Loop Order (`encoder.cpp:34-69`, `decoder.cpp:30-69`):** If `p_->ChrForced()`, returns early WITHOUT calling `Adjust()` or `Observe()`. Otherwise: `Predict() -> Discretize() -> Adjust() -> floor_.P32() -> SemCorrect() -> Mid() -> arith code/decode -> floor_.Update() -> SemLearn() -> Observe() -> Perceive()`.
2. **Known/Injected Bytes (`ObserveKnownBit`, `predictor.cpp:1790-1793`):** Calls `Predict(); Perceive(bit);` directly — NEVER invokes `Encoder::Encode` / `bit_head::Adjust` / `Observe`. `Pretrain(bit)` (`predictor.cpp:1799+`) likewise never calls `bit_head`.
3. **1024-Bit Window Reset Trigger (`bit_head.cpp:973-976`):** Because `Head::tbptt = 1` and `Head::seq = 1024`, reset depends on `s.nbuf == 0`, where `s.nbuf` counts coded bits modulo `1024` via `Observe()`.
4. **`hidC` Byte-Phase Drift (`[ENGINEERING INTERPRETATION]`, `bit_head.cpp:1037`):** `Adjust()` refreshes `hidC` when `(s.i >> 3) != s.hid_byte`. Whenever `ChrForced()` or `AdepthSkipped()` skips bits inside a stream byte, `s.i` advances fewer than 8 per byte and drifts out of phase with byte boundaries. Both Encoder and Decoder drift identically (symmetric), so parity holds, though `hidC` refreshes at `s.i % 8 == 0` rather than bit 0 of every stream byte.
5. **Stale Cross-Article `xn` (`[SOURCE FACT]`, `tf1_engine.cpp:585-586`, `model_opt.cpp:858-860, 1240`):** `begin_article()` resets KV/KDA state on document breaks without clearing `impl_->xn`, so byte 0 of a new article passes the prior article's final `xn` into `hidC` (deterministic on both sides, matching upstream `cmix-neif 2.0`).

---

## 8. Prediction and Mixer Integration

### Path to Arithmetic Coder (`encoder.cpp:40-60`, `decoder.cpp:39-61`)
1. `p_float = Predictor::Predict()` (`MxsBayMix -> Logistic -> SSE -> final_mix::SseMix -> ISBN -> cvz.End -> clamp -> id_exclude::Hard` or `byte_mixer_override`).
2. `p16 = Discretize(p_float) = 1 + 65534 * p_float`.
3. `p_adj = bit_head::Adjust(p16, bitl_stage1_, 39, bitl_m1raw_, bitl_override_)`:
   - If `override_active != 0` (`byte_mixer_override >= 0`): **still executes `Forward()`** (updating `h, c, s.delta`), sets `s.skip = 1`, returns `p16` unchanged!
   - Otherwise computes `delta_clamped = clamp(s.delta, -8.0f, +8.0f)`, `pnew = Sigmoidf(t + delta_clamped)`, `q = clamp((uint)(1.0f + 65534.0f * pnew), 1, 65535)`.
4. `p32 = floor_.P32(q, override, AdepthSkipped()?1:0, bb_bitl, bb_z_, bitl_m1raw_, 0, bpos)`:
   - In release config (`kFMax = 0` in `floor_stage.h:188`), when `!AdepthSkipped()` (note `BITLSTM` only runs when `!AdepthSkipped()`), `floor_.P32` returns `q << 16` verbatim (`q` lossless in 32-bit fixed point), bypassing Bayesian floor correction (only skipped bits take part).
5. `p32 = Predictor::SemCorrect(p32)`: In Stage 2/3 (`NEURAL_HARNESS=1`), returns `p32` unchanged (`predictor.cpp:1402-1404`).
6. `floor_stage::Mid(x1_, x2_, p32)` splits the range coder interval.
7. **Post-hoc isolation:** BITLSTM's output (`delta`, `q`) NEVER feeds back into `mixer_0_`, `mixer_1_`, `SSE`, `final_mix`, `Tf1Slot`, `fw_slot_`, or `Predictor::Perceive` weights (`bit_head.cpp:420`: *"nothing the head computes from them re-enters the predictor"*). Only `last_p16_` inside `Predictor` remains pre-BITLSTM.

### Separation of Activation Claims (Task Section 4E)
1. **Allocated:** `g_head` in `.bss` + `Alloc()` in `Head::Build()` (`73,568` B heap). Currently NOT allocated because `Init()` is gated by `Enabled() == false`.
2. **Initialized:** `LoadBlob()` decodes Slot `k` weights into `fp32`. Must load **Slot 1** (`kSlotOff=2561`, `C=32`), NOT Slot 0.
3. **Inference Executing:** `Adjust()` runs `hidP*aux_hid` + `Forward()`. Requires `Enabled() && !AuxOff() && !MetaOff() && !AdepthSkipped() && !ChrForced()`.
4. **Internal State Updating:** `Forward()` updates `h, c, hprev, cprev`; `Observe()` updates `prev_bit, s.i, nbuf` (all non-weight recurrent state updates even when `frozen = 1`).
5. **Non-Neutral Prediction:** Happens whenever `delta != 0` (true immediately on Slot 1 since `wout`/`bout` are non-zero pretrained values).
6. **Influencing Final Probability:** Only when `override_active == 0` (`!ChrForced()`, `!AdepthSkipped()`, `byte_mixer_override < 0`). In Stage 3, `p32 = q << 16` passes directly through disabled `SemCorrect` to `floor_stage::Mid`.
7. **Improving Compression:** `[RUNTIME VERIFICATION REQUIRED]` Depends on whether Slot 1 pretrained weights (trained with live SEMCACHE and `enwik9` warmup) generalize positively on Stage 2 `R2` features with `x[33..36] == 0.0f` and `100KB/1MB/10MB` prefixes.

---

## 9. Interaction with TF1 and FastWeights

- **[SOURCE FACT]** **TF1 dependency:** `BITLSTM` reads `bitl_hid_` = `Tf1Engine::LastHidden()` (`192` floats) projected to `32` floats, `stage1[21]` (`tf1_slot` logit), and `stage1[24..34]` (`tf_path` 6+4+1 path features from `MlPath`). Does NOT mutate TF1 state.
- **[SOURCE FACT]** **FastWeights dependency:** `BITLSTM` reads `stage1[22]` = `MlAppend o[0]` = `layers_[1].Inputs()[22]` (`FwSetStage1` stretched `fw_slot_output`). Does NOT mutate FastWeights state.
- **[SOURCE FACT]** **Update Ordering & Dimensions:** BITLSTM runs strictly AFTER `Predictor::Predict()` completes `mixer_0_`, `mixer_1_`, `final_mix`, `SSE`, `MlAppend()`, and `SemAppend()` and strictly BEFORE `Predictor::Perceive(bit)`. It adds ZERO dimensions to `layers_[0]` or `layers_[1]` and does NOT alter `GetNumModels()`, `AddMixers()`, `FwSetInput()`, `FwPerceive()`, or `Tf1Engine::Step()`.
- **[SOURCE FACT]** **No-op When Flag Disabled:** With a dedicated `NEURAL_BITLSTM` guard (default `0`), `R0b`, `R1`, and `R2` compile to identical behavior (`Enabled()=false`, `AuxOff()=true`).

---

## 10. Encoder/Decoder Synchronization

| Potential Synchronization Factor | Classification | Source Evidence & Reasoning |
|---|---|---|
| Registration order (`SetAux`, `SetTf`, `SetZone`, `Init`) | **Proven safe from source inspection** | `encoder.cpp:11-16` and `decoder.cpp:7-12` register identical pointers/widths before bit 0. |
| Guard conditions on `Adjust()` and `Observe()` | **Proven safe from source inspection** | `encoder.cpp:42-48, 63-67` and `decoder.cpp:41-47, 64-68` evaluate identical `bit_head` flags and `!ChrForced() && !AdepthSkipped()`. `Observe(bit)` runs on the already-coded/decoded `bit` identically before `Perceive(bit)`. |
| Deterministic `hidP` projection matrix | **Proven safe from source inspection** | Seeded with fixed constant `0x4849445052ULL` via internal `Rng` splitmix64 (`bit_head.cpp:298-312, 554`), zero dependence on libc `rand()` or ASLR pointers. |
| Deterministic FP/AVX2 execution | **Proven safe from source inspection** (runtime decode verify mandatory) | `bit_head.cpp` compiled with `-ffp-model=precise -ffp-contract=off`, NO `-flto`, `noinline` entry points, fixed-order `DotPadded` horizontal reduction, fixed-polynomial `Exp8/Sigmoid8/Tanh8`. |
| Lookahead / information leakage | **Proven safe from source inspection** | `aux_hid` and `tf_path` come from prior completed bytes; `m1raw`, `stage1`, `t`, `bpos`, `prev_bit` depend only on previously decoded bits. |
| `n_stage1 == 39` check (`s.i == 0`) | **Proven safe from source inspection** | `Predictor::Predict()` (`623-627`) sets `bitl_n_stage1_ = 22 -> +13 = 35 -> +4 = 39`. |
| Slot `1` direct initialization (`s.slot = 1`) | **Proven safe from source inspection** (`R3` runtime roundtrip test required) | `LoadBlob` overwrites all arrays deterministically; `Init()` sets `prev_bit=0.5f, hid_byte=~0ULL`; `h=c=0`. Exact `100KB/1MB/10MB` encode=decode verification remains **Potential risk requiring runtime verification**. |
| Unreclaimed heap via missing `Shutdown()` | **Proven safe from source inspection** | CLI invokes one `Compress` or `Decompress` per process; process exit reclaims `73,568` B. |

---

## 11. Resource and Runtime Assessment

### 11.1 Exact Source-Derived Static & Heap Memory
- **Static `.rodata` (`src/bit_head_weights.h`):**
  - `kBlobW[49158]`: `49,158` B
  - Slot tables (`kSlotOff[3]=12`, `kSlotH[3]=3`, `kSlotCols[3][11]=33`, `kBlobTafelN[3]=12`): `60` B
  - **Total static weight data:** **`49,218` B (`48.06 KiB`)**
- **Dynamic Heap (`Head::Build()` `std::calloc`, `C=32`, `inw=88`, `nhid=32`, `aux_n_hid=192`, `kSdCap=256`):**
  - `hidP` (`32x192`): `6,144` floats = `24,576` B
  - `hidC` (`32`): `32` floats = `128` B
  - `win` (`32x88`): `2,816` floats = `11,264` B
  - `wih` (`128x32`) + `whh` (`128x32`): `8,192` floats = `32,768` B
  - `bin` (`32`) + `bg` (`128`) + `wout` (`32`): `192` floats = `768` B
  - State & scratch (`h,c,hprev,cprev`=`128`, `x`=`88`, `z,sg,a,gi,gf,gg,go,tc`=`256`, `pre,dpre`=`256`, `da`=`32`, `sd_ring`=`256`): `1,016` floats = `4,064` B
  - `m1*`, `m2*`, `bx..wsc`: **`0` B** (not allocated when `frozen = 1`)
  - **Total dynamic heap allocation:** **`18,392` floats = `73,568` B (`71.84 KiB`)**
  - **Estimated RSS delta over Stage 2 `R2` (`~5.414 GiB` on `10MB`):** `< 0.2 MiB` (trivial relative to the `8.0 GiB` ceiling; `[ENGINEERING INTERPRETATION]`, `[RUNTIME VERIFICATION REQUIRED]`).

### 11.2 Per-Bit & Per-Byte Computational Cost
- **Per-bit dense MACs (`Head::Forward()`):**
  - Input layer (`win * x`): `32 * 88 = 2,816` MACs
  - LSTM gates (`wih * a + whh * hprev`): `128 * (32 + 32) = 8,192` MACs
  - Output head (`wout * h`): `32` MACs
  - Total dense Forward: **`11,040` MACs/bit (`22,080` FLOPs/bit)** + `5 * 32 = 160` vectorized `Sigmoid8`/`Tanh8` evaluations + `2` scalar `log`/`exp` calls in `Adjust()`.
- **Amortized Hidden Projection (`hidP * aux_hid` every 8 coded bits):** `32 * 192 / 8 = 768` MACs/bit.
- **Combined linear cost:** **`11,808` MACs/bit** = **`94,464` MACs per 8-bit byte** (when neither `ChrForced()` nor `AdepthSkipped()` skips the bit). `[ENGINEERING INTERPRETATION]`: Compared with TF1 inference (~5–6M MACs/byte), BITLSTM adds **~2%** arithmetic overhead, though wall-time impact with `-ffp-model=precise` and instruction-cache behavior requires empirical timing (`[RUNTIME VERIFICATION REQUIRED]`).

---

## 12. Disabled-State and Activation-Boundary Analysis

| Component | Current Stage 2 (`R2`) Status | Mechanism Controlling State | Stage 3 (`R3`) Desired State |
|---|---|---|---|
| `bit_head` (`Enabled`/`AuxOff`) | **DISABLED** | `src/bit_head.h:112-119` sets `Enabled()=false`, `AuxOff()=true` under `NEURAL_HARNESS=1` | **ENABLED** via `NEURAL_BITLSTM=1` (preserving `AuxOff() = vocab_frozen::g_aux`, so `false` at vocab `208`) |
| `bit_head` Slot Selection | Stuck at **Slot 0** if naively enabled | `bit_head.cpp:437, 962-969` starts at `slot=0`, waits for `ctx.zone == 3` | **Slot 1 Direct** (`s.slot = 1` under `NEURAL_BITLSTM`) |
| `TF1` (`Tf1Engine`, `Tf1Slot`) | **ENABLED** | `NEURAL_TF1_ONLY=1`, `CMIX_NEURAL_VOCAB=208` | **ENABLED** (unchanged) |
| `FastWeights` (`fw_slot_`) | **ENABLED** | `NEURAL_FASTWEIGHTS=1` | **ENABLED** (unchanged) |
| `SEMCACHE` (`SemByteStart`, `SemCorrect`, `SemLearn`) | **DISABLED** | `#if NEURAL_HARNESS` early returns in `predictor.cpp:859, 1402, 1414` (note `SemAppend` stays on for zero-padded 39-col layout) | **DISABLED** (unchanged) |
| `CoderGate` (`tf_gate::ctx`) | **DISABLED (`kZoneNone`)** | `#if NEURAL_TF1_ONLY` stubs in `src/tf1/tf1_gate.cpp:48, 72, 221` (`ctx={0,0,0}`) | **DISABLED** (unchanged) |
| `CoderPrompt`, `CoderZ3`, `enwik9` automata | **DISABLED** | `AUX_BUILD=1` (`MetablockInert() == true`) and Stage 2 `NEURAL_TF1_ONLY` stubs | **DISABLED** (unchanged) |

---

## 13. Minimal Stage 3 Activation Design

Activating `BITLSTM32` (`cmix_neural_r3`) without altering `R0b`/`R1`/`R2` semantics requires changes to **4 files only** (no edits to `predictor.cpp`, `encoder.cpp`, `decoder.cpp`, or `bit_head_weights.h`):

1. **`src/transformer.h`**: Define default `#ifndef NEURAL_BITLSTM #define NEURAL_BITLSTM 0 #endif`; add build guard `#if NEURAL_BITLSTM && (!NEURAL_HARNESS || !NEURAL_TF1_ONLY || !NEURAL_FASTWEIGHTS) #error ... #endif`.
2. **`src/bit_head.h`**: Add `#ifndef NEURAL_BITLSTM #define NEURAL_BITLSTM 0 #endif`. Gate suppression on `#if NEURAL_HARNESS && !NEURAL_BITLSTM` so `NEURAL_BITLSTM=0` keeps `R0b/R1/R2` identical (`Enabled()=false, AuxOff()=true`), while `NEURAL_BITLSTM=1` restores `Enabled()=true` and `AuxOff() = vocab_frozen::g_aux`.
3. **`src/bit_head.cpp`**:
   - In `Init()` (`912-920`) before `s.Build()`: under `#if NEURAL_BITLSTM`, set `s.slot = 1;` (or set cleanly before `LoadBlob()` in `Build()`).
   - In `Build()` (`602`): change `if (SlotHas(0)) LoadBlob();` to `if (SlotHas(slot)) LoadBlob();` so Slot 1 (`kSlotOff[1]=2561`, `kSlotH[1]=32`, `82` active columns) is unpacked cleanly.
   - Guard `Adjust()` slot-0 logic (`962-964`) with `#if !NEURAL_BITLSTM` (redundant when `s.slot == 1`, explicit clarity). Note: Slot `1 -> 2` check (`ctx.pages >= 143227`) stays safely false because `ctx.pages == 0`.
4. **`makefile`**: Add `cmix_neural_r3` target (mirroring `cmix_neural_r2` plus `-DNEURAL_BITLSTM=1` on all `CPPFLAGS_*`, `TF1_CXXFLAGS`, and `BITL_CXXFLAGS`, linked with `-flto`, while `bit_head.cpp` itself remains compiled by `BITL_CXXFLAGS` without `-flto`).

---

## 14. Risks and Unresolved Questions

1. **Zeroed SEMCACHE Feature Distribution Mismatch (`[HYPOTHESIS]`, `[RUNTIME VERIFICATION REQUIRED]`):** Slot 1 weights expect SEMCACHE cols `x[33..36]` (`kSlotCols[1]` bits `33..36 = 1`). Supplying constant `0.0f` is structurally valid, but whether offline-trained `win`/`bin` weights remain calibrated (net bpb gain vs degradation) must be measured empirically on `100KB -> 1MB -> 10MB`.
2. **Cold Prefix Warmup vs `enwik9` Slot 0 Transition (`[ENGINEERING INTERPRETATION]`, `[RUNTIME VERIFICATION REQUIRED]`):** Downstream models (`FXCM`, `PPMD`, `mixer_0_`, `mixer_1_`) start cold at bit 0 of `enwik8` prefixes instead of post-metablock state.
3. **`hidC` Phase Drift Under Skipped Bits (`[ENGINEERING INTERPRETATION]`):** Skipping `ChrForced()` or `AdepthSkipped()` bits desynchronizes `(s.i >> 3)` from physical byte boundaries. Parity is guaranteed, but compression effect on high-skip segments is unmeasured.
4. **Compiler & Linker Verification (`[RUNTIME VERIFICATION REQUIRED]`):** Verify `cmix_neural_r3` builds cleanly alongside untouched `cmix_neural_r2`, produces byte-identical `R2` when `NEURAL_BITLSTM=0`, and achieves exact encode=decode lossless parity across `100KB`, `1MB`, and `10MB`.

---

## 15. Final Engineering Verdict

**`GO — STAGE 3 IMPLEMENTATION DESIGN READY`**

Justification: Every source path, input dimension (`82` active features padded to `88`), numeric representation (`fp32` unpacked from BF16 blob), recurrent state transition, downstream `floor_stage::Mid` integration, and Stage 2 suppression boundary has been reconstructed verbatim from pinned source code. The critical `slot = 0` trap under `kZoneNone` has a minimal, surgical 4-file fix (`NEURAL_BITLSTM=1` initializing `s.slot = 1`), introduces zero mutations to `R2` when disabled, maintains strict encoder/decoder causality and FP determinism, and requires only `~48 KiB` static weights and `~72 KiB` heap memory. Stage 3 implementation (`R2` vs `R3` comparative build & controlled runtime validation) is safe to authorize as the next bounded task.

---

## 16. Source Evidence Appendix

- `src/bit_head.h:58-63, 82-102, 109-121` (`static_assert` invariants, `NEURAL_HARNESS` suppression in Stage 2)
- `src/bit_head.cpp:4-7, 67-97, 111-148, 298-313, 320-488, 525-689, 912-1104` (`Exp8`, `DotPadded`, `Head`, `Build`, `LoadBlob`, `NextSlot`, `Forward`, `Init`, `Adjust`, `Observe`)
- `src/bit_head_weights.h:1-20, 3094-3099` (`kBlobW[49158]`, `kBlobN=24579`, `kSlotOff`, `kSlotH`, `kSlotCols`, `kBlobTafelN`)
- `src/coder/encoder.cpp:3-16, 34-75` & `src/coder/decoder.cpp:3-16, 29-77` (identical BITLSTM registration and per-bit call sites)
- `src/predictor.cpp:170-230, 275-289, 410-427, 586-668, 858-864, 1401-1415, 1483-1490, 1621-1643, 1685-1800` (`AddMixers`, `MlAppend`, `SemSetStage1`, `SemAppend`, `Predict`, `Perceive`, `ObserveKnownBit`)
- `src/floor_stage.h:180-269` (`kFMax=0`, `Stage::P32`, `Stage::Update`)
- `src/tf1/tf1_engine.cpp:447-600` & `src/tf1/opt/model_opt.cpp:857-863, 1235-1245` (`LastHidden`, `begin_article`, `xn`)
- `src/tf1/tf1_gate.h:35` & `src/tf1/tf1_gate.cpp:48, 72, 221` (`kZoneNone` Stage 2 stubs)
- `makefile:29, 118-119, 169-223` (`BITL_CXXFLAGS`, `cmix_neural_r2`, no `-flto` on `bit_head.o`)
