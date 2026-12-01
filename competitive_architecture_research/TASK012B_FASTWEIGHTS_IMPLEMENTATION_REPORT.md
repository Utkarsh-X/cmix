# TASK 012B — FastWeights Activation Implementation Report

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task Order:** `TASK ORDER 012B — FastWeights Activation Implementation (Stage 2 / R2)`  
**Research Foundation:** `TASK012A_FASTWEIGHTS_SOURCE_AUDIT_AND_EXPERIMENTAL_DESIGN.md`  
**Final Verdict:** **`PASS`**

---

## 1. Executive Summary

Stage 2 (`R2`) has been implemented cleanly in isolated workspace `/root/cmix-neif-2.0-neural-stage2/` atop the immutable Stage 1 (`R1`) baseline. Introducing an orthogonal compile-time switch (`NEURAL_FASTWEIGHTS`, defaulting to `0` and enforced at compile time to require `NEURAL_TF1_ONLY=1`), the incremental Stage-2 patch ([neural_fastweights.patch](file:///E:/compress/competitive_architecture_research/neural_fastweights.patch), `161` lines across `5` files) adds the `cmix_neural_r2` target and restores the full coupled FastWeights inference-and-online-learning loop while leaving `BITLSTM`, `SEMCACHE`, and all `enwik9`-specific `CoderGate`, `CoderPrompt`, `CoderZ3`, `rule_view`, `redirect_table`, `alias_table`, and metadata preprocessing paths disabled.

Sequential clean builds produced:
- `cmix_neural_r0b`: `480,248` B, SHA-256 `5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe` (**bit-identical** to Stage 0/Stage 1 `R0b`).
- `cmix_neural_r1`: `433,080` B, SHA-256 `aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8` (**bit-identical** to Stage 1 `R1`).
- `cmix_neural_r2`: `444,344` B, SHA-256 `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` (distinct `R2` binary linking `fw_update`, `fw_head`, `fw_apply`, `fw_col_step`, `FwRow`, and `FwSetRow`).

In strict compliance with Task Order 012B, **no compression or decompression experiments were executed**.

---

## 2. Stage 2 Workspace Identity

- **Workspace Path:** `/root/cmix-neif-2.0-neural-stage2/`
- **Parent Baseline Cloned From:** `/root/cmix-neif-2.0-neural-stage1/` (preserving all Stage 0 + Stage 1 changes, `dictionary`, and `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5`, excluding Stage 1 binaries/artifacts).
- **Initial Tracked Source-Tree Hash (`607` tracked files):** `e1cd334d845268277b710fe381fe537623de356e9e2573504861e3957f88abc7` (exact match to Stage 1).
- **Final Tracked Source-Tree Hash (`607` tracked files):** `8030feb32fe910d1b49dcab67590d7f644564750dd4ef593d6a29775ab050a04`.

---

## 3. Exact Source Files Changed Incrementally from Stage 1

Only `5` files differ between Stage 1 and Stage 2 (`neural_fastweights.patch`, `161` lines, SHA-256 `dc581b1104a3e7dc00ff596bfc2e15fa0636d5f8ccbfcc0245a5b41b7c4a2c22`):

1. `makefile` (SHA-256 `047fcb26ea4d4cb6b9bb2b5f426b46bd89bd714d6d16218388bcc740dd106014`)
2. `src/transformer.h` (SHA-256 `6ca0da1c1b43fe5b75925ddb9a966db2dec7502383b46287cc0a7603c92d0234`)
3. `src/tf1/tf1_engine.cpp` (SHA-256 `42bb5c76e2144527b7d21cd43c5ec71405b87061ae1882c9107d91fe5abc2ec7`)
4. `src/tf1/opt/model_opt.cpp` (SHA-256 `6fd905f995d1fe8d814ae19d94859d5bab7113969a481787308907e969818d1c`)
5. `src/predictor.cpp` (SHA-256 `90b3ff9798dba3d3a31831d8737f69962d3ca45bb13733adeb4ad246a0fa2405`)

Stage-1 files suppressing Gate (`src/tf1/tf1_gate.cpp`), Prompt (`src/tf1/tf1_prompt.h`, `src/tf1/tf1_prompt.cpp`), Z3 (`src/tf1/tf1_z3.cpp`), BITLSTM (`src/bit_head.h`, `src/coder/encoder.cpp`, `src/coder/decoder.cpp`), console output (`src/console_progress.h`), and runner vocab/metablock controls (`src/runner.cpp`) remain **100% unmodified** from Stage 1.

---

## 4. Exact Compile-Time Configuration

| Target | `AUX_BUILD` | `NEURAL_HARNESS` | `NEURAL_TF1_ONLY` | `NEURAL_FASTWEIGHTS` | Intended Mode |
|---|---:|---:|---:|---:|---|
| `cmix_neural_r0b` | `1` | `1` | `0` | `0` | Classical 208-vocab control (`TF1` off, `FW` off) |
| `cmix_neural_r1` | `1` | `1` | `1` | `0` | Stage 1 TF1-only (`TF1` on, `FW` off) |
| `cmix_neural_r2` | `1` | `1` | `1` | `1` | **Stage 2 R2 (`TF1` on, `FW` on)** |

Compile-time enforcement:
- Both `src/transformer.h` and `src/tf1/opt/model_opt.cpp` default `NEURAL_FASTWEIGHTS` to `0` if undefined and enforce:
  ```cpp
  #if NEURAL_FASTWEIGHTS && !NEURAL_TF1_ONLY
  #error "NEURAL_FASTWEIGHTS=1 requires NEURAL_TF1_ONLY=1"
  #endif
  ```
- Directly verified via `-fsyntax-only` compilation with `-DNEURAL_HARNESS=1 -DNEURAL_TF1_ONLY=0 -DNEURAL_FASTWEIGHTS=1`: both translation units aborted compilation cleanly with exit code `1` (`#error: "NEURAL_FASTWEIGHTS=1 requires NEURAL_TF1_ONLY=1"`).
- No runtime environment-variable toggle was added for FastWeights activation. All optimization (`-O3`/`-Os`/`-Oz`), LTO (`-flto` on `fast` and `LFLAGS`), architecture (`-march=x86-64-v3 -mtune=znver2`), strict-FP (`-ffp-model=precise -ffp-contract=off` on `TF1_CXXFLAGS`, `MXSDET_CXXFLAGS`, `BITL_CXXFLAGS`, `ADEPTHDET_CXXFLAGS`, `DETNUM_CXXFLAGS`, `MXPDET_CXXFLAGS`, `WORDLBL_CXXFLAGS`), and no-stale-PGO policies were preserved identically across `R0b`, `R1`, and `R2`.

---

## 5. Detailed Description of the Seven Restored FastWeights Areas

Using `COND = (!defined(NEURAL_TF1_ONLY) || !NEURAL_TF1_ONLY || (defined(NEURAL_FASTWEIGHTS) && NEURAL_FASTWEIGHTS))` (equivalently suppressing only when `NEURAL_TF1_ONLY && !NEURAL_FASTWEIGHTS`):

1. **`src/tf1/tf1_engine.cpp` (`Step()` byte-boundary update):** Restored `if (s.fw_have && s.fw_live && s.opt) { s.opt->fw_update((uint8_t)token); }` at the start of each stream byte step when `NEURAL_FASTWEIGHTS=1`.
2. **`src/tf1/tf1_engine.cpp` (`FwRow()`):** Removed the Stage-1 override (`s.fw_live = false`, `s.fw_row = s.probs`) when `NEURAL_FASTWEIGHTS=1`, restoring upstream `RowToHalves(s.opt->fw_probs(), ...)` + `RowToFloats(...)` + `RowFloor(..., 1e-6f)` + `s.fw_live = true` on TF1 read rows (`s.probs_from_tf && s.opt`), and `s.fw_row = s.probs` + `s.fw_live = false` otherwise.
3. **`src/tf1/opt/model_opt.cpp` (`TransformerOptImpl` constructor):** Restored `fw_gel = true` alongside the zero-filled `spool` allocation of `fw_dW` and `fw_pt[b][j] = -1`.
4. **`src/tf1/opt/model_opt.cpp` (`fw_update()`):** Removed Stage 1's early no-op return when `NEURAL_FASTWEIGHTS=1`, restoring the full lazy-ring flush (`u >= FWR` via `fw_col_step`), softcap+cross-entropy backprop (`U^T dl`), RMSNorm projection `gx`, EMA variance `fw_v` (`fb = 0.999`), periodic `FW_MSD=16` RMS update `fw_sq`/`fw_msd`, NLMS step schedule $\kappa_t$, and lazy column queue (`fw_pt`/`fw_pc`).
5. **`src/tf1/opt/model_opt.cpp` (`step()` `fw_gel` lifecycle):** Inside `step()`, `zb_run()` continues to set `fw_gel = false` for any unread/queued `ZRow` batch so `fw_apply()` never captures activations on unread rows (`zb_layers` skips `fw_apply` when `!fw_gel`). Immediately after `zb_run()`, for a read step (`gelesen == true`), Stage 2 sets `fw_gel = true` when `NEURAL_FASTWEIGHTS=1` so `mlp_block()` executes `fw_apply(l - (NL - FWK), r->nnz, mm.down_s_act)` strictly for `l in 12..15` on read steps only.
6. **`src/tf1/opt/model_opt.cpp` (`step()` `fw_head()` call):** Restored `fw_head()` immediately after `std::memcpy(probs_out, probs208, sizeof(float) * V);`, evaluating `fw_x2 = x + fw_dx` through RMSNorm, `M.unembed`, `head_softcap_softmax` (storing `15 tanh(l/15)` in `fw_logits` for `fw_update`), and `head_plm_softcap_softmax` -> `fw_probs208`.
7. **`src/predictor.cpp` (`Perceive()` byte-boundary dispatch):** Restored `FwSetRow()` in the live `!GateMasked()` branch and `FwSetNeutral()` in the masked/alias branch under `NEURAL_FASTWEIGHTS=1`, while retaining `FwSetOff()` in the `else` (`!Active()`) branch.

All FastWeights mathematical formulas, constants (`FWK=4`, `FW_TOPK=32`, `FWR=64`, `FW_MSD=16`, `fb=999000.0e-6f`, $\kappa_t$ schedule, floor `1e-6f`), and pre-trained tensors (`M.unembed_f32`, `M.plm_w`) are untouched.

---

## 6. Initialization and State-Lifecycle Verification

- **Initialization (`Predictor::AddMixers` -> `Tf1Engine` -> `TransformerOptImpl`):**
  - `OptModel::load()` loads `M.unembed`, `M.plm_w`, and `M.unembed_f32`.
  - `spool.alloc(kda_sz + kv_sz + fw_sz)` allocates and zeroes `fw_dW` (`3,145,728` B = `3.00` MiB); `MapNull` zeroes `TransformerOptImpl` arrays (`fw_v`, `fw_sq`, `fw_sh`, `fw_gxr`, `fw_dx`, `fw_x2`, `fw_xn`, `fw_logits`, `fw_probs208`, `fw_t = 0`, `fw_u = 0`). `fw_pt[b][j]` initializes to `-1` and `fw_gel` initializes to `true`.
  - `Tf1Engine::Impl` initializes `fw_have = false`, `fw_live = false`, `fw_row = 1.0f`, `fw_half = 0`; `Predictor` initializes `fw_slot_.emplace(vocab_)` and `fw_slot_output = 0.0f`.
- **Byte 0:** `fw_have && fw_live` is `false` -> no `fw_update()`. `Feed(token_0, ..., gelesen=true)` runs `fw_apply` (`fw_dW == 0` -> `fw_dx == 0`) and `fw_head()` -> `fw_probs208`, sets `fw_have = true`. `FwSetRow()` sees `probs_from_tf == true`, hands `fw_probs()` to `fw_slot_`, and sets `fw_live = true`.
- **Steady-State Bytes:** `fw_update(token)` runs with target `token` for the prior read step, then `Feed()` updates `fw_dW`/`fw_dx` via `fw_apply` + `fw_head()` for the next byte.

---

## 7. Byte-Boundary Update-Order Verification

In `Predictor::Perceive(bit)` (`bit_context_ >= 128`):
1. All bits `0..7` of the current byte have already been coded/decoded cleanly by `Encoder::Encode()` / `Decoder::Decode()` and `manager_.UpdateContexts(bit)` holds the complete byte.
2. `Tf1Engine::Step(byte_model_->BytePredict(), manager_.bit_context_)` converts `byte -> token`.
3. `fw_update((uint8_t)token)` runs **only** for `s.fw_have && s.fw_live` (the prediction made on the **previous** read byte), strictly **after** `token` has been fully observed, and **before** `s.Feed(token, ...)` advances the transformer forward for the next byte.
4. No future-byte information can leak into FastWeights predictions.

---

## 8. Article-Boundary Persistence Verification

In `src/tf1/tf1_engine.cpp` (`523–574`) and `src/tf1/opt/model_opt.cpp` (`524–532`):
- On a genuine WRT `kAnker` boundary (`at_separator == true`, `redir_merge == false`, `doc_break == true`, `last_of_piece == true`), `Step()` executes:
  1. **Preceding target update:** `fw_update((uint8_t)token)` consumes the completed separator byte `0x08` as the target of the preceding read step, then resets `s.fw_have = false; s.fw_live = false;`.
  2. **Article reset (`last_of_piece` branch):** Sets `s.probs` to PPMd prior, `s.probs_from_tf = false`, `s.article_tokens = 0`, `s.NewDocument()`, and calls `s.opt->begin_article()`.
  3. **Zero FastWeights reset:** `TransformerOptImpl::begin()` flushes `zb_run()` (`fw_gel = false`), resets `kst[0..NKIMI-1]` (`kda_layer_reset`), and resets `t = 0` and `rope_off`. It does **not** touch `fw_dW`, `fw_v`, `fw_sq`, `fw_sh`, `fw_pt`, `fw_pc`, `fw_gxr`, `fw_t`, or `fw_u`. All online adapter weights and NLMS schedule persist across article boundaries.
  4. **Safe post-boundary transition:** After `Step()` returns on the `doc_break` byte, `Predictor::Perceive()` calls `FwSetRow()` -> `Tf1Engine::FwRow()`. Seeing `s.probs_from_tf == false`, `FwRow()` copies `s.probs` (PPMd prior) and sets **`s.fw_live = false`**. Therefore, on the **first byte of the new article**, `fw_have && fw_live` is `false`, preventing any invalid `fw_update` against the separator-reset byte before normal read steps resume.

---

## 9. Predictor Integration & OFF vs. NEUTRAL Semantics

Restored upstream consumer chain:
- `Predictor::fw_slot_` (`Tf1Slot`) -> `FwPredictBit()` -> `fw_slot_output` -> `FwSetInput(561)` (Layer 0 slot `561`, **after** `adepth_.Gather()` so `adaptive_depth` never observes FastWeights) -> `FwSetStage1()` (Layer 1 slot `22`, `mixer_0_.size() + auxiliary_size_ + 1`) -> `MlAppend()` col `0` (`bitl_s1buf_[22]`, geometry preserved even with `BITLSTM` disabled) -> `MxsBayMix()` expert `s4[1]`.
- `FwSetOff()` vs. `FwSetNeutral()` distinction preserved:
  - `FwSetOff()` zeros `probs_[0..255]`, yielding exact `0.5f` on all 8 bits (`!transformer::Active()` / `R0b` / `R1`).
  - `FwSetNeutral()` sets `1/208` over the frozen alphabet (masked/alias zones only; unreachable in `R2` since `GateMasked()`, `alias_prompt::Laeuft()`, and `timestamp_skip::Laeuft()` stay `false`, yet preserved identically to upstream logic).
  - Live `R2` steps invoke `FwSetRow()`.
- Invariants preserved: `GetNumModels() == 563`, `mixer_0_.size() == 20`, 39-column Stage-1 `MlAppend`+`SemAppend` geometry (`22 + 13 + 4`), `bitl_n_hid_ == 192`.

---

## 10. Encoder / Decoder Symmetry Review

- `Compress()` and `Decompress()` in `src/runner.cpp` share the single `Predictor::Perceive()` byte-update loop (`manager_.bit_context_ >= 128` -> `AfterStreamByte()` / `SemByteStart()`), identical `Tf1Engine::Step()`, identical `fw_update`/`fw_apply`/`fw_head`/`FwRow` code, and identical `FwSetRow()`/`FwPredictBit()`/`FwPerceive()` calls.
- Because `kZoneNone` / `G1Observe=OFF` / `Prompt=OFF` / `Z3=OFF` / `MetablockInert=true` behave deterministically and identically on both encoder and decoder, `doc_break`, `fw_have`, `fw_live`, and `fw_t` remain strictly locked together across separate processes.
- `model_opt.cpp` and `tf1_engine.cpp` compile under `TF1_CXXFLAGS` (`-ffp-model=precise -ffp-contract=off -mrecip=none`), and `final_mix.cpp` compiles under `MXSDET_CXXFLAGS` (`-ffp-model=precise -ffp-contract=off`).

---

## 11. Stage 1 Restrictions & Linker-Map Verification

Linker-map inspection (`cmix_r1.map` vs `cmix_r2.map`):

| Symbol / Subsystem | `cmix_r1.map` (`R1`) | `cmix_r2.map` (`R2`) | Verification |
|---|---|---|---|
| `fw_update` | Absent (dead-stripped) | **Present** | Active in `R2` only |
| `fw_head` | Absent (dead-stripped) | **Present** | Active in `R2` only |
| `fw_col_step` | Absent (dead-stripped) | **Present** | Active in `R2` only |
| `FwRow` / `FwSetRow` | Absent (dead-stripped) | **Present** | Active in `R2` only |
| `G1Observe` (`CoderGate` enwik9) | Absent | Absent | Suppressed |
| `BuildPrompt` (`CoderPrompt`) | Absent | Absent | Suppressed |
| `SemInit` (`SEMCACHE`) | Absent | Absent | Inactive |
| `bit_head` (`BITLSTM` active calls) | Absent | Absent | Inactive |

---

## 12. Complete Source Diff Review

Inspected all `161` lines of [neural_fastweights.patch](file:///E:/compress/competitive_architecture_research/neural_fastweights.patch) directly:
- Zero unrequested edits outside `makefile`, `src/transformer.h`, `src/tf1/tf1_engine.cpp`, `src/tf1/opt/model_opt.cpp`, and `src/predictor.cpp`.
- Zero alterations to FastWeights equations, constants, weights path, vocabulary set (`208`), or arithmetic coder.
- Every `#if` condition preserves `R0b` (`0/0`) and `R1` (`1/0`) bit-identically while toggling only FastWeights for `R2` (`1/1`).

---

## 13. Sequential Build Results (`Ubuntu clang 18.1.3` / `Ubuntu LLD 18.1.3`)

| Target | Clean Pre-Step | Exit Code | Lines in Log | Warnings (Pre-existing) | Errors | PGO Mentions |
|---|---|---:|---:|---:|---:|---:|
| `cmix_neural_r0b` | `make -f makefile clean` | `0` | `408` | `79` | `0` | `0` |
| `cmix_neural_r1` | `make -f makefile clean` | `0` | `404` | `78` | `0` | `0` |
| `cmix_neural_r2` | `make -f makefile clean` | `0` | `404` | `78` | `0` | `0` |

Compile-time `#error` guard check (`-fsyntax-only -DNEURAL_HARNESS=1 -DNEURAL_TF1_ONLY=0 -DNEURAL_FASTWEIGHTS=1`): exited `1` on both `src/tf1/opt/model_opt.cpp` and `src/transformer.h`.

---

## 14. Binary Sizes & SHA-256 Registry

| Target | Path | Bytes | SHA-256 | Baseline Comparison |
|---|---|---:|---|---|
| `cmix_neural_r0b` | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r0b` | `480,248` | `5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe` | **EXACT match** to Stage 0/1 |
| `cmix_neural_r1` | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r1` | `433,080` | `aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8` | **EXACT match** to Stage 1 |
| `cmix_neural_r2` | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r2` | `444,344` | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` | **Distinct R2 binary (`+11,264` B vs `R1`)** |

---

## 15. Unresolved Questions / Deviations & Final Verdict

- **Deviations:** None. Note two minor observations carried explicitly for Task 012C planning:
  1. `src/runner.cpp` (`line 838–839`) accepts `CMIX_NEURAL_VOCAB` = unset or `208`/`r0b`/`r1` (rejecting `256`/`r0m`) when `NEURAL_TF1_ONLY=1`; Task 012C should invoke `cmix_neural_r2` with `CMIX_NEURAL_VOCAB=208` or unset (consistent with Section 5 #8: no runtime activation switches).
  2. Live runtime execution (`100KB`/`1MB` roundtrip, determinism, `fw_dW != 0` diagnostics) intentionally remains unexecuted per Task Order 012B prohibition and awaits Task Order 012C authorization.

**Final Verdict: `PASS`** — Ready for independent review before authorizing Task Order 012C runtime experiments.
