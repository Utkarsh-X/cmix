# TASK015C — Independent Review Report

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK015C` — Brainfreeze v1.0 Reproduction and Controlled Head-to-Head Screen  
**Reviewer:** `TASK015C Independent Reviewer` (Subagent `e380879b-ad3b-458f-bcdc-481b8eca3463`)  
**Audited Commit:** `d6d72db6fd562ca05925c15beb61e42cbbd17b08` on `exp/task015c-brainfreeze-screen`  
**Verdict:** `PASS` (minor text discrepancy in `TASK015C_BRAINFREEZE_BUILD_AND_PROVENANCE.md` fixed in follow-up commit)

---

## 1. Scope & Verification Summary

1. **Deliverables & Raw CI Artifact Cross-Check (`VERIFIED`):**
   - All byte counts, SHA-256 digests, wall times, `VmRSS`, `VmHWM`, `RssShmem`, `VmSwap`, `time_v_majflt`, `sys_swap_delta_pages`, `ppmpage_allocated_bytes`, exit codes, termination reasons, and runner CPU/kernel strings across all 6 `TASK015C_*` deliverables match the raw CI artifacts in `ci_015c_prep`, `ci_015c_10m` (`49160709435`), and `ci_015c_35m` (`49165080082`) 100%.
2. **`bf_screen_hook.patch` Audit (`VERIFIED`):**
   - LF size `4,490` bytes, LF SHA-256 `de5721be04de7b12ed6ac85a7094b06b3e2f57aac95d8f919e268bd2ec64192f`.
   - Only modifies `src/runner.cpp` (adds `CMX_STOP_AT`, `CMX_DUMP_CODER_STREAM`, and `CMX_USE_CODER_STREAM`, gated by `#define BF_SCREEN_DIAG 1`). Does not alter predictor, mixer, FastWeights, SEMCACHE, BITLSTM, PPMd, or entropy-coder logic.
3. **Git State & Frozen Baselines (`VERIFIED`):**
   - `master` (`d093f0cae2017a62aaa4c9ba4ca493e16dda8591`) and `research/neif2-task012-history` (`11c4f302ef24790fa119f0dcef3a9c09c2526cce`) remain unmodified.
   - `prod_bitlstm_reset_policy.patch` and `prod_fastweights_range.patch` have zero diff against `research/neif2-task012-history`.
4. **Labeling & Transparency (`VERIFIED`):**
   - `NON-OFFICIAL DEVELOPMENT SCREEN` is explicitly labeled in `TASK015C_BASELINE_SCREEN_RESULTS.md` and `TASK015C_RAW_RESULTS.csv`.
   - `prod_p2_fw12` Repeat 1's `12,600s` monitor wall-limit termination (`exit_code=-15`, `wall_limit_exceeded:12600.1>12600.0`, `wall_seconds=12602.122`, `progress 6.80 %`) in run `49165080082` is transparently reported.
5. **FWK12 Transfer Feasibility (`PARTIAL / ARITHMETIC VERIFIED`):**
   - Memory math (`8 * 1024 * 192 * 4 = 6,291,456` bytes = `6.0` MiB) is arithmetically verified. Local WSL could not mount during the independent review (`ERROR_PATH_NOT_FOUND` on DockerDesktopWSL vhdx), so `/root/brainfreeze-src/src/tf1/opt/model_opt.cpp` line numbers from the earlier Phase 4 audit were not re-read by the reviewer.
6. **Resolved Minor Discrepancy:**
   - Updated `TASK015C_BRAINFREEZE_BUILD_AND_PROVENANCE.md` to state accurately that `bf_screen_hook.patch` modifies only `src/runner.cpp` (and also adds `CMX_USE_CODER_STREAM`).

---

## 2. Final TASK015C Gate Status

| Gate | Status |
|---|---|
| Build & Provenance | `BUILD VERIFIED` (`brainfreeze_v1` `d4a1b800d38d66d0ed4509bd6e55ef8bd1553345`, binary `f6ab2af9b38b74df5dcaf9853cc1ae95c9fba98fa680737e0ec92b754d6fda1d`) |
| Preprocessing Equivalence | `PREPROCESSING EQUIVALENCE VERIFIED` (`equivalent_to_neif2: true`, `coder_stream.bin` `501,062,281` B, SHA-256 `c35d3073eeba70f22a2e08a50202b53eb95466e3e9f1f2702f6f9b3f96fd8718`) |
| Screen Validity (`NON-OFFICIAL DEVELOPMENT SCREEN`) | `SCREEN VALIDATED` (`brainfreeze_v1` `2/2` deterministic `5,780,782` B at `35 MB`; `prod_p2_fw12` `5,776,631` B (`-4,151` B vs `brainfreeze_v1`) with `3/3` cross-run match, `r1` wall-limited at `12,600s`) |
| FWK12 Transfer Feasibility | `FWK12 TRANSFER FEASIBLE` (read-only audit; `FWK <= 16` supported, `~6.3` MiB incremental RAM, zero weight changes, not implemented) |
