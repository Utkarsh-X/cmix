# TASK014B — R4 BITLSTM Recurrent-State Lifecycle Audit

**Branch:** `exp/task014b-bitlstm-persistent`  
**Base Checkpoint:** `c130294c82e5837742179f4585ccb91f7fa4a88b` (`research/neif2-task012-history`)  
**Upstream Reference:** `cmix-neif-2.0` (`35d1957a5074db802fc134126afc77b76d931761`) and `ex-girlfriend-2.0` (`BITL_SEQ=0`)  
**Phase A Independent Review:** `TASK014B Lifecycle Challenge Reviewer` (`490a6ba8-57ab-4e06-90d3-8ed3859660a1`) — **GO for Phase B**

---

## 1. Objective

Verify the complete BITLSTM recurrent-state (`h`, `c`, `hprev`, `cprev`) lifecycle under the current R4 configuration (`NEURAL_HARNESS=1`, `NEURAL_TF1_ONLY=1`, `NEURAL_FASTWEIGHTS=1`, `NEURAL_BITLSTM=1`, `NEURAL_BITLSTM_ALPHA_HALF=1`) and determine whether disabling the periodic 1,024-bit hidden-state reset (`-DNEURAL_BITLSTM_PERSIST_STATE=1`) is safe, deterministic, encoder/decoder-symmetric, and isolated from all other components.

---

## 2. R4 BITLSTM State Lifecycle Trace

### 2.1 Initialization (`bit_head::Init` & `Head::Build`)
- **Callers:** `Encoder::Encoder` (`src/coder/encoder.cpp:11-14`) and `Decoder::Decoder` (`src/coder/decoder.cpp:7-10`) perform identical registration (`SetAux`, `SetTf`, `SetZone`) and call `bit_head::Init()`.
- **Slot lock:** Under `NEURAL_BITLSTM=1` (`neural_bitlstm.patch`), `Init()` sets `s.slot = 1` (`bit_head.cpp:924-927` in R4 tree) before calling `s.Build()`.
- **Zero initialization:** `Head::Build()` allocates `h`, `c`, `hprev`, `cprev` via `Alloc(C)` (`std::calloc((size_t)n > 0 ? (size_t)n : 1, sizeof(float))`), guaranteeing `+0.0f` on IEEE-754 at bit 0 (`s.i == 0`).
- **Weights:** `LoadBlob()` writes only `{win, bin, wih, whh, bg, wout, &bout}` from `kBlobW + kSlotOff[1]` (`32` cells, `82` inputs) and does not touch `h`, `c`, `hprev`, or `cprev`.

### 2.2 Slot Switching & Boundary Resets
- `Head::NextSlot()` is completely compiled out under `#if !NEURAL_BITLSTM` (`bit_head.cpp:441-443, 646-655` in R4 tree).
- The zone/page slot-switch trigger block in `bit_head::Adjust()` (`tf_gate::ctx.zone == 3u`, `tf_gate::ctx.pages >= 143227`, `if (s.trig != 0 && s.nbuf == 0) s.NextSlot();`) is likewise compiled out under `#if !NEURAL_BITLSTM` (`bit_head.cpp:974-983` in R4 tree).
- **Finding:** R4 has **no** slot switches and **no** article, page, or document boundary resets of `s.h` or `s.c`.

### 2.3 Per-Bit Forward / Update / Periodic Reset (`Adjust` & `Observe`)
- **Callers:** `Encoder::Encode` (`src/coder/encoder.cpp:32-73`) and `Decoder::Decode` (`src/coder/decoder.cpp:27-75`) invoke `bit_head::Adjust(...)` and `bit_head::Observe(bit)` under identical guards (`Enabled() && !AuxOff() && !MetaOff() && !p_->AdepthSkipped()`, skipping `ChrForced()`).
- **Periodic reset:** In `Adjust()`, the sole recurrent-state reset after `Build()` is (`bit_head.cpp:987-990` in R4 tree; `973-976` in upstream base):
  ```cpp
  if (s.seq > 0 && (s.tbptt ? (s.nbuf == 0)
                            : ((s.i % (unsigned long long)s.seq) == 0))) {
    for (int r = 0; r < s.cells; ++r) { s.h[r] = 0.0f; s.c[r] = 0.0f; }
  }
  ```
- **Recurrence step:** `Adjust()` then copies `s.h` -> `s.hprev` and `s.c` -> `s.cprev` (`std::memcpy`), runs `s.Forward()`, clamps `s.delta` to `[-s.clamp, s.clamp]`, applies `d *= 0.5f` (`NEURAL_BITLSTM_ALPHA_HALF=1`), and returns quantized `pnew = Sigmoidf(t + d)`.
- **Window & bit counter (`Observe`):** `s.frozen` is `static constexpr int frozen = 1` and `s.wlen = 1024`. In `Observe(bit)`, `++s.nbuf; if (s.nbuf >= s.wlen) { if (!s.frozen) s.BackwardWindow(); s.nbuf = 0; }`, and `s.i = s.i + 1`. TBPTT window buffers are not allocated (`if (tbptt && !1)`).

---

## 3. Comparison with Ex-Girlfriend 2.0 (`BITL_SEQ=0`)

In `/root/ex-girlfriend-2.0-src/src/bit_head.cpp`, `PORT_CMX_MEAS` replaces the reset condition with:
```cpp
bool cmx_switch = false;
if (s.trig != 0 && s.nbuf == 0) { s.NextSlot(); cmx_switch = true; }
const long long cmx_seq = cmx_meas::g_bitl_seq;
const bool cmx_reset = cmx_seq == 1024
    ? (s.seq > 0 && (s.tbptt ? (s.nbuf == 0) : ((s.i % (unsigned long long)s.seq) == 0)))
    : (cmx_switch || (cmx_seq > 0 && (s.i % (unsigned long long)cmx_seq) == 0));
```
When `BITL_SEQ=0` in Ex-Girlfriend 2.0, `cmx_reset` becomes `cmx_switch` (reset only on slot switches). Because R4 locks `s.slot = 1` and compiles out `NextSlot()`, disabling the periodic reset via `#if !NEURAL_BITLSTM_PERSIST_STATE` in R4 is the exact functional equivalent of `BITL_SEQ=0` on Slot 1: `s.h` and `s.c` start at `0.0f` on bit 0 via `calloc` and persist across the entire stream to EOF.

---

## 4. Safety, Determinism, and Numerical Stability

1. **Bit-0 initialization:** Guaranteed `+0.0f` via `std::calloc` in `Head::Build()`; skipping the periodic reset at `s.i == 0` preserves identical bit-0 state.
2. **Side-effect isolation:** `s.nbuf` continues wrapping `0..1023` cleanly; `s.i` is only used for the bit-0 `n_stage1` check and `s.i >> 3` `hidC` byte-cache (`kFeatSse` is `0`). TF1, FastWeights, `alpha=0.50`, and Option 3 PPMd are untouched.
3. **Encoder/decoder symmetry:** `Adjust` and `Observe` are called identically in `encoder.cpp` and `decoder.cpp`, and `bit_head.cpp` is compiled deterministically (`-ffp-model=precise -ffp-contract=off`).
4. **Numerical boundedness:** In `Head::Forward()`, `|vf| <= 1.0f` and `|vi * vg| <= 1.0f`, so `|c[r]| <= 8e7` over 80M bits (10 MB), far below `FLT_MAX`. `Exp8` clamps inputs to `[-88.37626f, +88.37626f]`, so `Tanh8(cn)` saturates cleanly to `±1.0f` with zero risk of `NaN` or `Inf`.
5. **Quality hypothesis to test:** Because Slot 1 weights were trained offline with `seq = 1024` resets, persistent state may either help (long-range bit context) or drift/saturate cells with `vf ≈ 1`. Phase B & C will measure the net effect empirically.

---

## 5. Phase A Decision

**GO** — Proceed to Phase B (`neural_bitlstm_persist.patch` implementation, compile-guard verification, and control parity check).
