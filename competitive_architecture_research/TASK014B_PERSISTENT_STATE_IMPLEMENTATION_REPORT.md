# TASK014B — Isolated Persistent BITLSTM State Implementation Report (Phase B)

**Branch:** `exp/task014b-bitlstm-persistent`  
**Patch:** `competitive_architecture_research/neural_bitlstm_persist.patch`  
**Control Binary Target:** `cmix_neural_r4` (`NEURAL_BITLSTM_PERSIST_STATE=0`, default)  
**Treatment Binary Target:** `cmix_neural_r4_bitl_persist` (`-DNEURAL_BITLSTM_PERSIST_STATE=1`)

---

## 1. Implementation Summary

Created `competitive_architecture_research/neural_bitlstm_persist.patch` (72 lines) on top of the R4 patch stack (`neural_harness.patch`, `neural_tf1_only.patch`, `neural_fastweights.patch`, `neural_bitlstm.patch`, `neural_bitlstm_alpha05.patch`, `ppmd_option3.patch`):

1. **`src/bit_head.h` & `src/transformer.h`:**
   - Default `#define NEURAL_BITLSTM_PERSIST_STATE 0`.
   - Compile-time dependency guard:
     ```cpp
     #if NEURAL_BITLSTM_PERSIST_STATE && !NEURAL_BITLSTM
     #error "NEURAL_BITLSTM_PERSIST_STATE=1 requires NEURAL_BITLSTM=1"
     #endif
     ```
2. **`src/bit_head.cpp`:**
   - Wrapped the periodic 1,024-bit `s.h` / `s.c` reset loop in `bit_head::Adjust()` with `#if !NEURAL_BITLSTM_PERSIST_STATE ... #endif`.
   - Preserved `Head::Build()` `std::calloc` zero initialization at bit 0, `s.slot = 1` lock, `alpha = 0.50`, `s.nbuf` wrapping (`0..1023`), and all TF1, FastWeights, and Option 3 PPMd behavior.
3. **`makefile`:**
   - Added `cmix_neural_r4_bitl_persist` to `.PHONY` and defined the target with identical flags to `cmix_neural_r4` plus `-DNEURAL_BITLSTM_PERSIST_STATE=1`.

---

## 2. Verification Results (Isolated Build in `/root/task014b_build`)

### 2.1 Compile-Time Dependency Guards
- `clang++-18 -std=c++17 -fsyntax-only -DAUX_BUILD=1 -DNEURAL_HARNESS=1 -DNEURAL_BITLSTM=0 -DNEURAL_BITLSTM_PERSIST_STATE=1 src/bit_head.cpp` -> **failed as expected** with `src/bit_head.h:131:2: error: "NEURAL_BITLSTM_PERSIST_STATE=1 requires NEURAL_BITLSTM=1"`.
- `clang++-18 -std=c++17 -fsyntax-only -DAUX_BUILD=1 -DNEURAL_HARNESS=1 -DNEURAL_TF1_ONLY=1 -DNEURAL_FASTWEIGHTS=1 -DNEURAL_BITLSTM=0 -DNEURAL_BITLSTM_PERSIST_STATE=1 src/predictor.cpp` -> **failed as expected** with `src/transformer.h:192:2: error: "NEURAL_BITLSTM_PERSIST_STATE=1 requires NEURAL_BITLSTM=1"` and `src/bit_head.h:131:2: error: "NEURAL_BITLSTM_PERSIST_STATE=1 requires NEURAL_BITLSTM=1"`.

### 2.2 Clean Builds (`clang++-18 -flto`)
- **Control (`cmix_neural_r4`):** built cleanly; `500,664` bytes; SHA-256 `8187831db3dd1ddfd34b2b86eb406b2894b757bb2ff92b35a75713a6e0a8e63f`.
- **Treatment (`cmix_neural_r4_bitl_persist`):** built cleanly; `500,216` bytes (`-448` bytes from elided periodic reset loop); SHA-256 `6daaa1bdbbfa84722aca379697a68f94b6f1e2983b008c83eb272655861f01d4`.
- **Linker map (`cmix.map`):** `28` `bit_head` symbol references present in `r4_persist/cmix.map`.

---

## 3. Next Step

Extend `.github/workflows/neif2-benchmark.yml` on `exp/task014b-bitlstm-persistent` to support the `opt3_bitl_persist` variant alongside `opt3` control, and execute the remote GitHub Actions ablation suite (`100 KB`, `1 MB`, `10 MB`).
