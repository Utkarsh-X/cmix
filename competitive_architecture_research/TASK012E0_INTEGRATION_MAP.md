# TASK012E0 — BITLSTM (`BITLSTM32`) STAGE 3 INTEGRATION MAP

**Target Configuration:** `R3` (`TF1=ON`, `FastWeights=ON`, `BITLSTM=ON`, `SEMCACHE=OFF`, `Gate=kZoneNone`, `Prompt=OFF`, `Z3=OFF`, `enwik9 automata=OFF`, `CMIX_NEURAL_VOCAB=208`)  
**Control Baseline:** Stage 2 `R2` (`/root/cmix-neif-2.0-neural-stage2/cmix_neural_r2`)

---

## 1. Relevant Files and Functions

| Subsystem | File | Functions / Symbols |
|---|---|---|
| BITLSTM Interface & Guard | `src/bit_head.h` | `Enabled()`, `AuxOff()`, `MetaOff()`, `Init()`, `SetAux()`, `SetTf()`, `SetZone()`, `Adjust()`, `Observe()` |
| BITLSTM Core & Slot Logic | `src/bit_head.cpp` | `Head`, `g_head`, `Init()`, `Head::Build()`, `Head::LoadBlob()`, `Head::Forward()`, `Adjust()`, `Observe()` |
| BITLSTM Blob Weights | `src/bit_head_weights.h` | `kBlobW[49158]`, `kSlotOff[3]`, `kSlotH[3]`, `kSlotCols[3][11]`, `kBlobTafelN[3]` |
| Feature Staging | `src/predictor.cpp`, `src/predictor.h` | `AddMixers()`, `MlAppend()`, `SemAppend()`, `FwSetStage1()`, `SemSetStage1()`, `Predict()`, `Perceive()` |
| Coder Lockstep Hooks | `src/coder/encoder.cpp`, `src/coder/decoder.cpp` | `Encoder::Encoder/Encode`, `Decoder::Decoder/Decode` |
| Interval Finalization | `src/floor_stage.h` | `floor_stage::Stage::P32()`, `Stage::Update()`, `floor_stage::Mid()` |
| Gate Stub (Unchanged) | `src/tf1/tf1_gate.cpp`, `src/tf1/tf1_gate.h` | `tf_gate::ctx` (`{0, 0, 0}`) |
| Build & Flags | `makefile`, `src/transformer.h` | `BITL_CXXFLAGS`, `cmix_neural_r2`, new `cmix_neural_r3`, `NEURAL_BITLSTM` |

---

## 2. End-to-End Execution Path (Per Stream Byte)

1. **Initialization (once per process before bit 0):**
   - `Predictor::AddMixers()` (`src/predictor.cpp:174-200`) sets `bitl_hid_ = tf1_engine_->LastHidden()` (`192` floats), `bitl_n_hid_ = 192`, `bitl_n_tf_ = 4`, `bitl_zone_ = &tf_gate::ctx.zone`.
   - `Encoder::Encoder` / `Decoder::Decoder` (`encoder.cpp:11-16`, `decoder.cpp:7-12`) calls `SetAux`, `SetTf`, `SetZone`, `bit_head::Init()`.
   - **Stage 3 Action:** With `s.slot = 1`, `Head::Build()` allocates `73,568` B heap, generates deterministic `hidP[32x192]` (`"HIDPR"`), and `LoadBlob()` unpacks Slot 1 (`kSlotOff[1] = 2561`, `C = 32`, `11,009` BF16 -> `fp32` weights).
2. **Per Coded Bit (`Encode` / `Decode` when `!ChrForced()`):**
   - `Predictor::Predict()` computes `mixer_0_[0..19]`, `aux_fxcm_input` (`[20]`), `tf1_slot` (`[21]`), `FwSetStage1()` (`[22]`), `SemSetStage1()` (`[23]`), `m1raw = MxsBayMix(...)`; calls `MlAppend()` (`22 -> 35`) and `SemAppend()` (`35 -> 39`), returning `p` (after `SSE`, `final_mix::SseMix`, `ISBN`, `cvz`, `id_exclude::Hard`, or `byte_mixer_override`).
   - `p16 = Discretize(p)`.
   - If `!AdepthSkipped()`: `p16 = bit_head::Adjust(p16, bitl_stage1_, 39, bitl_m1raw_, bitl_override_)` and `bb_bitl = override ? 0 : 1`.
   - `p32 = floor_.P32(p16, ...)` -> `q << 16` verbatim (`kFMax = 0`, `!AdepthSkipped()`).
   - `p32 = p_->SemCorrect(p32)` -> returns `p32` verbatim (`NEURAL_HARNESS=1`).
   - `xmid = floor_stage::Mid(x1_, x2_, p32)` -> arithmetic coder encodes/decodes `bit`.
   - `floor_.Update(bit)` -> `SemLearn(bit)` (no-op) -> if `!AdepthSkipped()`: `bit_head::Observe(bit)` -> `Predictor::Perceive(bit)`.
3. **Byte Completion (`bit == LSB` in `Perceive` + `AfterStreamByte`):**
   - `Perceive()` updates all classical models, runs `tf1_engine_->Step()` (updating `impl_->xn[192]` and `tf1_slot_`), updates `fw_slot_`, and updates `MlPath`.
   - Injected / known bytes (`ObserveKnownBit`, `Pretrain`) call `Predict(); Perceive();` directly and **never** enter `Adjust()` or `Observe()`.

---

## 3. Input Construction (`Adjust()`, 82 Active Floats Padded to 88)

- `x[0..18]`: `mixer_0_[1..19]` stretched logits (`stage1[1..19]`; `stage1[0]` skipped)
- `x[19]`: `aux_fxcm_input` (`stage1[20]`)
- `x[20]`: `tf1_slot` stretched output (`stage1[21]`)
- `x[21]`: `FwSetStage1` stretched `fw_slot_output` (`stage1[22]` via `MlAppend o[0]`)
- `x[22..27]`: `tf_path::st.ps` 6-hot (`stage1[24..29]`; `stage1[23]` `bpos` skipped)
- `x[28..31]`: `tf_path::st.conf` 4-hot (`stage1[30..33]`)
- `x[32]`: `tf_path::st.d` bipolar (`stage1[34]`)
- `x[33..36]`: `SemAppend` 4 columns (`stage1[35..38]`) -> **`0.0f`** when SEMCACHE disabled
- `x[37]`: `bitl_m1raw_` (`end_z_`)
- `x[38..40]`: `t / 12.203f`, `(t / 12.203f)^2`, `Sgn(t)` where `t = log((base_p/65536)/(1-base_p/65536))`
- `x[41..48]`: 8-hot bit position (`0..7`) from `stage1[23]`
- `x[49]`: `s.prev_bit` (`0.5f` initially, else previous coded bit)
- `x[50..81]`: `hidC[0..31]` (`hidP * aux_hid`, refreshed when `(s.i >> 3) != s.hid_byte`)
- `x[82..87]`: `0.0f` padding

---

## 4. State Update & Article-Boundary Behavior

- **Online State Updates (`frozen = 1`):** No weight updates, no optimizer state, no TBPTT buffers. Only recurrent state (`h`, `c` reset every `nbuf == 0` modulo `1024` coded bits; `hprev`, `cprev`, `prev_bit`, `s.i`, `nbuf`, `hid_byte`/`hidC`) updates deterministically.
- **Article Boundaries (`begin_article()`):** `bit_head` has NO article-boundary reset (`h, c` carry across articles until `nbuf == 0`). Note `TransformerOpt::begin_article()` resets TF1 KV/KDA/`t=0` without zeroing `xn[192]`, so article byte 0 passes prior article's final `xn` to `hidC` identically on Encoder and Decoder.

---

## 5. Required Stage 3 Activation Map (`R2` Preserved When `NEURAL_BITLSTM=0`)

| File | Current Suppression Mechanism | Required Change | Expected Behavior | Risk |
|---|---|---|---|---|
| `src/transformer.h` | No `NEURAL_BITLSTM` macro | Add `#ifndef NEURAL_BITLSTM #define NEURAL_BITLSTM 0 #endif` and dependency guard requiring `NEURAL_FASTWEIGHTS=1`, `NEURAL_TF1_ONLY=1`, `NEURAL_HARNESS=1` | Clean compile-time separation of `R2` vs `R3` | Low |
| `src/bit_head.h` | `#if NEURAL_HARNESS` forces `Enabled()=false`, `AuxOff()=true` | Change guard to `#if NEURAL_HARNESS && !NEURAL_BITLSTM` | `R2` (`NEURAL_BITLSTM=0`) unchanged; `R3` (`NEURAL_BITLSTM=1`) sets `Enabled()=true`, `AuxOff()=vocab_frozen::g_aux` (`false` at `208`) | Low |
| `src/bit_head.cpp` | Starts at `slot=0` (`16` cells), waits for `ctx.zone == 3`; `Build()` checks `SlotHas(0)` | Under `#if NEURAL_BITLSTM`: initialize `s.slot = 1` before `s.Build()` in `Init()`, use `SlotHas(slot)` in `Build()`, and guard `slot == 0` zone switch in `Adjust()` | Loads Slot 1 (`C=32`, all `82` inputs) immediately; stays on Slot 1 (`ctx.pages == 0`) | Medium (SEMCACHE zeros vs pretrained Slot 1 weights: empirical test required) |
| `makefile` | Only defines `cmix_neural_r0b/r1/r2` (`NEURAL_BITLSTM` absent) | Add `cmix_neural_r3` passing `-DAUX_BUILD=1 -DNEURAL_HARNESS=1 -DNEURAL_TF1_ONLY=1 -DNEURAL_FASTWEIGHTS=1 -DNEURAL_BITLSTM=1` to `CPPFLAGS_*`, `TF1_CXXFLAGS`, `BITL_CXXFLAGS` (keep `bit_head.cpp` compiled without `-flto`) | Builds `cmix_neural_r3` without altering `cmix_neural_r2` | Low |
| `src/predictor.cpp` | Already provides `bitl_*`, `MlAppend()`, `SemAppend()` (`39` cols) | **None** | `bitl_n_stage1_ == 39` (`x[33..36] == 0.0f` when SEMCACHE off) | Low |
| `src/coder/encoder.cpp`, `decoder.cpp` | Already guarded by `bit_head::Enabled() && !AuxOff() && !MetaOff() && !AdepthSkipped()` | **None** | Identical lockstep `Adjust`/`Observe` calls once `Enabled()==true` | Low |

---

## 6. Components Remaining Strictly OFF in Stage 3 (`R3`)

- **SEMCACHE:** `SemByteStart`, `SemCorrect`, `SemLearn` stay gated off under `#if NEURAL_HARNESS`.
- **CoderGate:** `tf_gate::ctx = {0, 0, 0}` (`kZoneNone`) unchanged under `NEURAL_TF1_ONLY=1`.
- **CoderPrompt & CoderZ3:** Disabled under `NEURAL_TF1_ONLY=1`.
- **`enwik9` metadata automata & `Metablock`:** Disabled via `-DAUX_BUILD=1` (`MetablockInert() == true`).
- **208-Token Vocabulary:** Fixed via `CMIX_NEURAL_VOCAB=208` (`vocab_frozen::g_aux == false`).
