# TASK012E7 — Option 3 PPMd Implementation Report

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK012E7` (Phase C)  
**Isolated Workspace:** `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd-option3/`  
**Worktree / Branch:** `E:\compress-neif2-task012-history` (`research/neif2-task012-history`)

---

## 1. Build & Patch Provenance

- **Pinned Upstream Base:** `/root/cmix-neif-2.0-src/` (`35d1957a5074db802fc134126afc77b76d931761`)
- **Applied R4 Patch Chain:** `neural_harness.patch`, `neural_tf1_only.patch`, `neural_fastweights.patch`, `neural_bitlstm.patch`, `neural_bitlstm_alpha05.patch`
- **Option 3 Patch:** `ppmd_option3.patch` (`4,463` bytes) modifying ONLY `src/models/ppmd_page.h`, `src/models/ppmd.cpp`, and `src/models/ppmd_page.cpp`:
  - `DYN_KLEMME_KIB = 6815744ULL` (`6.50 GiB`, nominal `deckel = 6.25 GiB`) under `NEURAL_HARNESS`
  - Initial `puf = 64 MiB` (`67,108,864` B) under `NEURAL_HARNESS`
  - Maximum `max_kib = 256 MiB` (`262,144 KiB`) under `NEURAL_HARNESS`
  - Isolated `CMIX_PPMD_PAGE_TRACE=1` stderr trace (`start`, `dyn_setze`, `schluss`), silent when unset.
- **Compiler:** `Ubuntu clang version 18.1.3 (1ubuntu1)` (`Target: x86_64-pc-linux-gnu`)
- **Build Command:** `make CC=clang++-18 cmix_neural_r4 -j4`
- **Resulting Binary:**
  - Path: `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd-option3/cmix_neural_r4`
  - Size: `500,664` bytes
  - SHA-256: `8187831db3dd1ddfd34b2b86eb406b2894b757bb2ff92b35a75713a6e0a8e63f`

---

## 2. Build & Isolation Verification

- **Build Warnings:** `78` warnings in `build_r4_option3.log`, all pre-existing upstream warnings (`-Wunused-private-field`, `-Wunused-function`, `-Wunused-but-set-variable` in `bit_head.cpp:538`); `0` warnings in `ppmd_page.{h,cpp}` or Option 3 changes.
- **Upstream Isolation (`NEURAL_HARNESS` undefined and `NEURAL_HARNESS=0`):**
  - Preprocessor check confirmed `DYN_KLEMME_KIB` resolves to upstream `(0) ? (0) : 10485760ULL`.
  - Both `ppmd_page.cpp` and `ppmd.cpp` compiled cleanly with `NEURAL_HARNESS` undefined and `-DNEURAL_HARNESS=0`.
- **Baseline Preservation:**
  - `/root/cmix-neif-2.0-src/` untouched (`35d1957a...`).
  - Option 2 binary (`/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64/cmix_neural_r4`) verified untouched (`4d11f5b6914e435d1a7ab3a83cc8d0637ec84ccdd55f4ce57e170dc0049a2e1f`).
