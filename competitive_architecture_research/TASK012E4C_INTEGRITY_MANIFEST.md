# TASK012E4C INTEGRITY MANIFEST

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** Task Order `012E4C` — Stage 3 `BITLSTM` `alpha = 0.50` Clean Production `4MB` Scale Validation (`R4`)  
**Experimental Workspace (WSL):** `/root/cmix-neif-2.0-neural-stage3-alpha05/` *(unmodified)*  
**Validation Directory (WSL):** `/root/cmix-neif-2.0-neural-stage3-alpha05-validation/`  
**Mirror Directory (Windows):** `E:\compress\competitive_architecture_research\`  
**Execution Scope Confirmation:** Executed strictly 3 serialized `R4` runs (`r4_4mb_comp1`, `r4_4mb_comp2`, `r4_4mb_dec`) on the authorized `4,000,000`-byte `enwik8_4mb_prefix.dat` fixture only (`10MB+` NOT executed; `-e` NOT executed; `R2`/`R3` NOT executed; no rebuilds or source edits).  
**Verdict:** **`PASS — 4MB ALPHA 0.50 SCALE VALIDATION`**

---

## 1. Upstream, Stage 0–3, and `alpha05` Workspace Integrity (Pre- & Post-Run Verified Unchanged)

| Artifact | Path | Size (B) | Pre-Run & Post-Run SHA-256 / State |
|---|---|---:|---|
| Pinned Upstream Source | `/root/cmix-neif-2.0-src/` | — | Commit `35d1957a5074db802fc134126afc77b76d931761`, tree `0084a8876b81e7eac41903337dbb8b4762f0e6c7`, `git status -s = ""` |
| Stage-0 Baseline Binary | `/root/cmix-neif-2.0-neural/cmix_neural` | `480,248` | `5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe` |
| Stage-1 Baseline Binary | `/root/cmix-neif-2.0-neural-stage1/cmix_neural_r1` | `433,080` | `aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8` |
| Stage-2 Control Binary (`R2`) | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r2` | `444,344` | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` |
| Stage-3 Control Binary (`R2`) | `/root/cmix-neif-2.0-neural-stage3/cmix_neural_r2` | `444,344` | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` |
| Stage-3 Unscaled Binary (`R3`) | `/root/cmix-neif-2.0-neural-stage3/cmix_neural_r3` | `499,896` | `118b1afd3f567e272c5dda5ab82e660b50b778ffebc0f40cdae60170e5715604` |
| **`alpha05` `R4` Binary** | `/root/cmix-neif-2.0-neural-stage3-alpha05/cmix_neural_r4` | **`499,896`** | **`450293fa105bd592a455630730173eb564c8839e3b7c7a839d51e3e13866880d`** |
| `alpha05` `src/transformer.h` | `/root/cmix-neif-2.0-neural-stage3-alpha05/src/transformer.h` | `9,580` | `c63d229f13b6e238ae1e6dd71d4f6f8d68290100e1ae9cf4ed291c1a93403018` |
| `alpha05` `src/bit_head.h` | `/root/cmix-neif-2.0-neural-stage3-alpha05/src/bit_head.h` | `7,148` | `daa9c10cd935f9e615c6d028b629698a132e784712873f9331c5480792ed5dbf` |
| `alpha05` `src/bit_head.cpp` | `/root/cmix-neif-2.0-neural-stage3-alpha05/src/bit_head.cpp` | `44,895` | `fa3cf4573ac6cbe2f8a79dc45cb3aa24b5791a35db693701f6f19c4c8f28b95e` |
| `alpha05` `makefile` | `/root/cmix-neif-2.0-neural-stage3-alpha05/makefile` | `20,249` | `7f9598ddb7a01a33a64128f78afd3e849adb54e82408c77ebc9a0f6ccf737ab3` |

---

## 2. Historical `R2` Control, `4MB` Fixture & Shared Assets (Pre- & Post-Run Verified Unchanged)

| Asset | Path | Size (B) | SHA-256 |
|---|---|---:|---|
| `4MB` Fixture | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/enwik8_4mb_prefix.dat` | `4,000,000` | `9f9ca3a41e2b87a0268d00380577e2c308e07959b22a94c8d7b1e8901bdefc37` |
| Historical `R2` `4MB` Archive | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/4mb_r2_clean_comp/4mb_r2.cmix` | `484,496` | `2da2fb3f661104c233d9a41ef42f91ef7a7068e2549b8c261b50804add1cfcf9` |
| Historical `R2` Restored File | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/4mb_r2_clean_dec/4mb_r2_restored.dat` | `4,000,000` | `9f9ca3a41e2b87a0268d00380577e2c308e07959b22a94c8d7b1e8901bdefc37` |
| Shared Dictionary | `/root/cmix-neif-2.0-src/dictionary/english.dic` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| Frozen TF1 Weights | `/root/cmix-neif-2.0-neural-stage3-alpha05/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |

---

## 3. Top-Level Deliverables & Control Records

| Artifact | WSL Path (`/root/cmix-neif-2.0-neural-stage3-alpha05-validation/`) | Mirror Path (`E:\compress\competitive_architecture_research\`) | Size (B) | SHA-256 |
|---|---|---|---:|---|
| `4MB` Runtime Report | `TASK012E4C_BITLSTM_ALPHA05_4MB_RUNTIME_VALIDATION.md` | `TASK012E4C_BITLSTM_ALPHA05_4MB_RUNTIME_VALIDATION.md` | `12,862` | `e48868590bb8e22675286ad2f766a902f4d1a7625d1ad14cbf4fbeb86e186941` |
| Raw Results CSV | `TASK012E4C_4MB_RAW_RESULTS.csv` | `TASK012E4C_4MB_RAW_RESULTS.csv` | `1,201` | `bacfc8c806d0667e3cbc38505f7ee4eebea811f0515bce5f55e99fa4ed8c9432` |
| Integrity Manifest | `TASK012E4C_INTEGRITY_MANIFEST.md` | `TASK012E4C_INTEGRITY_MANIFEST.md` | — | *(this file; mirrored byte-identically)* |
| Monitored Runner Script | `results_012e4c_4mb/run_012e4c_4mb.py` | — | `22,031` | `668908d67f3026667e9bee95e22d19a263b4510d192dd3543f798dce06cdcdbb` |
| Serial Runner Log | `results_012e4c_4mb/runner.log` | — | `827` | `ea06a60d566ecf014fc72afdf1a4bbfae9d819351679f37ba15e46421ddcedee` |
| Aggregated Run Summary | `results_012e4c_4mb/TASK012E4C_4MB_SUMMARY.json` | — | `32,908` | `4346f7adccf6e063124e2a18d4e629941563ea123036737fa6733d6ccd36390e` |

---

## 4. Three `R4` Output & Per-Run Telemetry Artifacts (`/root/cmix-neif-2.0-neural-stage3-alpha05-validation/results_012e4c_4mb/`)

*(Each run directory also holds symlink `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` -> `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` and `.dict` = `520,804` B -> `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535`; `stderr.txt` is `0` B (`e3b0c442...b855`) on all 3 runs.)*

| Relative Path | Size (B) | SHA-256 |
|---|---:|---|
| `r4_4mb_comp1/r4_4mb_1.cmix` | `483,660` | `0d8678888bbd8920bb56135ee17675fe3bb24ce22e5845a87aa114f158c6046d` |
| `r4_4mb_comp1/mem_timeline.csv` | `241,109` | `59a547779a1e37dab40144d0f5abc8aa58cfcb7322e62eb1216fb53d27f9aab4` |
| `r4_4mb_comp1/run_summary.json` | `10,232` | `f0d15a4b45d3ae171cd83f5e9b24e6479fea998a88e7be7073c2e5969a880c68` |
| `r4_4mb_comp1/smaps_snapshots.json` | `112,528` | `2eb6308e63e39cbfa713418a40da4e87f30a5d5a0b37a83dc453846dafb2a5a2` |
| `r4_4mb_comp1/stdout.txt` | `76` | `86840365295d79a7828e5d7e0d1231ec7fb20d0656cbb256fac7ea2531a9450e` |
| `r4_4mb_comp1/time_v.txt` | `1,020` | `536177af7d58ce0d016da4e488e8bdafc912c14938a0f410f933f9df3be51518` |
| `r4_4mb_comp2/r4_4mb_2.cmix` | `483,660` | `0d8678888bbd8920bb56135ee17675fe3bb24ce22e5845a87aa114f158c6046d` |
| `r4_4mb_comp2/mem_timeline.csv` | `231,327` | `8d38c1b74bed6bffee51e29c40a7c9a5828cb233649646bf853deacaca2027df` |
| `r4_4mb_comp2/run_summary.json` | `10,233` | `58b163e9b4ab6e1af6984731e5575a22ed2d87b9a77759862484e751ef98b9b6` |
| `r4_4mb_comp2/smaps_snapshots.json` | `117,247` | `d0fce3189b825ca357eead4cba1be5c56d60927e48c8884c87be9b68796a907a` |
| `r4_4mb_comp2/stdout.txt` | `76` | `1b530c4a5da5609a2dcd0ff024bf7042a7c1ad999aa08dc04e13eac9a0eb8617` |
| `r4_4mb_comp2/time_v.txt` | `1,020` | `a6fdaad8c0f737f5af8c470ff323f0e3b2adf5a5767c61f56276b924ed609d21` |
| `r4_4mb_dec/r4_4mb_restored.dat` | `4,000,000` | `9f9ca3a41e2b87a0268d00380577e2c308e07959b22a94c8d7b1e8901bdefc37` |
| `r4_4mb_dec/mem_timeline.csv` | `241,617` | `b52380a478c86921ce6420cf8b90497628a00ce61bcc1fafa664a628b40413cd` |
| `r4_4mb_dec/run_summary.json` | `10,257` | `5cf3ac34eca9198c01128f4e004488c4c673e8bd37e21ddb162fc5aabe21ba90` |
| `r4_4mb_dec/smaps_snapshots.json` | `145,377` | `06f1ccc8a840bcffd56655281584128fda189001bf6c6373e0225c62df75c9bb` |
| `r4_4mb_dec/stdout.txt` | `76` | `cfa3c14b7e370f51538d34e1fa5732cd8af6718bf6892bc4351f49cf41306a2d` |
| `r4_4mb_dec/time_v.txt` | `1,042` | `f7605b5a914e572142e89b0e80ad85b833169dce550f80ac8c3fafea2a36eccf` |
