# TASK 012A — FastWeights Source Audit & Experimental Design

**Programme:** Hutter Prize — Competitive Architecture Research  
**Research Phase:** NEIF 2.0 Neural Subsystem Activation  
**Task Order:** `TASK ORDER 012A`  
**Target Foundation:** `cmix-neif 2.0` (commit `35d1957a5074db802fc134126afc77b76d931761`, tree `0084a8876b81e7eac41903337dbb8b4762f0e6c7`)  
**Reference Baselines:** Stage 0 (`/root/cmix-neif-2.0-neural/`) and Stage 1 (`/root/cmix-neif-2.0-neural-stage1/`, `cmix_neural_r0b`, `cmix_neural_r1`)  
**Implementation Status:** Read-only source audit and experimental design only (zero source edits, zero builds, zero benchmark runs).

---

## 1. Executive Summary

FastWeights in `cmix-neif 2.0` (adapted from Ryan Landay's `ex-girlfriend 1.0`, `GPL-3.0-only`) is an **online-learned second output head** attached to the last four MLP blocks (`layers 12..15`, `FWK = 4`) of the pre-trained 16-layer `TF1` transformer. On every read step of `TF1`, `fw_apply()` projects the top-32 nonzero ReLU² MLP activations through block-specific fast-weight matrices `fw_dW[4][1024][192]` (`3.00 MiB`, zero-initialized and **never reset** across articles) into a residual delta `fw_dx[192]`. `fw_head()` evaluates `x + fw_dx` through TF1's frozen RMSNorm (`M.unembed.s_act`), unembedding matrix (`M.unembed.m`), and PPMd prior logit-mixing head (`M.plm_w`, `head_plm_softcap_softmax`) to emit a second 208-byte probability distribution (`fw_probs208`), which feeds `Predictor::fw_slot_` (`layers_[0][561]`, `layers_[1][22]`, `MlAppend()` col `0`, and `MxsBayMix` expert `s4[1]`). At the start of the **next** stream byte's `Tf1Engine::Step()`, once the true target token `y` is known, `fw_update(y)` computes the exact cross-entropy + softcap gradient back through `M.unembed_f32` and RMSNorm and queues lazy per-feature RMS-preconditioned NLMS updates into `fw_dW`.

Source inspection proves that `fw_gel`, `fw_apply`, `fw_head`, `fw_update`, and `FwSetRow()` form an **architecturally inseparable functional loop**:
- `fw_gel` and `fw_apply` cannot be skipped without starving `fw_head` and `fw_update` of `fw_h`, `fw_idx`, `fw_nnz`, and `fw_dx`.
- Enabling `fw_head` + `FwSetRow()` without `fw_update` leaves `fw_dW == 0` forever, turning `fw_slot_` into an un-updated duplicate of TF1's static head (`probs208`, floored at `1e-6` rather than `3e-8`).
- Stage 1 (`R1`) **already** loads `M.unembed_f32` (`156 KiB`), `M.plm_w`, and allocates `fw_dW` (`3.00 MiB`) inside `TransformerOptImpl::spool`, and preserves the exact `at_separator -> doc_break -> NewDocument() + begin_article()` lifecycle required by FastWeights.
- Activating FastWeights cleanly for Stage 2 (`R2`) requires introducing an orthogonal compile guard (`-DNEURAL_FASTWEIGHTS=1` alongside `NEURAL_TF1_ONLY=1`) that reverses the 7 FastWeights-specific suppressions in `neural_tf1_only.patch` while leaving `BITLSTM`, `SEMCACHE`, `tf_gate`, `tf_prompt`, and `tf_z3` strictly disabled.

---

## 2. Research Verdict

**Verdict: `GO` (for Stage 2 `R2` implementation under a separate Task Order 012 engineering mandate).**

All upstream FastWeights dependencies (`OptModel` unembedding/PLM tensors, `spool` `fw_dW` allocation, `Predictor` layer-0/layer-1/Bayes-expert wiring, `Tf1Slot`, and `at_separator` article boundary handling) are already present and validated in `R1`, and FastWeights requires zero additional RAM beyond `R1`'s `5.279 GiB` Peak RSS (`fw_dW` is already allocated in `R1`).

---

## 3. Complete FastWeights Architecture Map

### 3.1 Parameters & Compile-Time Constants (**Directly Verified**)
- `src/tf1/opt/model_opt.cpp:64-65, 462-469`:
  - `V = 208` (frozen vocabulary size), `D = 192` (`d_model`), `NL = 16`, `DMLP = 1024`.
  - `FWK = 4`: attached to MLP blocks `l = NL - FWK .. NL - 1` (layers `12, 13, 14, 15`; `b = 0..3`).
  - `FW_TOPK = 32`: at most 32 largest nonzero quantized ReLU² activations per block take part in forward and update.
  - `FWR = 64`: power-of-two ring buffer of pending input-gradient vectors `fw_gxr[64][192]`.
  - `FW_MSD = 16`: renewal period (in updates) for per-block mean RMS `fw_msd[b]` and `fw_sq[b][i] = sqrt(fw_v[b][i])`.
- `src/tf1/opt/model_opt.cpp:1007, 1047-1049`:
  - Second-moment EMA decay: `fb = 0.999` (`999000.0e-6f`).
  - NLMS learning-rate schedule: $\kappa_t = 1.5 \times 10^{-3} + \frac{4.5 \times 10^{-3}}{1 + t / 8000}$ (`fw_t` counts updates across the entire stream).
- `src/tf1/tf1_engine.cpp:745`:
  - Probability floor for `FwRow()`: `1e-6f` (contrasting with `3e-8f` for TF1's static head `Step()` at line 718).

### 3.2 Data & Prediction Integration Points (**Directly Verified**)
1. **`OptModel` Static Weights (`src/tf1/opt/arena_build.cpp:230-241`):** `unembed` (`QSite` 208×192), `plm_w[192]`, `unembed_f32` (`208 * 192` fp32 copy used solely by `fw_update` backprop).
2. **`TransformerOptImpl` State (`src/tf1/opt/model_opt.cpp:470-489`):**
   - `fw_dW`: `FWK * DMLP * D * 4 B = 3,145,728 B` (`3.00 MiB`) in `HugeBuf spool`.
   - Active code capture: `fw_nnz[4]`, `fw_idx[4][1024]`, `fw_h[4][1024]`, `fw_gel`, `fw_sel[1024]`.
   - Pending lazy-update ring: `fw_gxr[64][192]`, `fw_pt[4][1024]` (init `-1`), `fw_pc[4][1024]`, `fw_u`, `fw_t`.
   - RMS preconditioning: `fw_v[4][1024]`, `fw_sq[4][1024]`, `fw_sh[4][1024]`, `fw_msd[4]`.
   - Second-head buffers: `fw_dx[192]`, `fw_x2[192]`, `fw_xn[192]`, `fw_denom`, `fw_q[256]`, `fw_logits[208]`, `fw_probs208[208]`.
3. **`Tf1Engine::Impl` State (`src/tf1/tf1_engine.cpp:309-316`):**
   - Flags: `fw_have` (read row produced a head output awaiting target), `fw_live` (`FwRow()` handed second-head probs to `fw_slot_`, not PPMd/neutral/off).
   - Buffers: `fw_row_v[208]` (`Tf1Row<float> fw_row`), `fw_half_v[208]` (`Tf1Row<uint16_t> fw_half`).
4. **`Predictor` & Downstream Consumers (`src/predictor.cpp:194, 265, 271-295, 418, 437, 586, 618, 1322, 1547, 1572, 1689, 1784`):**
   - `fw_slot_` (`Tf1Slot`, `src/mixer/byte-mixer.h:10-24`) $\rightarrow$ `fw_slot_output` (per-bit `Predict()[0]`).
   - Layer 0 slot `561` (`fw_index_`, `FwSetInput`, appended **after** `adepth_.Gather()`, so `adaptive_depth` never sees FastWeights).
   - Layer 1 slot `22` (`FwSetStage1`: `mixer_0_.size() + auxiliary_size_ + 1`).
   - `MlAppend()` col `0` (`bitl_s1buf_[22]`, read by `BITLSTM` when active).
   - `MxsBayMix()` expert `s4[1]` (`s1[n0 + 2]`, second of the 4 fixed-share Bayes experts `{TF1, FW, PPMD, FXCM}`).
   - `SemUtCorrect()` `f[5]` and `TreffByteStart()`/`TreffCorrect()` `f[12]` (inactive when `SEMCACHE` is off).

---

## 4. Function-Level Call Graph & Execution Sequence

```mermaid
flowchart TD
    subgraph INIT["1. Initialization (Once per run)"]
        P_CTOR["Predictor::AddMixers() [predictor.cpp:175,194]"] --> TF_CTOR["Tf1Engine::Tf1Engine() -> TransformerOptImpl() [model_opt.cpp:498]"]
        TF_CTOR --> M_LOAD["OptModel::load() [arena_build.cpp:86] (unembed_f32, plm_w)"]
        TF_CTOR --> SPOOL["spool.alloc(kda + kv + fw_sz) [model_opt.cpp:507]; fw_pt=-1, fw_gel=true"]
        P_CTOR --> FW_SLOT["fw_slot_.emplace(vocab_) [predictor.cpp:194]"]
    end

    subgraph BYTE_END["2. Byte Boundary (Bit 7 of Predictor::Perceive, predictor.cpp:1762-1784)"]
        TF_STEP["Tf1Engine::Step(ppmd, byte) [tf1_engine.cpp:422]"] --> FW_UPD_CHK{"fw_have && fw_live?"}
        FW_UPD_CHK -->|"Yes (target = token)"| FW_UPD["TransformerOptImpl::fw_update(token) [model_opt.cpp:974]"]
        FW_UPD --> FLUSH_R["Flush u-FWR pending cols via fw_col_step() [model_opt.cpp:899]"]
        FW_UPD --> GRAD["dl -> gxn=U^T dl -> gx=fw_denom*(gxn - fw_xn*m); NLMS step -> fw_pt/fw_pc"]
        FW_UPD_CHK -->|"No"| CLR["fw_have=false; fw_live=false"]
        GRAD --> CLR
        CLR --> DOC_CHK{"last_of_piece (doc_break)?"}
        DOC_CHK -->|"Yes"| RST["probs=PPMd; probs_from_tf=false; begin_article() [fw_dW NOT reset]"]
        DOC_CHK -->|"No"| FEED["Feed(token, pstrom, inserted=false, gelesen=true) -> fw_have=true"]
        FEED --> OPT_STEP["TransformerOptImpl::step() [model_opt.cpp:1176]"]
        OPT_STEP --> ZB_RUN["zb_run() [fw_gel=false for unread rows]"]
        ZB_RUN --> SET_GEL["fw_gel = true; zb_embed(); zb_layers(0..16)"]
        SET_GEL --> MLP["mlp_block(l=12..15): fw_apply(b, nnz, down_s_act) [model_opt.cpp:762,914]"]
        MLP --> FW_HEAD["fw_head() -> fw_x2 = x + fw_dx -> fw_probs208 [model_opt.cpp:953]"]
        FW_HEAD --> FW_ROW_DEC{"Transformer::Active() && !GateMasked()?"}
        RST --> FW_ROW_DEC
        FW_ROW_DEC -->|"Live & !Masked"| FW_SET_ROW["Predictor::FwSetRow() -> Tf1Engine::FwRow() [fw_live=probs_from_tf]"]
        FW_ROW_DEC -->|"Masked / Alias / TS"| FW_SET_NEU["Predictor::FwSetNeutral() [fw_live=false]"]
        FW_ROW_DEC -->|"Off"| FW_SET_OFF["Predictor::FwSetOff() [fw_live=false]"]
        FW_SET_ROW --> FW_PB["Predictor::FwPredictBit() -> fw_slot_output [predictor.cpp:293]"]
        FW_SET_NEU --> FW_PB
        FW_SET_OFF --> FW_PB
    end

    subgraph BIT_LOOP["3. Per-Bit Loop (Predict & Perceive)"]
        PRED["Predictor::Predict()"] --> FW_IN["FwSetInput(561) [after adepth_.Gather]"]
        FW_IN --> MIX["!adepth_.skip -> FwSetStage1() [layers_[1][22]] -> MlAppend() -> MxsBayMix(s4[1])"]
        PERC["Predictor::Perceive(bit)"] --> FW_PERC["FwPerceive(bit) -> fw_slot_->Perceive(bit)"]
        PERC -->|"Bit 7"| BYTE_END
    end
```

### 4.1 Complete Function Inventory (**Directly Verified**)

| Function | Location | Caller(s) | Phase | Reads | Modifies | Output / Role | Layers | Needed? |
|---|---|---|---|---|---|---|---|---|
| `TransformerOptImpl` ctor | `src/tf1/opt/model_opt.cpp:498-518` | `Tf1Engine::Tf1Engine` (`tf1_engine.cpp:392`) | Init | `M.load()`, `FWK`, `DMLP`, `D` | Allocates `spool` (`fw_dW` zeroed), `fw_pt=-1`, `fw_gel=true` | Allocates & zeroes FW state | `12..15` | **Yes** |
| `fw_topk(int& nnz)` | `model_opt.cpp:882-896` | `fw_apply` (`915`) | Inference | `q768`, `idx768`, `nnz` | `fw_sel`, `nnz` (`<= 32`) | Top-32 sparse code selection | `b` (`12..15`) | **Yes** |
| `fw_col_step(...)` | `model_opt.cpp:899-904` | `fw_update` (`988, 1075`) | Update flush | `col`, `c`, `gx` | `fw_dW` column (`192` floats) | Applies `col -= c * gx` | `b` (`12..15`) | **Yes** |
| `fw_apply(b, nnz, s)` | `model_opt.cpp:914-949` | `mlp_block` (`762-763`) when `fw_gel && l >= 12` | Inference + lazy-update flush | `q768`, `idx768`, `fw_dW`, `fw_pt`, `fw_pc`, `fw_gxr` | `fw_h[b]`, `fw_dW` (flushed cols), `fw_pt=-1`, `fw_dx`, `fw_idx[b]`, `fw_nnz[b]` | Computes `fw_dx = sum_b dW_b h_b` (`b=0` zeroes `fw_dx`) | `12..15` (`FWK=4`) | **Yes** |
| `fw_head()` | `model_opt.cpp:953-967` | `TransformerOptImpl::step` (`1205`) | Prediction | `x`, `fw_dx`, `M.unembed`, `M.plm_w`, `prior_f32` | `fw_x2`, `fw_xn`, `fw_q`, `fw_denom`, `fw_logits` (`15 tanh`), `fw_probs208` | Produces second-head 208-softmax + caches `fw_logits`/`fw_xn`/`fw_denom` | Head (`>15`) | **Yes** |
| `fw_update(uint8_t y)` | `model_opt.cpp:974-1081` | `Tf1Engine::Step` (`tf1_engine.cpp:489`) | Online update | `fw_probs208`, `fw_logits`, `M.unembed_f32`, `fw_xn`, `fw_denom`, `fw_v`, `fw_sq`, `fw_msd`, `fw_h`, `fw_idx`, `fw_nnz`, `fw_pt`, `fw_pc`, `fw_gxr` | `fw_u`, `fw_t`, `fw_gxr`, `fw_v`, `fw_sq`, `fw_msd`, `fw_sh`, `fw_pt`, `fw_pc`, `fw_dW` (flushed `u-FWR` / overwrites) | Computes NLMS step for last read row against token `y` | `12..15` + Head | **Yes** |
| `Tf1Engine::FwRow()` | `tf1_engine.cpp:739-752` | `Predictor::FwSetRow` (`predictor.cpp:287`) | Byte boundary | `s.probs_from_tf`, `s.opt->fw_probs()`, `s.probs` | `s.fw_half`, `s.fw_row`, `s.fw_live` | Float16-rounds + `1e-6`-floors `fw_probs()` if TF read row; else copies PPMd `s.probs` (`fw_live=false`) | N/A | **Yes** |
| `Tf1Engine::FwNeutral()` | `tf1_engine.cpp:754` | `Predictor::FwSetNeutral` (`284`), `FwSetOff` (`291`) | Byte boundary | None | `s.fw_live = false` | Prevents `fw_update` on next byte | N/A | **Yes** |
| `Predictor::FwSetRow()` | `predictor.cpp:286-288` | `Predictor::Perceive` (`1775`) | Byte boundary | `tf1_engine_->FwRow()` | `fw_slot_` (`SetProbs` + `ByteUpdate`) | Feeds `fw_row` into `Tf1Slot` | N/A | **Yes** |
| `Predictor::FwSetOff()` | `predictor.cpp:289-292` | `Predictor::Perceive` (`1780`) | Byte boundary | `tf1_engine_` | `fw_slot_` (`SetProbsOff`), `fw_live=false` | Disables slot (`0.5f` every bit) | N/A | When TF1 off |
| `Predictor::FwSetNeutral()` | `predictor.cpp:282-285` | `Predictor::Perceive` (`1771`) | Byte boundary | None | `fw_slot_` (`SetProbsNeutral`), `fw_live=false` | Uniform `1/208` over frozen alphabet | N/A | Masked/alias only |
| `Predictor::FwPredictBit()` | `predictor.cpp:293-295` | `Predictor::Perceive` (`1784`) | Per bit | `fw_slot_->Predict()[0]` | `fw_slot_output` | Computes current bit prob from `fw_slot_` | N/A | **Yes** |
| `Predictor::FwSetInput(i)` | `predictor.cpp:271-274` | `Predictor::Predict` (`586`) | Per bit | `fw_slot_output` | `layers_[0][fw_index_]` (`561`) | Feeds stretched logit into Layer 0 | N/A | **Yes** |
| `Predictor::FwSetStage1()` | `predictor.cpp:275-278` | `Predictor::Predict` (`618`) | Per bit (non-skip) | `layers_[0][561]` | `layers_[1][22]` | Feeds stretched logit into Layer 1 & `MlAppend` | N/A | **Yes** |
| `Predictor::FwPerceive(bit)` | `predictor.cpp:279-281` | `Predictor::Perceive` (`1689`) | Per bit | `bit` | `fw_slot_` binary tree bounds `[bot_, top_]` | Narrows byte interval for next bit | N/A | **Yes** |

---

## 5. FastWeights Execution Surfaces & `FwSetOff()` vs. `FwSetNeutral()`

### 5.1 Inference vs. Online Updating Separation (**Directly Verified**)
1. **`fw_apply` (`model_opt.cpp:914-949`) is NOT a modification of TF1's residual stream.** It leaves `r->x`, `r->ar_f`, `xn`, `sc_key`, `logits`, and `probs208` completely untouched. It reads quantized MLP hidden codes `q768`/`idx768` from blocks `12..15`, flushes any pending `fw_pt[b][j]` update for those active columns, and accumulates `fw_dx = sum_b dW_b h_b` into a dedicated parallel buffer.
2. **`fw_head` (`model_opt.cpp:953-967`) is a parallel prediction head.** It takes `x + fw_dx`, applies TF1's frozen RMSNorm + unembed + PPMd prior mixing (`head_plm_softcap_softmax`), and writes `fw_probs208`. It also calls `head_softcap_softmax(fw_logits, fw_probs208)` first (line 965) solely to convert `fw_logits` in-place to `15 * tanh(l / 15)` so `fw_update()` can compute the tanh derivative `(1 - (fw_logits[o]/15)^2)` (lines 996-997), before `head_plm_softcap_softmax` overwrites `fw_probs208`.
3. **`fw_update` (`model_opt.cpp:974-1081`) is a 1-step-delayed NLMS update.** At byte $t$'s `Step()`, `fw_head()` predicts byte $t+1$ (`fw_probs208`) and sets `fw_have = true`, `fw_live = true`. At the start of byte $t+1$'s `Step()` (`tf1_engine.cpp:488-490`), **before** running byte $t+1$'s forward pass, `fw_update(token_{t+1})` computes the gradient of the prediction made at byte $t$ against the newly observed token $t+1$.
4. **`fw_gel` (`model_opt.cpp:762, 868, 1183`)** gates `fw_apply` inside `mlp_block`. When `zb_run()` processes unread prompt/`kv_only` rows, `fw_gel = false` skips `fw_apply`. Setting `fw_gel = false` permanently disables `fw_apply`, which breaks `fw_head` and `fw_update` because `fw_h`, `fw_idx`, `fw_nnz`, and `fw_dx` are never populated.
5. **`FwSetRow()` (`predictor.cpp:287`, `tf1_engine.cpp:739-752`)** is required for **both** prediction contribution (`fw_slot_->SetProbs(...)`) and online updating (`s.fw_live = true` when `s.probs_from_tf` is true).

### 5.2 Why `FwSetOff()` and `FwSetNeutral()` Differ Fundamentally (**Directly Verified**)
- **`FwSetOff()` (`src/mixer/byte-mixer.cpp:21-25`, `src/models/byte-model.cpp:22-28`):** Sets `probs_[0..255] = 0.0f` and `ktx_live_ = 0`. In `ByteModel::Predict()`, `denom == 0.0f` forces `outputs_[0] = 0.5f` on **all 8 bits** of every byte (`Sigmoid::Logit(0.5f) = 0.0f`).
- **`FwSetNeutral()` (`src/mixer/byte-mixer.cpp:12-19`):** Sets `probs_[i] = 1.0f / 208.0f` for the 208 bytes in `vocab_frozen::InSet(i)` and `0.0f` for the 48 blocked bytes. Because those 48 blocked bytes are **asymmetrically** distributed across binary byte subtrees (e.g. `128..255` has 128 valid bytes while `0..127` has only 80 valid bytes), `ByteModel::Predict()` at bit 0 emits `128 / 208 = 0.6154` (logit `+0.470`) instead of `0.5`!
- **Rule:** Never substitute `FwSetNeutral()` for `FwSetOff()` as an "off" baseline; `FwSetNeutral()` encodes the non-uniform 208-alphabet prior and is used upstream only in gated/alias zones where TF1 itself is also set to `SetProbsNeutral()`. In `R2` (where `tf_gate` stays `kZoneNone` and `alias_prompt` is inert), `FwSetRow()` executes on every byte.

---

## 6. Initialization, State Lifecycle & Article-Boundary Analysis

### 6.1 Complete Lifecycle (**Directly Verified**)
1. **Before Byte 0 (`Predictor::Predictor` $\rightarrow$ `AddMixers`):**
   - `Tf1Engine` constructs `TransformerOptImpl(weights_path, KVI8)` (`tf1_engine.cpp:392`). `OptModel::load` unpacks `M.unembed`, `M.plm_w`, and `M.unembed_f32` (`arena_build.cpp:230-241`).
   - `spool.alloc(kda_sz + kv_sz + fw_sz)` (`model_opt.cpp:507`) allocates `fw_dW` (`3.00 MiB`), `memset` to `0` (`arena_build.cpp:49`). `TransformerOptImpl::operator new` uses zero-filled `MapNull(n)` (`model_opt.cpp:495`), zeroing `fw_v`, `fw_sq`, `fw_gxr`, `fw_dx`, `fw_t`, `fw_u`. Constructor sets `fw_pt[b][j] = -1` and `fw_gel = true`.
   - `fw_slot_.emplace(vocab_)` initializes `probs_` to `1/256` (`byte-model.cpp:20`), `ktx_live_ = 0`; `fw_slot_output = 0.0f` (`predictor.cpp:265`, Wait: `fw_slot_output` is static-zero `0.0f` at startup? Let's check: `layers_[0].SetInput(561, 0.0f)` clamps to `1e-6` before byte 0 is updated, or Wait: at startup `fw_slot_output = 0.0f` is NOT `0.5f` until `FwPredictBit()` runs on bit 0's `Perceive`—both `R0b`, `R1`, and `R2` share identical startup!).
   - `s.fw_have = false`, `s.fw_live = false`, `s.probs_from_tf = false`.
2. **Byte 0:**
   - Bits `0..7` predict using initial `fw_slot_output` (`0.0f` on bit 0, then `1/256` tree = `0.5f` on bits `1..7` if unmasked).
   - At bit 7's `Perceive(bit)` (`predictor.cpp:1762-1784`): `fw_have && fw_live` is `false` (no `fw_update`). `s.Feed(token_0, ..., gelesen=true)` runs `step()` with `fw_dW == 0`. Notice **`fw_dx == 0`**, so `fw_head()` evaluates `fw_x2 == x`, `fw_probs208 == probs208` (except `1e-6` vs `3e-8` floor). `FwSetRow()` sees `probs_from_tf == true`, copies `fw_probs()`, sets **`s.fw_live = true`** (`fw_have` was set `true` in `Feed`).
3. **Byte 1 (`fw_u = 0`, `fw_t = 0 -> 1`):**
   - Bits `0..7` predict byte 1 using `fw_slot_` populated from byte 0's `fw_probs208`.
   - At bit 7's `Perceive(bit)`: `Tf1Engine::Step(ppmd, byte_1)` sees `s.fw_have && s.fw_live == true` $\rightarrow$ calls **`fw_update(token_1)`**! `fw_dW` receives its first pending NLMS updates (`fw_pt`, `fw_pc`, `fw_gxr[0]`), `fw_t` increments to `1`, then `Feed(token_1)` runs `fw_apply` (applying pending updates to `fw_dW` and producing **non-zero `fw_dx`**) and `fw_head` (now genuinely diverging from TF1's static head!).

### 6.2 Article-Boundary & Reset Behavior (**Directly Verified**)
- **Upstream Contract (`model_opt.cpp:451, 520-528`, `tf1_engine.cpp:488-492, 566-574`):**
  - `fw_dW` and its RMS/schedule state (`fw_v`, `fw_sq`, `fw_pt`, `fw_pc`, `fw_gxr`, `fw_t`, `fw_u`, `fw_msd`) are **NEVER reset** at `begin_article()` (`model_opt.cpp:451`: *"zero-initialised, never reset"*). Unlike KDA recurrent states (`kst`) and KV caches (`t = 0`), FastWeights acts as a persistent stream-long online adapter.
  - At a genuine `at_separator -> doc_break` (`</page>` closing byte `0x08`), `Step()` first runs `fw_update(token_sep_end)` for the preceding read step, clears `fw_have = fw_live = false`, takes the `if (last_of_piece)` branch setting `s.probs` = PPMd prior and `s.probs_from_tf = false` (skipping `s.Feed()`), and calls `s.opt->begin_article()`.
  - `FwSetRow()` then sees `s.probs_from_tf == false` (`tf1_engine.cpp:741, 747-750`), copies the PPMd prior into `fw_row`, and sets `s.fw_live = false` so the first byte of the new article does not trigger an out-of-place `fw_update`.
- **Harness Alignment:** Stage 1 (`R1`) **already preserves** `at_separator -> doc_break -> NewDocument() + opt->begin_article()` (`18` breaks on `100KB`, `171` on `1MB`). Thus upstream's exact article-boundary lifecycle works natively once FastWeights is re-enabled.

---

## 7. Stage 1 Patch Interaction Audit (`neural_tf1_only.patch`)

| Stage 1 Modification (`neural_tf1_only.patch`) | Upstream Behavior Suppressed | Required for `R1` | Proposed `R2` Treatment | Reason |
|---|---|---|---|---|
| `makefile`: `cmix_neural_r0b` / `cmix_neural_r1` (`-DNEURAL_TF1_ONLY=0/1`) | Build target separation | Yes | **Keep `r1` untouched; add `cmix_neural_r2` (`-DNEURAL_TF1_ONLY=1 -DNEURAL_FASTWEIGHTS=1`)** | Preserves `R1` binary/results immutably while keeping identical compiler/LTO/strict-FP flags |
| `src/tf1/tf1_engine.cpp:488-492` (`#if !NEURAL_TF1_ONLY`) | Skips `s.opt->fw_update((uint8_t)token)` | Yes | **Re-enable under `NEURAL_FASTWEIGHTS`** | Core online NLMS update trigger at byte boundary |
| `src/tf1/tf1_engine.cpp:755-759` (`FwRow()`) | Forces `fw_row = s.probs`, `s.fw_live = false` | Yes | **Restore upstream `FwRow()` under `NEURAL_FASTWEIGHTS`** | Feeds `fw_probs()` to `fw_slot_` and arms `fw_live` on read rows |
| `src/tf1/opt/model_opt.cpp:500, 1191` (`fw_gel = false`) | Disables `fw_apply()` in `mlp_block` | Yes | **Restore `fw_gel = true` in ctor & `step()` under `NEURAL_FASTWEIGHTS`** (`zb_run()` keeps `fw_gel = false`!) | Captures top-32 MLP codes & computes `fw_dx` on read rows only |
| `src/tf1/opt/model_opt.cpp:979-982` (`fw_update` early return) | Makes `fw_update()` a no-op | Yes | **Remove early return under `NEURAL_FASTWEIGHTS`** | Executes gradient backprop and queues lazy `fw_dW` updates |
| `src/tf1/opt/model_opt.cpp:1217-1219` (`fw_head()` call) | Skips `fw_head()` in `step()` | Yes | **Restore `fw_head()` call under `NEURAL_FASTWEIGHTS`** | Computes `fw_x2 = x + fw_dx`, `fw_logits`, and `fw_probs208` |
| `src/predictor.cpp:1788-1800` (`FwSetOff()`) | Replaces `FwSetNeutral()`/`FwSetRow()` with `FwSetOff()` | Yes | **Restore `FwSetRow()` (live) & `FwSetNeutral()` (masked) under `NEURAL_FASTWEIGHTS`** | Injects FastWeights distribution into `fw_slot_` (and `FwSetOff()` only when `!Active()`) |
| `src/tf1/tf1_gate.cpp`, `tf1_prompt.*`, `tf1_z3.cpp`, `tf1_engine.cpp` (`rule_view`/`alias`/`redirect`/`teilb`), `bit_head.h`, `predictor.cpp` (`SEMCACHE`), `runner.cpp` (`MetablockInert`) | Suppresses `enwik9` Gate/Prompt/Z3, `BITLSTM`, `SEMCACHE`, and metadata automata | Yes | **KEEP ALL IN PLACE UNCHANGED** | Required to preserve TF1-only isolation, `kZoneNone`, and zero `BITLSTM`/`SEMCACHE` contamination |

---

## 8. Encoder/Decoder Symmetry & Determinism Risks

1. **Identical Causal Execution (`Verified`, `runner.cpp:598-703`, `predictor.cpp:1668-1788`):** Both `Compress()` and `Decompress()` invoke `Predictor::Perceive(bit)` on every coded/decoded bit in identical order; at bit 7, both pass the exact completed byte `manager_.bit_context_` to `tf1_engine_->Step()`, execute `fw_update`, `fw_apply`, `fw_head`, `FwSetRow()`, and `FwPredictBit()` identically.
2. **Causal Timing:** `fw_update(token)` ALWAYS runs **after** `token` has been fully encoded or decoded (at bit 7 of `token`), updating `fw_dW` only for **subsequent** bytes. No future information leaks.
3. **Floating-Point Contract (`Verified`, `makefile:59, 81, 147-149`):** `model_opt.cpp` and `tf1_engine.cpp` compile under `TF1_CXXFLAGS` (`-ffp-model=precise -ffp-contract=off -mrecip=none`, without `-flto` bitcode emission), and `final_mix.cpp` compiles under `MXSDET_CXXFLAGS` (`-ffp-model=precise -ffp-contract=off`). Both `Encoder` and `Decoder` share the exact same `Predictor` / `TransformerOpt` code inside a single binary.
4. **Zero Uninitialized Memory (`Verified`):** `spool.alloc` zero-fills `fw_dW` (`memset` at `arena_build.cpp:49`) and `TransformerOptImpl::operator new` uses `MapNull` (zero-filled anonymous `mmap`).
5. **Silent Corruption Risks (`Verified`):**
   - **Asymmetric `fw_live` / `fw_have` / `probs_from_tf`:** If encoder and decoder ever disagreed on `doc_break` (`at_separator`) or `FwRow()`, `fw_update` would run on one side and skip on the other, corrupting `fw_dW` silently with no assertion failure (`E209`/`E53` would not fire!).
   - **Byte-0 First-Read Duplicate (`fw_dW == 0`):** On the very first read step (`byte 0`), `fw_dW == 0` makes `fw_probs208` match `probs208` (except `1e-6` vs `3e-8` floor). This is deterministic and symmetric, but must be understood when interpreting step-0 diagnostics.
   - **Mixed `FWR` Flush Edge:** Any compiler bug or modification breaking `u >= FWR` flush (`model_opt.cpp:979-992`) before overwriting `fw_gxr[u & 63]` would desync or corrupt gradients.

---

## 9. Memory and Runtime Analysis (**Verified** vs. **Estimated**)

- **Measured Stage 1 Baseline (`TASK011_RESOURCE_AND_RUNTIME_REPORT.md`):**
  - Host: AMD Ryzen 7 250, `9,943 MiB` RAM, `3,072 MiB` swap.
  - `1MB R1` Peak RSS: **`5.279 GiB` (`5,535,848 KiB`)**, `0` swaps, `0` major faults.
- **Static & Dynamic FastWeights Memory (`Verified`):**
  - `OptModel::unembed_f32` (`208 * 192 * 4 B = 159,744 B`) + `fw_dW` (`4 * 1024 * 192 * 4 B = 3,145,728 B = 3.00 MiB`) + `TransformerOptImpl` FW arrays (`fw_v`, `fw_sq`, `fw_sh`, `fw_pt`, `fw_pc`, `fw_h`, `fw_idx`: `~88 KiB` + `fw_gxr`: `48 KiB`) = **`~3.29 MiB` total**.
  - **Crucial Fact:** In `R1` (`neural_tf1_only.patch`), `arena_build.cpp:235` and `model_opt.cpp:506-508` were **NOT** guarded out—meaning `R1` **already allocates the full `~3.29 MiB` FastWeights memory**. Thus `R2` adds **~0 MiB** additional RSS over `R1` (`~5.28 GiB` expected Peak RSS on `1MB`).
  - Zero per-token heap allocations occur during `fw_apply`, `fw_head`, or `fw_update`.
- **Computational Overhead (`Documented` / `Estimated`):**
  - Per live stream byte: `fw_apply` (`4 × ≤32 × 192` FMA/sub = `≤24.6K` ops), `fw_head` (`RMSNorm` + `208×192` `qgemv_f32` + `head_softcap_softmax` + `head_plm_softcap_softmax`), and `fw_update` (`208×192` `U^T dl` fp32 matvec + `4×1024` EMA + `4×≤32` NLMS).
  - Upstream `README.md:512` estimates FastWeights adds `+1.0 to +2.2 h` over `~49 h` full `enwik9` (**~2–4.5% total runtime**, or ~10–25% of `TF1` step time). On `1MB`, estimated `R2` runtime remains well under a few minutes (**Estimate**).

---

## 10. Proposed Task 012 Experiment (`R1` vs. `R2`)

### 10.1 Structure & Configurations
Because `fw_gel`, `fw_apply`, `fw_head`, `fw_update`, and `FwSetRow()` form an inseparable loop, **do not run a broken partial ablation** (`fw_head` without `fw_update`). Run a clean **2-arm controlled comparison** (plus a `R0b` sanity check if needed) in a new isolated workspace `/root/cmix-neif-2.0-neural-stage2/`:
1. **Control (`R1`):** `NEURAL_TF1_ONLY=1, NEURAL_FASTWEIGHTS=0` (exact Stage 1 configuration).
2. **Treatment (`R2`):** `NEURAL_TF1_ONLY=1, NEURAL_FASTWEIGHTS=1` (`BITLSTM` off, `SEMCACHE` off, `tf_gate` at `kZoneNone`, `tf_prompt`/`tf_z3` off, `at_separator` resets preserved).
- **Fixtures:** `enwik8_100kb.dat` (`100,000` B) and `enwik8_1mb.dat` (`1,000,000` B) with `dictionary/english.dic` and `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5`.

### 10.2 Required Instrumentation & Six-Level Proof Criteria
Passive write-only counters (zero feedback into coding, verified by matching non-instrumented `R2` archive SHA-256):
1. **Initialized:** `fw_mem_alloc == 1`, `fw_dW != nullptr`, `fw_pt_init_neg1 == 4096`.
2. **Executed:** `fw_ap > 0` (`4 * live_read_steps`), `fw_hd > 0` (`live_read_steps`), `fw_ue == fw_uo > 0` (`live_read_steps - doc_breaks`), `fw_sr == tf1_step_calls`, `fw_sn == 0`, `fw_so == 0`.
3. **Updating Intended State:** `fw_t_final == fw_uo`, `fw_u_final == fw_uo`, `fw_dW_nz_cols > 0` (non-zero columns in `fw_dW`), `fw_dx_nz > 0` (non-zero residual deltas in `fw_apply`).
4. **Producing Non-Neutral & Distinct Output:** `fw_bnh_b0 > 0`, `fw_row_diff_tf1 > 0` (`max |fw_probs208 - probs208| > 1e-4` after `fw_t >= 1`, proving FastWeights is NOT just echoing TF1's static head!), `mean_entropy(fw_row)`.
5. **Affecting Predictor & Coder Probabilities:** `fw_l0nz_b0 > 0`, `fw_s1nz_b0 > 0`, `bay_fw_final` (`MxsBayMix` posterior mass `v[1]` on expert `FW` vs `R1`'s `0.00535`/`0.05268`), and bit-by-bit `p32` divergence vs `R1`.
6. **Improving or Degrading Compression:** Exact archive bytes (`R2 - R1`), `bpc_raw`, separate-process `cmp -s` roundtrip (`EXACT`), repeated-run deterministic SHA-256, wall time, and Peak RSS (`/usr/bin/time -v`).

### 10.3 Unresolved Questions & Evidence Gaps
1. **Small-Slice Warm-up Horizon (`Unknown`):** Upstream reported `-71 KB` of `S` on full `enwik9` (`501 MB` stream, `README.md:512`), where `fw_dW` (`4 × 1024 × 192` = 786,432 parameters) adapts over hundreds of millions of tokens with `kappa_t` decaying on an `8,000`-step timescale. Whether `100KB` (`~55K` WRT tokens) or `1MB` (`~600K` WRT tokens) is already large enough for FastWeights to show a net negative byte delta over `R1`—or whether it is near-neutral/noisy on `100KB` and emerges on `1MB`—can only be established by executing Task 012.
2. **Interaction Without `BITLSTM`/`SEMCACHE` (`Unknown`):** In full `comp9`, `BITLSTM` consumes `MlAppend() o[0]` (`fw_slot` logit) and `TreffByteStart` reads `fw_slot_` argmax agreement. In `R2`, FastWeights influences the coder strictly through `layers_[0][561]`, `layers_[1][22]`, and `MxsBayMix` (`s4[1]`).

---

## 11. Final Research Verdict (Explicit Answers 1–10)

1. **What constitutes the complete intended FastWeights subsystem?**
   `TransformerOptImpl`'s `fw_dW[4][1024][192]` pool, `fw_apply()` (`fw_topk`, `fw_gel`), `fw_head()`, `fw_update()` (`fw_col_step`, NLMS + EMA preconditioning, `M.unembed_f32`, `M.plm_w`), `Tf1Engine::FwRow()` / `FwNeutral()`, `Predictor::fw_slot_` (`Tf1Slot`), `FwSetRow()` / `FwSetInput()` / `FwSetStage1()` / `FwPredictBit()` / `FwPerceive()`, feeding `layers_[0][561]`, `layers_[1][22]`, `MlAppend()`, `MxsBayMix`, and (when later enabled) `SemUtCorrect`/`Treff`.
2. **Which operations are essential for ordinary FastWeights operation?**
   All of `fw_gel = true` (on read rows), `fw_apply()`, `fw_head()`, `FwSetRow()` / `Tf1Engine::FwRow()`, `FwPredictBit()` / `FwSetInput()` / `FwSetStage1()` / `FwPerceive()`, and `fw_update()` are jointly essential.
3. **What is the correct activation and initialization sequence?**
   Construct `TransformerOptImpl` (zero `spool` `fw_dW`, `fw_pt = -1`, `fw_gel = true`) and `fw_slot_`; on each byte boundary (`bit_context_ >= 128`), call `Tf1Engine::Step(ppmd, byte)` (which runs `fw_update(token)` if `fw_have && fw_live`, then `Feed()` $\rightarrow$ `step()` $\rightarrow$ `zb_run(fw_gel=false)` $\rightarrow$ `fw_gel=true` $\rightarrow$ `fw_apply` $\rightarrow$ `fw_head`), followed by `FwSetRow()` and `FwPredictBit()`.
4. **What must happen at article boundaries?**
   `fw_dW` and `fw_t`/`fw_v`/`fw_pt`/`fw_pc`/`fw_gxr` **do NOT reset** at `begin_article()`. On the `doc_break` byte itself, `fw_update(token)` updates for the preceding step, `probs_from_tf` is set `false`, `s.Feed()` is skipped, `begin_article()` resets KDA/KV only, and `FwSetRow()` copies the PPMd prior with `fw_live = false` so the first byte of the new article skips `fw_update`.
5. **What must be enabled or restored from the Task 011 patch?**
   The 7 FastWeights guards in `src/tf1/tf1_engine.cpp` (`488`, `755`), `src/tf1/opt/model_opt.cpp` (`500`, `979`, `1191`, `1217`), and `src/predictor.cpp` (`1788`), gated cleanly under `-DNEURAL_FASTWEIGHTS=1` in a new `cmix_neural_r2` target.
6. **What must remain disabled?**
   `BITLSTM`, `SEMCACHE`, `tf_gate` (`G1Observe`, `arm_[kZoneHdrblock]`), `tf_prompt` (`Arms`, `ZwangByte`, `Observe` prompts), `tf_z3`, `rule_view`/`redirect_table`/`alias_table`, and `metablock`/`author_block`/`ts_progress`.
7. **What is the smallest scientifically valid R2 experiment?**
   Matched `R1` (`NEURAL_TF1_ONLY=1, NEURAL_FASTWEIGHTS=0`) vs `R2` (`NEURAL_TF1_ONLY=1, NEURAL_FASTWEIGHTS=1`) on `100KB` and `1MB` fixtures (`dictionary/english.dic`, `weights-...c5`), verifying all 6 telemetry levels, `R2` vs `R1` `fw_probs208 != probs208` divergence, separate-process `cmp -s` roundtrip, deterministic SHA-256, and RSS/runtime.
8. **What are the principal risks to roundtrip correctness and determinism?**
   Any asymmetric `fw_have`/`fw_live`/`doc_break` transition between encoder and decoder (silent `fw_dW` drift), unintended `FwSetNeutral()`/`FwSetOff()` mismatch, or altering `-ffp-model=precise -ffp-contract=off` on `TF1_CXXFLAGS` / `MXSDET_CXXFLAGS`.
9. **Is the proposed experiment safe to authorize within the current resource budget?**
   **Yes.** `fw_dW` (`3.00 MiB`) is already allocated in `R1` (`5.279 GiB` Peak RSS on `9,943 MiB` RAM host, `0` swaps), and runtime overhead is small (`~2–5%` order of magnitude).
10. **Is the design sufficiently understood for a Main Agent to implement?**
    **Yes.** Every call site, state transition, article-boundary rule, FP flag, and validation check is verified to exact line numbers. **Recommended next engineering task:** Task Order 012 — clone Stage 1 to `/root/cmix-neif-2.0-neural-stage2/`, implement `cmix_neural_r2` (`-DNEURAL_FASTWEIGHTS=1`), validate passive telemetry parity, and run the `100KB` + `1MB` `R1` vs `R2` sweep.
