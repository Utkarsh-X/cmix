# TASK012E1 — BITLSTM (`BITLSTM32`) STAGE 3 IMPLEMENTATION & BUILD VALIDATION REPORT

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** Task Order `012E1` — `BITLSTM32` Isolated Stage 3 Activation and Build Validation  
**Implementation Workspace:** `/root/cmix-neif-2.0-neural-stage3/`  
**Validation & Evidence Directory:** `/root/cmix-neif-2.0-neural-stage3-validation/`  
**Execution Mode:** Implementation and static build verification only (zero runtime compression/decompression or probe executions)  

---

## 1. Executive Summary

Task Order `012E1` implemented the isolated Stage 3 (`R3`) `BITLSTM32` activation cleanly in `/root/cmix-neif-2.0-neural-stage3/` from the validated Stage 2 (`R2`) baseline using surgical preprocessor-gated edits across strictly **4 files** (`src/transformer.h`, `src/bit_head.h`, `src/bit_head.cpp`, and `makefile`) under the compile-time guard `NEURAL_BITLSTM`.

- **`R2` Control Reproduction (`NEURAL_BITLSTM=0`):** Built `/root/cmix-neif-2.0-neural-stage3/cmix_neural_r2` (`444,344` B, `SHA-256 = 3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea`), **100% bit-identical** to Stage 2's production `cmix_neural_r2` binary and producing an identical `3,498`-line linker map (`cmix_r2.map`).
- **`R3` Experimental Build (`NEURAL_BITLSTM=1`):** Built `/root/cmix-neif-2.0-neural-stage3/cmix_neural_r3` (`499,896` B, `SHA-256 = 118b1afd3f567e272c5dda5ab82e660b50b778ffebc0f40cdae60170e5715604`) cleanly with `-DAUX_BUILD=1 -DNEURAL_HARNESS=1 -DNEURAL_TF1_ONLY=1 -DNEURAL_FASTWEIGHTS=1 -DNEURAL_BITLSTM=1`, direct Text-1 **Slot 1** initialization (`s.slot = 1`, `32` cells, `82` active inputs padded to `inw = 88`), and disabled Slot `0`/`2` zone switching.
- **Static Verification Scope:** Linker map (`cmix_r3.map`), ELF section layout, preprocessed AST checks (`clang++-18 -E`), and `#error` guard compilation tests confirm BITLSTM symbol emission, Slot 1 loading (`LoadBlob`, `kBlobW`), preserved `82 -> 88` input geometry and `n1 = 39`, preserved TF1/FastWeights paths, and preserved disabled status of `SEMCACHE`, `CoderGate` (`kZoneNone`), `CoderPrompt`, `CoderZ3`, and `enwik9` metadata automata. No compression, decompression, or inference runtime probe was executed in this task.

**Final Verdict:** **`PASS — ISOLATED BITLSTM BUILD VALIDATED`**

---

## 2. Immutable Baseline Verification

Verified before editing and re-verified after final build verification:

| Baseline Asset | Path | Status / Identifier | SHA-256 / Hash |
|---|---|---|---|
| **Pinned Upstream Repo** | `/root/cmix-neif-2.0-src/` | Clean (`git status -s = ""`), commit `35d1957a5074db802fc134126afc77b76d931761` | Tree `0084a8876b81e7eac41903337dbb8b4762f0e6c7` |
| **Stage-0 Production Binary** | `/root/cmix-neif-2.0-neural/cmix_neural` | `480,248` B, untouched | `5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe` |
| **Stage-1 Production `R1`** | `/root/cmix-neif-2.0-neural-stage1/cmix_neural_r1` | `433,080` B, untouched | `aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8` |
| **Stage-2 Production `R2`** | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r2` | `444,344` B, untouched | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` |
| **Stage-2 `weights-...c5`** | `/root/cmix-neif-2.0-neural-stage2/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` B, preserved in Stage 3 | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |
| **Dictionary** | `/root/cmix-neif-2.0-src/dictionary/english.dic` | `520,804` B, preserved in Stage 3 | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |

Stage-2 workspace `/root/cmix-neif-2.0-neural-stage2/` and `/root/cmix-neif-2.0-neural-stage2-validation/` were never modified (`cmix_neural_r2` binary and `git status` preserved byte-for-byte).

---

## 3. Workspace Isolation

Created dedicated Stage 3 directories cleanly from `/root/cmix-neif-2.0-neural-stage2/`:
- **Implementation Workspace (`/root/cmix-neif-2.0-neural-stage3/`):** Cloned via `cp -a` from `/root/cmix-neif-2.0-neural-stage2/` with prior Stage-2 build products/reports removed (`TASK012B_*`, `results`, `stage2_artifacts`, `cmix_neural_*`, `cmix.map`, `neural_fastweights.patch`). Pre-edit `diff -rq` against Stage 2 confirmed zero source/makefile divergence and identical initial Git state (`14` Stage-2 modified files).
- **Validation Directory (`/root/cmix-neif-2.0-neural-stage3-validation/`):** Contains `build_logs/`, `manifests/`, `neural_bitlstm.patch`, `TASK012E1_BUILD_RESULTS.csv`, `TASK012E1_BITLSTM_STAGE3_IMPLEMENTATION_REPORT.md`, and `TASK012E1_INTEGRITY_MANIFEST.md`.

---

## 4. Implementation Changes

Strictly **4 files** were modified (`4,744` B, `127`-line incremental diff in `neural_bitlstm.patch`); `diff -rq` vs `/root/cmix-neif-2.0-neural-stage2/src` confirmed zero edits to any other source file:

1. **`src/transformer.h`** (`1` hunk):
   - Added default `#ifndef NEURAL_BITLSTM #define NEURAL_BITLSTM 0 #endif`.
   - Added compile-time `#error` guard requiring `NEURAL_HARNESS=1 && NEURAL_TF1_ONLY=1 && NEURAL_FASTWEIGHTS=1` whenever `NEURAL_BITLSTM=1`.
2. **`src/bit_head.h`** (`1` hunk):
   - Added `#ifndef NEURAL_BITLSTM #define NEURAL_BITLSTM 0 #endif` and `#if NEURAL_BITLSTM && !NEURAL_HARNESS` `#error` guard.
   - Changed suppression condition from `#if NEURAL_HARNESS` to `#if NEURAL_HARNESS && !NEURAL_BITLSTM`, so `R2` (`NEURAL_BITLSTM=0`) preserves `Enabled()=false, AuxOff()=true`, while `R3` (`NEURAL_BITLSTM=1`) sets `Enabled()=true` and `AuxOff() = vocab_frozen::g_aux` (`false` at `CMIX_NEURAL_VOCAB=208`).
3. **`src/bit_head.cpp`** (`5` surgical hunks):
   - **`Init()` (`line 915+`):** Added `#if NEURAL_BITLSTM` `s.slot = 1;` before `s.Build()`.
   - **`Head::Build()` (`line 602`):** Changed `if (SlotHas(0)) LoadBlob();` to `#if NEURAL_BITLSTM` `if (SlotHas(slot)) LoadBlob();` `#else` `if (SlotHas(0)) LoadBlob();` `#endif`.
   - **`Adjust()`, `Head::NextSlot()` (`lines 440, 640, 962`):** Guarded `NextSlot()` declaration/definition and the `Adjust()` `s.slot == 0` / `tf_gate::ctx` zone-switching block (`seen3`, `ctx.zone == 3u`, `ctx.pages >= 143227`, `NextSlot()`) with `#if !NEURAL_BITLSTM`, eliminating both any `Slot 0` trap and any path to `Slot 2` without adding unused-function compiler warnings.
4. **`makefile`** (`2` hunks):
   - Added `cmix_neural_r3` to `.PHONY` and defined target `cmix_neural_r3` mirroring `cmix_neural_r2` plus `-DNEURAL_BITLSTM=1` on `CPPFLAGS_PART-THAT-CAN-BE-SLOW`, `CPPFLAGS_PART-THAT-SHOULD-BE-FAST`, `CPPFLAGS_PART-THAT-IS-COLD`, `TF1_CXXFLAGS`, and `BITL_CXXFLAGS` (`bit_head.cpp` remains compiled without `-flto`, with `-ffp-model=precise -ffp-contract=off`).

`src/predictor.cpp`, `src/coder/encoder.cpp`, `src/coder/decoder.cpp`, `src/mixer/*`, `src/tf1/*`, `src/bit_head_weights.h`, and `src/runner.cpp` were **not** modified.

---

## 5. Direct Slot 1 Initialization

Under `NEURAL_BITLSTM=1`:
1. **`s.slot` Assignment:** `bit_head::Init()` sets `s.slot = 1`, `s.prev_bit = 0.5f`, `s.hid_byte = ~0ULL` prior to `s.Build()`. Under `R2` (`NEURAL_BITLSTM=0`), `s.slot` stays `0`.
2. **Slot 1 Blob Loading:** `Head::Build()` evaluates `if (SlotHas(slot)) LoadBlob();`, where `SlotHas(1)` reads `kBlobTafelN[1] = 22426 != 0` (`src/bit_head_weights.h:3098`). `LoadBlob()` reads `kSlotOff[1] = 2561`, `kSlotH[1] = 32` (`cells = 32`), and `kSlotCols[1]` (`0xff` × 10 + `0x03`, enabling all `82` bits `0..81`), unpacking all `11,009` BF16 weights for Slot 1 (`32*82 + 32 + 4096 + 4096 + 128 + 32 + 1 = 11,009`) into `fp32`.
3. **Recurrent Reset & Non-Switching:** `h`, `c`, `hprev`, `cprev` start zeroed via `Alloc()` (`std::calloc`) and zero on every `nbuf == 0` (`1024`-bit window). Slot 0 and Slot 2 transitions are compiled out (`#if !NEURAL_BITLSTM`), keeping `CoderGate` inert at `kZoneNone` (`tf_gate::ctx = {0, 0, 0}`) with zero dependence on `ctx.zone == 3` or metablock transitions.

---

## 6. Input Geometry Preservation

All Stage 2/3 BITLSTM feature indices and padding boundaries remain intact (`bit_head.cpp:321-351`):
- **`nin = 81`:** Feature count *excluding* `prev_bit` (`n1keep(37) + kBaseExtra(12) + nsse(0) + nhid(32) + ntf(0) + nzone(0) = 81`, guarded by `static_assert` at `bit_head.cpp:495`).
- **Active Vector Length = `82` (`x[0..81]`):**
  - `x[0..36]` (`37` cols): `stage1[1..38]` excluding col `0` and `kBposCol=23` (covering `mixer_0_[1..19]` `19` cols, `fxcm` `1` col, `tf1_slot` `1` col, `FwSetStage1` `1` col, `MlPath` `6+4+1=11` cols, and zero-filled `SemAppend` `4` cols `x[33..36]`).
  - `x[37]`: `m1raw` (`end_z_`).
  - `x[38..40]`: `t / 12.203f`, `(t / 12.203f)^2`, `Sgn(t)`.
  - `x[41..48]`: 8-hot intra-byte bit position from `stage1[23]`.
  - **`x[49]` (`kPrev = 49`):** `s.prev_bit` (`0.5f` initially, else prior coded bit).
  - **`x[50..81]` (`kHid = 50`, `nhid = 32`):** `hidC[0..31]` = fixed Rademacher projection (`hidP[32x192] * Tf1Engine::LastHidden()[192]`), recomputed when `(s.i >> 3) != s.hid_byte`.
- **Padded Width `inw = 88` (`((nin + 1) + 7) & ~7 = (82 + 7) & ~7 = 88`):** `x[82..87]` remain zero-padded for 8-float AVX2 alignment (`DotPadded`), matching `kSlotCols[1]` bits `0..81`.
- **`n_stage1 == 39` (`Head::n1 = 22 + 13 + 4 = 39`):** Preserved identically by `Predictor::Predict()` (`AddMixers()`, `MlAppend()`, `SemAppend()`).
- **Frozen Inference Semantics:** `Head::frozen = 1`, `Head::prec = 0`, BF16 -> `fp32` unpacked at init, FP32 AVX2/FMA kernels intact with zero backward/TBPTT/Adam learning paths active.

---

## 7. TF1 and FastWeights Compatibility

- **`src/tf1/` & `src/predictor.cpp` Untouched:** Exact Stage-2 `TF1_CXXFLAGS` plus `-DNEURAL_BITLSTM=1` compiled the exact unmodified Stage 2 `TF1` and `FastWeights` code.
- **Unaltered Feature & Update Topology:** `Predictor::bitl_hid_` still points to `tf1_engine_->LastHidden()` (`192` floats), `FwSetStage1` (`stage1[22]`) and `MlPath` (`stage1[24..34]`) remain intact, and `bit_head::Adjust()`/`Observe()` remain outside `Predictor::Perceive()`, `Tf1Engine::Step()`, and `FwPerceive()`.

---

## 8. Disabled Component Verification

Static symbol/linker-map and source inspection confirms zero activation changes to disabled subsystems:
- **`SEMCACHE`:** `SemCorrect()` and `SemLearn()` remain absent from `cmix_r3.map` (`count = 0`), and `SemByteStart(int)` shrinks to an identical `1`-byte `ret` no-op stub. `SemAppend` stays passive zero-fill on `x[33..36]`.
- **`CoderGate` (`kZoneNone`):** Unmodified Stage-2 `tf1_gate.cpp` stubs retained (`tf_gate::ctx` held at `{0, 0, 0}`, `CoderGate::Observe` = identical `0x11`-byte ICF stub in `R2` and `R3`).
- **`CoderPrompt`, `CoderZ3`, `enwik9` automata:** `tf_prompt::*` and `tf_z3::*` retain identical Stage-2 stub layout (`R2_map` counts `16` and `7` == `R3_map` counts `16` and `7`, with `PieceCut()` = `1` B and `Take*`/`TakePrefix` = `3` B), and `-DAUX_BUILD=1` remains unchanged across all compile groups.

---

## 9. Build Configuration

- **Compiler / Linker:** `Ubuntu clang version 18.1.3 (1ubuntu1)` / `Ubuntu LLD 18.1.3 (compatible with GNU linkers)` (`-fuse-ld=lld-18`).
- **Build Command:** `make -f makefile clean` followed by `make -f makefile CC=clang++-18 CFLAGS_DEFINES="-DSEED=923 -DUPDATE_LIMIT=3000" -j16 <target>`.
- **`BITL_CXXFLAGS` (`src/bit_head.cpp` -> `bit_head.o`):**
  - `-O3 -m64 -std=c++17 -march=x86-64-v3 -mtune=znver2 -fno-pie -fno-direct-access-external-data -fno-rtti -fvisibility=hidden -ffp-model=precise -ffp-contract=off -fno-math-errno -fno-builtin -fno-threadsafe-statics -fno-exceptions -fno-unwind-tables -fno-asynchronous-unwind-tables -fdata-sections -ffunction-sections -Wall -Wno-unused-variable -fno-c++-static-destructors` + `-DNEURAL_HARNESS=1 -DNEURAL_TF1_ONLY=1 -DNEURAL_FASTWEIGHTS=1` (`R2`) or `+ -DNEURAL_BITLSTM=1` (`R3`), **without `-flto`**.
- **Compiler Warnings (`R2` vs `R3`):** Both `build_r2.log` and `build_r3.log` emitted identical **`78`** total warnings (`0` new warnings; `bit_head.cpp` retains only the `2` pre-existing unused-variable warnings on `want`/`have` inside `msg_stop(44)` at line `538`).
- **Compile-Time `#error` Guard Tests (`clang++-18 -fsyntax-only`):** All `4` illegal combinations failed with `rc = 1` (`NEURAL_BITLSTM=1` without `NEURAL_HARNESS`, `NEURAL_TF1_ONLY`, or `NEURAL_FASTWEIGHTS`).

---

## 10. `R2` Binary Reproduction

| Metric | Expected Stage-2 `R2` | Stage-3 Built `R2` (`cmix_neural_r2`) | Match |
|---|---:|---:|---|
| Exit Code | `0` | `0` (`17.63 s`) | PASS |
| Binary Size | `444,344` B | **`444,344` B** | **Exact** |
| **SHA-256** | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` | **`3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea`** | **Bit-identical** |
| Linker Map (`cmix_r2.map`) | `433,489` B (`3,498` lines) | `433,489` B (`3,498` lines, diff empty) | **Bit-identical** |

---

## 11. `R3` Binary Verification

- **Artifact:** `/root/cmix-neif-2.0-neural-stage3/cmix_neural_r3`
- **Build Exit / Wall:** `0` / `21.83 s`
- **Binary Size / SHA-256:** **`499,896` B** / **`118b1afd3f567e272c5dda5ab82e660b50b778ffebc0f40cdae60170e5715604`** (`+55,552` B over `R2`)
- **ELF Section Comparison (`readelf -S`, `R2 -> R3`):**
  - `.rodata`: `0x4970` -> `0x109f0` (`+49,280` B, dominated by `kBlobW` `0xc006` B + `kSlotOff` `0xc` + `kSlotH` `0x3` + `kSlotCols` `0x21` + `LoadBlob::n` `0x1c`)
  - `.text`: `0x526b3` -> `0x53e83` (`+6,096` B, containing `bit_head::Init`, `SetAux`, `SetTf`, `SetZone`, `Adjust`, `Observe`, and `Head::LoadBlob`)
  - `.data`: `0x128` -> `0x128` (`0` B)
  - `.bss`: `0x89c73b0` -> `0x89c7670` (`+704` B, `g_init_done` `1` B + `g_head` `672` B)

---

## 12. Static Validation Results

1. **Linker Map Symbol Presence (`cmix_r2.map` vs `cmix_r3.map`):**
   - `R2_map`: `0` occurrences of `bit_head::Init`, `Adjust`, `Observe`, `SetAux`, `SetTf`, `SetZone`, `Head::LoadBlob`, `kBlobW`.
   - `R3_map`: linked live occurrences of `bit_head::Init()` (`0x32f`), `SetAux` (`0x16`), `SetTf` (`0x16`), `SetZone` (`0x8`), `Adjust` (`0x1255`), `Observe` (`0x2d`), `Head::LoadBlob` (`0x107`), `kBlobW` (`0xc006`), `kSlotOff`, `kSlotH`, `kSlotCols`, `g_init_done`, `g_head`.
   - `NextSlot`, `BackwardWindow`, and `FinishGroup`: **`0`** in both `R2` and `R3`.
2. **Preprocessed AST Verification (`clang++-18 -E -P` on `src/bit_head.cpp`):**
   - `R2` (`NEURAL_BITLSTM=0`): `Enabled() { return false; }`, `AuxOff() { return true; }`, `SlotHas(0)) LoadBlob();`, `s.slot = 1;` absent, `NextSlot` present.
   - `R3` (`NEURAL_BITLSTM=1`): `Enabled() { return true; }`, `AuxOff() { return vocab_frozen::g_aux; }`, `s.slot = 1;`, `SlotHas(slot)) LoadBlob();`, and `NextSlot` / `tf_gate::ctx.zone` / `tf_gate::ctx.pages` **completely absent** (`[]`).
3. **Runtime Execution Compliance:** Strictly **0** runtime executions (`cmix_neural_r2` and `cmix_neural_r3` were never invoked). Static verification proves binary/code presence only and does **not** claim runtime inference or compression efficacy.

---

## 13. Deviations and Unresolved Issues

1. **Both Slot `0` and Slot `2` Switching Branches Guarded under `#if !NEURAL_BITLSTM`:** In addition to the Slot `0` switch (`s.slot == 0`), the `s.slot == 1 -> 2` check (`tf_gate::ctx.pages >= 143227`) and `Head::NextSlot()` declaration/definition were wrapped under `#if !NEURAL_BITLSTM`. Because `ctx.pages == 0` under `kZoneNone`, both behaviors are equivalent in `R3`, while guarding `NextSlot` eliminates unused-function compiler warnings and guarantees Slot 2 is statically unreachable.
2. **Unresolved Runtime Questions (Deferred to `012E2`):** Runtime lockstep parity (`.p32`/bit-exact roundtrip), actual BITLSTM prediction delta with zeroed SEMCACHE columns (`x[33..36] == 0.0f`), memory footprint delta (`~73.6 KiB`), and wall-time impact remain unmeasured until an authorized runtime task (`012E2`).

---

## 14. Final Verdict

**Verdict:** **`PASS — ISOLATED BITLSTM BUILD VALIDATED`**

Stage 3 `R2` is bit-identical to Stage 2, Stage 3 `R3` compiles cleanly with strictly 4 isolated file changes, and all compile-time guards, Slot 1 initialization, `82 -> 88` input geometry, disabled-component boundaries, and upstream/Stage-2 immutability invariants pass static verification. Advancing to a subsequent controlled runtime validation task (`Task 012E2`, **not started here**) is justified.
