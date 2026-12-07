# TASK014E — Reproducibility Manifest

**Branch:** `exp/task014e-production-bitlstm-design`  
**Base Commit (`research/neif2-task012-history`):** `ae87d84a15e779ff53a9023c7274f7a7a574ba73`  
**Pinned Upstream (`cmix-neif-2.0`):** `35d1957a5074db802fc134126afc77b76d931761`  
**`master` (untouched):** local `d093f0cae2017a62aaa4c9ba4ca493e16dda8591`, origin `17a3915ea7eb84d735ca46bb0d325f67f53d46c2`

---

## 1. Repository Evidence Commands (Captured at Phase 0)

- `git rev-parse HEAD` (pre-branch): `ae87d84a15e779ff53a9023c7274f7a7a574ba73`
- `git rev-parse origin/research/neif2-task012-history`: `ae87d84a15e779ff53a9023c7274f7a7a574ba73`
- `git status --porcelain`: empty (clean worktree)

---

## 2. Primary Source Trees & Patch Digests

| Artifact | Location / Identity | SHA-256 / Commit |
|---|---|---|
| `cmix-neif-2.0` | `/root/cmix-neif-2.0-src` | `35d1957a5074db802fc134126afc77b76d931761` |
| `ex-girlfriend-2.0` | `/root/ex-girlfriend-2.0-src` | Reference tree (`PORT_CMX_MEAS`, `BITL_SEQ=0`, `CMX_FW_BLOCKS`) |
| `neural_bitlstm_persist.patch` | `competitive_architecture_research/neural_bitlstm_persist.patch` (LF) | `8f8c5d2119f92bca71bf9b7ea9da1cc237e6e56a1960bc6245fd52e4dacd2ab2` |
| `ppmd_option3.patch` | `competitive_architecture_research/ppmd_option3.patch` (LF) | `10e4c04afd4ac852fd2c9d138382eda2c7e818d7272bdc1942bfd7510ac299aa` |

---

## 3. Milestone Commits (`exp/task014e-production-bitlstm-design`)

1. **Branch creation:** from `ae87d84a15e779ff53a9023c7274f7a7a574ba73`
2. **Milestone 2 (`b5654f2`):** `TASK014E_SOURCE_AND_CONFIGURATION_RECONCILIATION.md` & `TASK014E_CORRECTED_PRODUCTION_CONFIGURATION_MATRIX.csv`
3. **Milestone 3 (`3e68fca`):** `TASK014E_BITLSTM_RESET_POLICY_OPTIONS.md`
4. **Milestone 4 (`53f785b`):** `TASK014E_ARCHITECTURE_PATH_COMPARISON.md` & `TASK014E_END_TO_END_QUALIFICATION_OPTIONS.md`
5. **Milestone 5:** `TASK014E_RESOURCE_FEASIBILITY.md`, `TASK014E_OWNER_DECISION_BRIEF.md`, `TASK014E_REPRODUCIBILITY_MANIFEST.md`
6. **Milestone 6:** `TASK014E_INDEPENDENT_REVIEW.md`
