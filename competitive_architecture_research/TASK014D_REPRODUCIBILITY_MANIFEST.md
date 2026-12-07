# TASK014D — Reproducibility Manifest

**Branch:** `exp/task014d-full-e-pipeline`  
**Base Commit (`research/neif2-task012-history`):** `e8b2b3cd29d2e8ed123c518dbba67433e9011a62`  
**TASK014C Reviewed Feature Commit:** `90168c414c0c52a106e1ccc2a2badfdf1200c3fb`  
**Repository:** `Utkarsh-X/cmix` (`master` untouched: local `d093f0cae2017a62aaa4c9ba4ca493e16dda8591`, origin `17a3915ea7eb84d735ca46bb0d325f67f53d46c2`)  

---

## 1. Audited Source Trees & Patch Digests

| Artifact | Location / Identity | SHA-256 / Commit |
|---|---|---|
| Upstream `cmix-neif-2.0` | `/root/cmix-neif-2.0-src` | `35d1957a5074db802fc134126afc77b76d931761` |
| `cmix-neif-2.0.tar.gz` | Upstream release tarball | `62da32b97f9909ce5f2d4988a84e1b9cfbff4c9947538cbc6659a2915b024874` |
| `ex-girlfriend-2.0` | `/root/ex-girlfriend-2.0-src` | Reference tree (`PORT_CMX_MEAS`, `BITL_SEQ=0`) |
| `neural_bitlstm_persist.patch` | `competitive_architecture_research/neural_bitlstm_persist.patch` (LF / Git object) | `8f8c5d2119f92bca71bf9b7ea9da1cc237e6e56a1960bc6245fd52e4dacd2ab2` |

---

## 2. Milestone Commits (`exp/task014d-full-e-pipeline`)

1. **Milestone 1 (`5a9e201`):** `TASK014C_REPRODUCIBILITY_MANIFEST.md` provenance correction (`90168c414c0c52a106e1ccc2a2badfdf1200c3fb` + `e8b2b3cd29d2e8ed123c518dbba67433e9011a62`).
2. **Milestone 2 (`c552771`):** `TASK014D_FULL_PIPELINE_ENTRYPOINT_AUDIT.md` and `TASK014D_PRODUCTION_CONFIGURATION_MATRIX.csv`.
3. **Milestone 3 (`09a3241`):** `TASK014D_BITLSTM_PRODUCTION_LIFECYCLE_AUDIT.md`.
4. **Milestone 4:** `TASK014D_END_TO_END_TEST_DESIGN.md`, `TASK014D_BUILD_AND_RESOURCE_FEASIBILITY.md`, `TASK014D_REPRODUCIBILITY_MANIFEST.md`, and `RESEARCH_HISTORY_MANIFEST.md` update.
5. **Milestone 5:** `TASK014D_INDEPENDENT_REVIEW.md` and final decision (**NO-GO** for remote `-e` execution within TASK014D).

---

## 3. Remote CI Execution Status

- **Remote `-e` experiments performed:** None (halted at Phase 4 **NO-GO** gate prior to Phase 5 dispatch per TASK014D rules).
- `TASK014D_RAW_RESULTS.csv` and `TASK014D_END_TO_END_RESULTS.md` are omitted because no remote experiments were executed.
