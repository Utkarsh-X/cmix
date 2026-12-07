# TASK014F — Production Reset-Policy & Screening Diagnostics Implementation

**Branch:** `exp/task014f-production-bitlstm-screen`  
**Upstream Base (`cmix-neif-2.0`):** `35d1957a5074db802fc134126afc77b76d931761`

---

## 1. Production Reset-Policy Patch (`prod_bitlstm_reset_policy.patch`)

Isolated 91-line patch modifying `makefile`, `src/bit_head.h`, `src/transformer.h`, and `src/bit_head.cpp` (`AUX_BUILD=0` production path; R4's `neural_bitlstm_persist.patch` untouched):
- **`BITLSTM_PERIODIC_RESET`** (default `1`): gates the periodic 1,024-bit `s.h`/`s.c` reset loop in `bit_head::Adjust()`.
- **`BITLSTM_RESET_ON_SLOT_SWITCH`** (default `0`): when `1`, zeroes `s.h` and `s.c` inside `Head::NextSlot()` (which propagates into `s.hprev`/`s.cprev` at the `memcpy` before `Forward()`).
- **`makefile`:** adds `PROD_BITLSTM_DEFINES ?=` (default empty) to `BITL_CXXFLAGS`, `TF1_CXXFLAGS`, and `CPPFLAGS_PART-THAT-*` so `P0`/`P1`/`P2` propagate consistently across `prof_gen`, `prof_use`, and `cmix`.

### Verification
- **P0 (`PROD_BITLSTM_DEFINES=""`) vs upstream `cmix` (`AUX_BUILD=0`):** exact SHA-256 identity (`df9c16a40b912feb2edeb6fe0f4fd3ade38bb9b2505116377fc563109260f1fa` == `df9c16a40b912feb2edeb6fe0f4fd3ade38bb9b2505116377fc563109260f1fa`).

---

## 2. Diagnostic Early-Stop & Trace Patch (`prod_screen_diag.patch`)

Isolated 270-line patch disabled by default (`#ifndef PROD_SCREEN_DIAG` -> `0`):
- **`CMX_DUMP_CODER_STREAM=<path>`:** dumps the exact pre-packed coder-input stream (`temp_path`) after `text_start::Pack()` in `RunCompression` and exits cleanly.
- **`CMX_USE_CODER_STREAM=<path>`:** reads an immutable pre-packed coder-input stream directly in `-e` (with `.dict` and `weights-...c5` in cwd), runs `WriteHeaderVocfix`, `dict_article::Verbergen()`, `Predictor`, and `Compress()`.
- **`CMX_STOP_AT=<N>`:** inside `Compress()`, flushes `Encoder::Flush()` after `N` coder-input bytes, records `*output_bytes = ftell(os)`, logs `[CMX_STOP_AT]`, and exits cleanly without packaging `archive9`.
- **`CMX_BITL_TRACE=1`:** passive `stderr` logging (`[BITL_TRACE] init/switch/summary`) counting periodic resets and slot-switch resets without altering any float or coded bit.

### Smoke Test (`synth_coder.bin`, `CMX_STOP_AT=4096`)
- **P0:** `[BITL_TRACE] init slot=0 seq=1024 periodic=1 switch_reset=0`, `[CMX_STOP_AT] input_bytes_consumed=4096 coder_out_bytes=52`, `periodic_resets=1 switch_resets=0`.
- **P1:** `[BITL_TRACE] init slot=0 seq=1024 periodic=0 switch_reset=0`, `[CMX_STOP_AT] input_bytes_consumed=4096 coder_out_bytes=52`, `periodic_resets=0 switch_resets=0`.
- **P2:** `[BITL_TRACE] init slot=0 seq=1024 periodic=0 switch_reset=1`, `[CMX_STOP_AT] input_bytes_consumed=4096 coder_out_bytes=52`, `periodic_resets=0 switch_resets=0`.
