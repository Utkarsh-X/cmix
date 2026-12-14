# TASK015D — Brainfreeze FWK12 Implementation

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK015D` — Brainfreeze FWK12 Transfer and Controlled Ablation  
**Feature Branch:** `exp/task015d-brainfreeze-fwk12`  
**Status:** `IMPLEMENTATION VERIFIED` (`BF_FWK=4` default bit-identical; `BF_FWK=12` isolated via `bf_fwk_range.patch`)

---

## 1. Source Audit & Isolation Design

Pinned upstream Brainfreeze v1.0 (`RileyLeff/cmix-neif-brainfreeze`, commit `d4a1b800d38d66d0ed4509bd6e55ef8bd1553345`) was inspected in an isolated worktree before editing:

1. **`src/tf1/opt/model_opt.cpp:465`:** Defined `static constexpr int FWK = 4;` with `static_assert(DMLP <= 4096 && FWK <= 16, "packed (b<<12)|j fits uint16_t");` at line `1010`. All FastWeights allocations (`fw_sz`), resets (`fw_reset()`), ring buffers (`fw_ring_bj`), and per-block arrays (`fw_h`, `fw_v`, `fw_sq`, `fw_sh`, `fw_pt`, `fw_pc`, `fw_msd`) are parameterized on `FWK`.
2. **`makefile:59, 149`:** `TF1_CXXFLAGS` compiles `src/tf1/opt/model_opt.cpp` without `$(CFLAGS_DEFINES)`. Therefore, `BF_FWK_DEFINES ?=` was added to `makefile` and appended to `TF1_CXXFLAGS` so `BF_FWK` can be set per build target while leaving default builds (`BF_FWK_DEFINES` empty) flag-identical to upstream.

---

## 2. Patch Specification (`bf_fwk_range.patch`)

- **File:** `competitive_architecture_research/bf_fwk_range.patch`
- **Size (LF):** `3,991` bytes
- **LF SHA-256:** `309abb733cf7bb39bf544fe93bdb44670f676815eff25d3bdda6cabae50eed28`
- **Changes:**
  - `makefile`: adds `BF_FWK_DEFINES ?=` and appends `$(BF_FWK_DEFINES)` to `TF1_CXXFLAGS`.
  - `src/tf1/opt/model_opt.cpp`: replaces `static constexpr int FWK = 4;` with:
    ```cpp
    #ifndef BF_FWK
    #define BF_FWK 4
    #endif
      static constexpr int FWK = BF_FWK;
    ```

No other Brainfreeze algorithms, weights (`bf_weights.bin`), preprocessing, mixer, SEMCACHE, BITLSTM, or PPMd settings were altered. Original Brainfreeze v1.0 (`brainfreeze_v1`), frozen `prod_p2_fw12`, `master`, and `research/neif2-task012-history` remain untouched.

---

## 3. Workflow Timeout & Monitor Hardening

To prevent a repeat of the premature `12,600` s (`3.5` h) termination seen on slower runners in `TASK015C`, `.github/workflows/neif2-benchmark.yml` was updated on `exp/task015d-brainfreeze-fwk12`:
- `encode` job `timeout-minutes`: `240` → `295` (`65` minutes margin below GitHub's `360`-minute job limit).
- `ci_run_monitor.py` `--max-wall-s`: `12600` → `16800` (`4h 40m`, retaining `15` minutes below job timeout and `80` minutes below GitHub's `6`-hour limit).
