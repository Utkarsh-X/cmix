# TASK012E4D INTEGRITY MANIFEST

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** Task Order `012E4D` — Stage 3 `BITLSTM` `alpha = 0.50` Clean Production `10MB` Scale Validation (`R4`)  
**Experimental Workspace (WSL):** `/root/cmix-neif-2.0-neural-stage3-alpha05/` *(unmodified)*  
**Validation Directory (WSL):** `/root/cmix-neif-2.0-neural-stage3-alpha05-validation/`  
**Mirror Directory (Windows):** `E:\compress\competitive_architecture_research\`  
**Execution Scope Confirmation:** Executed strictly 3 serialized `R4` runs (`r4_10mb_comp1`, `r4_10mb_comp2`, `r4_10mb_dec`) on `/root/benchmark/enwik8_10mb.dat` (`10,000,000` B) only (`20MB+` NOT executed; `R2`/`R3` NOT executed; no source edits or rebuilds).  
**Verdict:** **`PASS — 10MB SCALE VALIDATION`**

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

## 2. Historical `R2` Control, `10MB` Fixture & Shared Assets (Pre- & Post-Run Verified Unchanged)

| Asset | Path | Size (B) | SHA-256 |
|---|---|---:|---|
| `10MB` `enwik8` Fixture | `/root/benchmark/enwik8_10mb.dat` | `10,000,000` | `5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97` |
| Historical `R2` `10MB` Archive | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r2_clean_comp1/r2.cmix` | `1,201,592` | `b41b89cce0b68a8bd3c127240e34705755f3c472297a6784aa607cad06e33155` |
| Historical `R2` Restored File | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r2_clean_dec/r2_restored.dat` | `10,000,000` | `5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97` |
| Shared Dictionary | `/root/cmix-neif-2.0-src/dictionary/english.dic` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| Frozen TF1 Weights | `/root/cmix-neif-2.0-neural-stage3-alpha05/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |

---

## 3. Top-Level Deliverables & Control Records

| Artifact | WSL Path (`/root/cmix-neif-2.0-neural-stage3-alpha05-validation/`) | Mirror Path (`E:\compress\competitive_architecture_research\`) | Size (B) | SHA-256 |
|---|---|---|---:|---|
| `10MB` Runtime Report | `TASK012E4D_BITLSTM_ALPHA05_10MB_RUNTIME_VALIDATION.md` | `TASK012E4D_BITLSTM_ALPHA05_10MB_RUNTIME_VALIDATION.md` | `10,984` | `1f51bd67e517bcb31fd84f884351fc9e5061789d82c8e6a6116b1250e2a174b1` |
| Raw Results CSV | `TASK012E4D_10MB_RAW_RESULTS.csv` | `TASK012E4D_10MB_RAW_RESULTS.csv` | `1,210` | `1bcc21131efb23d0a7b8b2c4e100d7b3fa4df33261ef9fca612ddec3f8e52d2e` |
| Integrity Manifest | `TASK012E4D_INTEGRITY_MANIFEST.md` | `TASK012E4D_INTEGRITY_MANIFEST.md` | — | *(this file; mirrored byte-identically)* |
| Monitored Runner Script | `results_012e4d_10mb/run_012e4d_10mb.py` | — | `22,070` | `33f5770ab42cdf24ac58afff5e7f3507c60b02daca89a77bdea0ab8efcfbd599` |
| Serial Runner Log | `results_012e4d_10mb/runner.log` | — | `844` | `35206d745016a5eb6d2d12ca3c487cad5b3502bb40e43aedd5f408a90f58ce8a` |
| Aggregated Run Summary | `results_012e4d_10mb/TASK012E4D_10MB_SUMMARY.json` | — | `32,686` | `0bf00e346c6dc39b9514d8e10470161025c32e91596bb8ed102b4723e155d47a` |

---

## 4. Three `R4` Output & Per-Run Telemetry Artifacts (`/root/cmix-neif-2.0-neural-stage3-alpha05-validation/results_012e4d_10mb/`)

*(Each run directory also holds symlink `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` -> `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` and `.dict` = `520,804` B -> `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535`; `stderr.txt` is `0` B (`e3b0c442...b855`) on all 3 runs.)*

| Relative Path | Size (B) | SHA-256 |
|---|---:|---|
| `r4_10mb_comp1/r4_10mb_1.cmix` | `1,199,838` | `a0f5486a07a146456341468a851c23b1d253012853d85a812fded8f13b32c453` |
| `r4_10mb_comp1/mem_timeline.csv` | `655,134` | `b6a5c0be444a20778bc7308207cf52b8c38f65eb631f2a1ba20677ca9e49757d` |
| `r4_10mb_comp1/run_summary.json` | `10,137` | `34e1fb333c5daecd98181646cfa4b30894f405f02134a68331e946a9c50d7de` |
| `r4_10mb_comp1/smaps_snapshots.json` | `178,279` | `e9b995bcf8d38562cd11617efea600b60ccd8bb1eacfe28d2f77fc4cc072bbba` |
| `r4_10mb_comp1/stdout.txt` | `78` | `e9bcace84a5f0b0d5546882067be80e42410e4387285d8220803ca3d4e606587` |
| `r4_10mb_comp1/time_v.txt` | `976` | `fcc45adffbd35f99e95cf721b6619998f4c94087efa03be12638e201cdbad1dd` |
| `r4_10mb_comp2/r4_10mb_2.cmix` | `1,199,838` | `a0f5486a07a146456341468a851c23b1d253012853d85a812fded8f13b32c453` |
| `r4_10mb_comp2/mem_timeline.csv` | `680,948` | `e85a80f9f30e5bb8971db89ec18fe6cd349e4dbd62d01df09edb143b82034967` |
| `r4_10mb_comp2/run_summary.json` | `10,139` | `b850087f6080d37e14c06ce9836368e06ab76d19ce5d4026c0cbb98bc24a411c` |
| `r4_10mb_comp2/smaps_snapshots.json` | `181,183` | `06b4080c7cee4233b09dfcc9aaf8ec7b96ecde246cad369b143d28bfafe05a3b` |
| `r4_10mb_comp2/stdout.txt` | `78` | `17e509c6ec57cfc06866ecbb2e78095615b46b4591cee67e49bc395f574b4810` |
| `r4_10mb_comp2/time_v.txt` | `977` | `6c201b9bcfcceeb85aef9aa652ba184ef869371ae38a8505291bb7aec7c1d999` |
| `r4_10mb_dec/r4_10mb_restored.dat` | `10,000,000` | `5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97` |
| `r4_10mb_dec/mem_timeline.csv` | `644,441` | `b764008ce72323e12272781034530e6231f222e0ccec7b96165db32de7a3d645` |
| `r4_10mb_dec/run_summary.json` | `10,215` | `ac7daca45186e4079dc2210e8bee7ad15126d7ea582e652814888d41e52631b9` |
| `r4_10mb_dec/smaps_snapshots.json` | `193,017` | `071b26e86c82e776079038cb749ea74ffdc0a8f88419e92e724764eff8f8270f` |
| `r4_10mb_dec/stdout.txt` | `78` | `2dfebc7bb6c4562480c8e411ee684f69c04c786af68464c6df7f4687d9ef6c1b` |
| `r4_10mb_dec/time_v.txt` | `1,050` | `ae199675d12b915b4929f5ad7537ad0a465e6501adf12ccdfbeab870997dc55c` |
