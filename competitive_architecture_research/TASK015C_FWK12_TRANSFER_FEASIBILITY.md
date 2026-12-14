# TASK015C — FWK12 Transfer Feasibility Audit (Brainfreeze v1.0)

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK015C` — Phase 4 Read-Only Compatibility Audit  
**Target Source:** `RileyLeff/cmix-neif-brainfreeze` (`v1.0`, commit `d4a1b800d38d66d0ed4509bd6e55ef8bd1553345`)  
**Status:** `FWK12 TRANSFER FEASIBLE (READ-ONLY AUDIT — NOT IMPLEMENTED)`

---

## 1. Objective & Scope

Audit Brainfreeze v1.0's FastWeights implementation in `src/tf1/opt/model_opt.cpp` to determine whether expanding FastWeights from `FWK = 4` (blocks 12–15) to `FWK = 12` (blocks 4–15, matching `prod_p2_fw12`) is compatible with Brainfreeze's weights, arrays, memory ceiling, and encoder/decoder symmetry, and whether it can be isolated behind a compile-time flag. No Brainfreeze source changes were implemented in `TASK015C`.

---

## 2. Source Audit Findings (`src/tf1/opt/model_opt.cpp`)

1. **Compile-time parameterization:**
   - Line 465 defines `static constexpr int FWK = 4;`, `DMLP = 1024`, `D = 192`.
   - Line 1010 explicitly enforces:
     `static_assert(DMLP <= 4096 && FWK <= 16, "packed (b<<12)|j fits uint16_t");`
   - Thus `FWK = 12` is natively anticipated by the packed index layout (`(b << 12) | j` in `uint16_t`).
2. **Array dimensions & reset lifecycle:**
   - `fw_sz`, `fw_reset()`, `fw_ring_bj[FWR][FWK * FW_TOPK]`, and per-block state vectors (`fw_h`, `fw_v`, `fw_sq`, `fw_sh`, `fw_pt`, `fw_pc`, `fw_msd`) are parameterized on `FWK`.
   - `BankFwPriorAdd` operates strictly on `D = 192` final-layer representations (`M.plm_w`) and is independent of `FWK`.
3. **Model & weight compatibility:**
   - `bf_weights.bin` (`3,223,848` bytes) contains static pretrained transformer weights; FastWeights (`spool` / `fw_dW`) are online-adapted state initialized to zero at startup. Expanding `FWK` from `4` to `12` requires **zero** weight-file format changes or retraining.
4. **Encoder / decoder symmetry:**
   - FastWeights updates are deterministic functions of the token/bit stream and identical compile-time `FWK` constant; encoder and decoder run the exact same `model_opt.cpp` update path.
5. **Additional memory requirement:**
   - `fw_dW` increases by `8 * DMLP * D * sizeof(float)` = `8 * 1024 * 192 * 4` = **`6,291,456` bytes (`6.0` MiB)**.
   - `fw_ring_bj` and auxiliary per-block arrays add `< 0.3` MiB (e.g., `32 KiB` for `fw_ring_bj`).
   - Total incremental RAM is **`~6.3` MiB**, well within the `15 GiB` runner ceiling (Brainfreeze v1.0 peaked at `~9.69` GiB `VmRSS` at `35 MB`).
6. **Compile-time isolation:**
   - Cleanly isolatable behind `#ifndef BF_FWK` / `#define BF_FWK 4`, leaving `BF_FWK=4` bit-identical to `brainfreeze_v1` and enabling `BF_FWK=12` as an isolated treatment in a future task.

---

## 3. Verdict

`FWK12 TRANSFER FEASIBLE`: Brainfreeze v1.0 already parameterizes FastWeights on `FWK` with an explicit `FWK <= 16` static assertion, requires zero weight changes, preserves encoder/decoder symmetry, adds only `~6.3` MiB RSS, and can be cleanly gated behind `BF_FWK`.
