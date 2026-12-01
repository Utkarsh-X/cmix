# TASK012E1 — INTEGRITY MANIFEST

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** Task Order `012E1` — `BITLSTM32` Isolated Stage 3 Activation and Build Validation  
**Implementation Workspace:** `/root/cmix-neif-2.0-neural-stage3/`  
**Validation Directory:** `/root/cmix-neif-2.0-neural-stage3-validation/`  

---

## 1. Upstream & Prior-Stage Immutable Baselines (Verified Pre & Post)

| Asset | Path | Size (B) | Git / SHA-256 |
|---|---|---:|---|
| Pinned Upstream Repo | `/root/cmix-neif-2.0-src/` | — | Commit `35d1957a5074db802fc134126afc77b76d931761`, Tree `0084a8876b81e7eac41903337dbb8b4762f0e6c7`, `git status -s = ""` |
| Dictionary | `/root/cmix-neif-2.0-src/dictionary/english.dic` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| TF1 Weights | `/root/cmix-neif-2.0-neural-stage3/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |
| Stage-0 `cmix_neural` | `/root/cmix-neif-2.0-neural/cmix_neural` | `480,248` | `5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe` |
| Stage-1 `cmix_neural_r1` | `/root/cmix-neif-2.0-neural-stage1/cmix_neural_r1` | `433,080` | `aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8` |
| Stage-2 `cmix_neural_r1` | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r1` | `433,080` | `aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8` |
| Stage-2 `cmix_neural_r2` | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r2` | `444,344` | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` |

---

## 2. Git Status Before and After Stage 3 Implementation

- **Pinned Upstream (`/root/cmix-neif-2.0-src/`, Pre & Post):** Clean (`""`).
- **Stage 2 (`/root/cmix-neif-2.0-neural-stage2/`, Pre & Post):** Unchanged (`23` `git status -s` lines: `14` Stage-2 `M` files + existing untracked artifacts).
- **Stage 3 (`/root/cmix-neif-2.0-neural-stage3/`):**
  - **Initial (`initial_git_status.txt`, `SHA-256 = 4686d784d1aa594bdf482b1fe550f7cf245322cb6ccd03ebf40983bc6a60f377`):** Exact `14` modified files inherited from Stage 2 (`makefile`, `src/bit_head.h`, `src/coder/{decoder,encoder}.cpp`, `src/console_progress.h`, `src/predictor.cpp`, `src/runner.cpp`, `src/tf1/opt/model_opt.cpp`, `src/tf1/{tf1_engine.cpp,tf1_gate.cpp,tf1_prompt.cpp,tf1_prompt.h,tf1_z3.cpp}`, `src/transformer.h`).
  - **Post-Edit (`post_edit_git_status.txt`, `SHA-256 = f5f4c76a4199fa6dc0d8423d0e67a2162597ab59d6a0c28435655ce6abff50ee`):** Same `14` + `M src/bit_head.cpp` (`15` modified vs upstream, strictly `4` modified vs Stage 2: `src/transformer.h`, `src/bit_head.h`, `src/bit_head.cpp`, `makefile`) + untracked `neural_bitlstm.patch` (`+` built `cmix_neural_r2`, `cmix_neural_r3`, `cmix.map`).

---

## 3. Stage 3 Binaries, Incremental Patch & Build Artifacts

| Artifact | Path | Size (B) | SHA-256 |
|---|---|---:|---|
| **Stage 3 `R2` Binary (Control)** | `/root/cmix-neif-2.0-neural-stage3/cmix_neural_r2` | `444,344` | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` |
| **Stage 3 `R3` Binary (BITLSTM ON)** | `/root/cmix-neif-2.0-neural-stage3/cmix_neural_r3` | `499,896` | `118b1afd3f567e272c5dda5ab82e660b50b778ffebc0f40cdae60170e5715604` |
| **Incremental Patch** | `/root/cmix-neif-2.0-neural-stage3-validation/neural_bitlstm.patch` | `4,744` | `674f7f6f297da38af8744fd1c2041bdb638eeff71953e1cd87bd69f8268d9344` |
| `R2` Build Log | `/root/cmix-neif-2.0-neural-stage3-validation/build_logs/build_r2.log` | `33,129` | `b306452fadb8efab4980dc09479e4cff174f36e4960825a3f5fc3343f146f720` |
| `R3` Build Log | `/root/cmix-neif-2.0-neural-stage3-validation/build_logs/build_r3.log` | `33,281` | `2b3865fdda85117967fe9be3d92aac2fcc4d5a71c51d31614cb25dc82ba75061` |
| `R2` Linker Map | `/root/cmix-neif-2.0-neural-stage3-validation/build_logs/cmix_r2.map` | `433,489` | `44d998952e2136bf0fbb4e03e19fe9bdc92e0fe9b8c77401e437b3d784340ff9` |
| `R3` Linker Map | `/root/cmix-neif-2.0-neural-stage3-validation/build_logs/cmix_r3.map` | `436,348` | `3778fdaead605b516172a13258e3c42b385492d6910f3d6b694c3c645fbc58d3` |
| Guard Check (`bit_head` no harness) | `/root/cmix-neif-2.0-neural-stage3-validation/build_logs/guard_bit_head_no_harness.log` | — | `082ccafecff703e2d83fcbec1b683654a5b154d0a142becdb62b2bea09d20dcb` |
| Guard Check (`transformer` no TF1) | `/root/cmix-neif-2.0-neural-stage3-validation/build_logs/guard_transformer_no_tf1.log` | — | `453937a932e30e81a4235a7805dbe4db4a528b9b5e027c6e2bd8b1ac6d865ae7` |
| Guard Check (`transformer` no harness / no FW) | `/root/cmix-neif-2.0-neural-stage3-validation/build_logs/guard_transformer_no_{harness,fw}.log` | — | `30f61109aced335a0462c3b9a0642808da460541778420cf69122f6eb890afda` |
| Build Metadata JSON | `/root/cmix-neif-2.0-neural-stage3-validation/manifests/build_meta.json` | — | `430ecc4120730cf3eefc8109165831c2d28cbeb556c5dc4dce45b47540be8b38` |

---

## 4. Reports & CSV Deliverables

| Deliverable | Path | Size (B) | SHA-256 |
|---|---|---:|---|
| Implementation Report | `/root/cmix-neif-2.0-neural-stage3-validation/TASK012E1_BITLSTM_STAGE3_IMPLEMENTATION_REPORT.md` | `16,368` | `51b328c131c7d83275483c3d086230478e155f6ce12c14dd5af4ff5190858248` |
| Incremental Patch | `/root/cmix-neif-2.0-neural-stage3-validation/neural_bitlstm.patch` | `4,744` | `674f7f6f297da38af8744fd1c2041bdb638eeff71953e1cd87bd69f8268d9344` |
| Build Results CSV | `/root/cmix-neif-2.0-neural-stage3-validation/TASK012E1_BUILD_RESULTS.csv` | `650` | `e4ed28302a8859e78a10fcfbef9bb2941f98c97cec6930b4f479e227a8cd9a05` |

Mirrored Windows deliverables in [`E:\compress\competitive_architecture_research\`](file:///E:/compress/competitive_architecture_research/):
- [`TASK012E1_BITLSTM_STAGE3_IMPLEMENTATION_REPORT.md`](file:///E:/compress/competitive_architecture_research/TASK012E1_BITLSTM_STAGE3_IMPLEMENTATION_REPORT.md)
- [`TASK012E1_INTEGRITY_MANIFEST.md`](file:///E:/compress/competitive_architecture_research/TASK012E1_INTEGRITY_MANIFEST.md)
- [`TASK012E1_BUILD_RESULTS.csv`](file:///E:/compress/competitive_architecture_research/TASK012E1_BUILD_RESULTS.csv)
- [`neural_bitlstm.patch`](file:///E:/compress/competitive_architecture_research/neural_bitlstm.patch)

---

## 5. Non-Execution & Compliance Confirmation

- **Prior Workspaces Unchanged:** `/root/cmix-neif-2.0-src/`, `/root/cmix-neif-2.0-neural/`, `/root/cmix-neif-2.0-neural-stage1/`, `/root/cmix-neif-2.0-neural-stage2/`, and `/root/cmix-neif-2.0-neural-stage2-validation/` are verified unchanged.
- **Runtime Non-Execution Confirmed:** Strictly **0** compression, decompression, inference-probe, or benchmark runs were executed under Task `012E1`. Task `012E2` has **not** started.
