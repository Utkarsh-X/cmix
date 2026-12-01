# TASK012E4B INTEGRITY MANIFEST

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** Task Order `012E4B` — Stage 3 `BITLSTM` `alpha = 0.50` Isolated Calibration (`R4`)  
**Experimental Workspace (WSL):** `/root/cmix-neif-2.0-neural-stage3-alpha05/`  
**Validation Directory (WSL):** `/root/cmix-neif-2.0-neural-stage3-alpha05-validation/`  
**Mirror Directory (Windows):** `E:\compress\competitive_architecture_research\`  
**Verdict:** **`PASS — ALL 6 RUNS DETERMINISTIC & LOSSLESS (`-18` B on `100KB`, `-238` B on `1MB` vs `R2`)`**

---

## 1. Immutable Baselines, Pre-Gate Inputs & Shared Assets

Verified unchanged before Run 1 and after Run 6:

| Artifact | Path | Size (B) | SHA-256 / Repository State |
|---|---|---:|---|
| Pinned Upstream Source | `/root/cmix-neif-2.0-src/` | — | Commit `35d1957a5074db802fc134126afc77b76d931761`, tree `0084a8876b81e7eac41903337dbb8b4762f0e6c7`, `git status -s = ""` |
| Stage-0 Baseline Binary | `/root/cmix-neif-2.0-neural/cmix_neural` | `480,248` | `5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe` |
| Stage-1 Baseline Binary | `/root/cmix-neif-2.0-neural-stage1/cmix_neural_r1` | `433,080` | `aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8` |
| Stage-2 Control Binary | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r2` | `444,344` | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` |
| Stage-3 `R2` Control Binary | `/root/cmix-neif-2.0-neural-stage3/cmix_neural_r2` | `444,344` | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` |
| Stage-3 `R3` Binary | `/root/cmix-neif-2.0-neural-stage3/cmix_neural_r3` | `499,896` | `118b1afd3f567e272c5dda5ab82e660b50b778ffebc0f40cdae60170e5715604` |
| TF1 Frozen Weights (`.c5`) | `/root/cmix-neif-2.0-neural-stage3-alpha05/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |
| Shared Dictionary | `/root/cmix-neif-2.0-src/dictionary/english.dic` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| `100KB` Benchmark Fixture | `/root/benchmark/enwik8_100kb.dat` | `100,000` | `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` |
| `1MB` Benchmark Fixture | `/root/benchmark/enwik8_1mb.dat` | `1,000,000` | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` |
| `012E4A` CSV | `/root/cmix-neif-2.0-neural-stage3-diagnostics-validation/TASK012E4A_ALPHA_SENSITIVITY.csv` | `20,700` | `6deb4b95dd4cc6eee05eb3478f412fac98fc9347a6ba1cbc0699064efe7ed08d` |
| `012E4A` Audit Report | `/root/cmix-neif-2.0-neural-stage3-diagnostics-validation/TASK012E4A_BITLSTM_FEATURE_CONTRACT_AND_CALIBRATION_AUDIT.md` | `24,508` | `020d45f082fcbf5e597adbb603ec49a00c7a1b869934285f38145f6b4fdff708` |
| `012E4A` Manifest | `/root/cmix-neif-2.0-neural-stage3-diagnostics-validation/TASK012E4A_INTEGRITY_MANIFEST.md` | `4,637` | `334a821e37d6ccd93c8e61debca2e3ba5a3d027abbac698697ec212588afe` |
| `012E4A` SEMCACHE Study | `/root/cmix-neif-2.0-neural-stage3-diagnostics-validation/TASK012E4A_SEMCACHE_FEATURE_ONLY_FEASIBILITY.md` | `8,564` | `2fcfe07058a8379b3ca7d066f8d134c9b5def6d9056ae3386218c5dbd9ee7a45` |

---

## 2. Modified Workspace Files & Experimental `R4` Binary (`/root/cmix-neif-2.0-neural-stage3-alpha05/`)

*(All other workspace sources remain byte-identical to `/root/cmix-neif-2.0-neural-stage3/` per `diff -ruN`.)*

| File | Stage 3 SHA-256 (Pre-Edit) | `alpha05` Size (B) | `alpha05` SHA-256 (Post-Edit) |
|---|---|---:|---|
| `src/transformer.h` | `577a2deedeb5b859f611108812966b18eedadee67095e20b0a9948909926bf8d` | `9,580` | `c63d229f13b6e238ae1e6dd71d4f6f8d68290100e1ae9cf4ed291c1a93403018` |
| `src/bit_head.h` | `7b9a9e6596124d6abd82d69ed4037f00c6fde44644de4c047a373b315b06d6a0` | `7,148` | `daa9c10cd935f9e615c6d028b629698a132e784712873f9331c5480792ed5dbf` |
| `src/bit_head.cpp` | `d682c3e479ae5ecf0a8f13240c71a80ef33d59b8f49f23dd169d7eb399714a92` | `44,895` | `fa3cf4573ac6cbe2f8a79dc45cb3aa24b5791a35db693701f6f19c4c8f28b95e` |
| `makefile` | `ada04b95618a6fd28665d16b6c52764a641097145482d7bdee50abd9c71addaa` | `20,249` | `7f9598ddb7a01a33a64128f78afd3e849adb54e82408c77ebc9a0f6ccf737ab3` |
| `cmix_neural_r4` | *(new binary target)* | `499,896` | `450293fa105bd592a455630730173eb564c8839e3b7c7a839d51e3e13866880d` |
| `cmix.map` | *(new linker map)* | `436,348` | `0623085de2b0e31d714b4528c2a4727f32fc18b3c86544aa414fb5cb8d464589` |

---

## 3. Top-Level Deliverables & Control Records

| Deliverable / Record | WSL Path (`/root/cmix-neif-2.0-neural-stage3-alpha05-validation/`) | Mirror Path (`E:\compress\competitive_architecture_research\`) | Size (B) | SHA-256 |
|---|---|---|---:|---|
| Implementation & Runtime Report | `TASK012E4B_BITLSTM_ALPHA05_IMPLEMENTATION_AND_RUNTIME_REPORT.md` | `TASK012E4B_BITLSTM_ALPHA05_IMPLEMENTATION_AND_RUNTIME_REPORT.md` | `20,293` | `cb2b9d0f2d47d6f3b16c35d4311722664b2e5ed0307cc5dae86b7e0608dc0466` |
| Raw Results CSV | `TASK012E4B_RAW_RESULTS.csv` | `TASK012E4B_RAW_RESULTS.csv` | `2,218` | `e90288e03aa5098eeb3ca54fe940ce0b1be36d3756635bd26995bb4852c567a3` |
| Isolated Patch vs Stage 3 | `neural_bitlstm_alpha05.patch` | `neural_bitlstm_alpha05.patch` | `4,343` | `091eed8702721d25dc23401de3c4fdce472ab74c51d83339b8cd4834b095ee6a` |
| Integrity Manifest | `TASK012E4B_INTEGRITY_MANIFEST.md` | `TASK012E4B_INTEGRITY_MANIFEST.md` | — | *(this file; mirrored byte-identically)* |
| `cmix_neural_r4` Build Log | `build_r4.log` | — | `33,455` | `fa3accc81206898e67d82884d6129a4cdceccbcb4971d18e0f608e5814a686b0` |
| Monitored Runner Script | `results_012e4b/run_012e4b.py` | — | `24,233` | `e9778ecc5b15132a3300bb9850e04e953bc33575bcadbcee526381c135a7dee3` |
| Serial Runner Log | `results_012e4b/runner.log` | — | `2,212` | `4430412e629334186497f8f6ec234e1c24c9e1604a92a5b784ab4e4c79debae9` |
| Aggregated Run Summary | `results_012e4b/TASK012E4B_SUMMARY.json` | — | `62,276` | `27bec7675e34179d33b15600ef9082c23b132b6d651364bd9467a3b26c5dbc99` |

---

## 4. Per-Run Output & Telemetry Artifacts (`/root/cmix-neif-2.0-neural-stage3-alpha05-validation/results_012e4b/<run>/`)

*(Every run directory also contains symlink `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` -> `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` and `.dict` = `520,804` B -> `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535`; `stderr.txt` is `0` B (`e3b0c442...b855`) on all 6 runs.)*

| Relative Path | Size (B) | SHA-256 |
|---|---:|---|
| `r4_100kb_comp1/r4_100kb_1.cmix` | `13,262` | `f13658a2a063017f7c9679987e4e218b6b699d5fc22a08b33256d1c67f4e277a` |
| `r4_100kb_comp1/mem_timeline.csv` | `10,344` | `3576a43fbcaa92dd6c0867dc56f8ceb9f92a3a3dee11e882d71cf6a780c20f16` |
| `r4_100kb_comp1/run_summary.json` | `9,593` | `6bc39ca41d94737f7d83acf12cd405d34c6f7d2b51a2c5a51bfcf25bc3ebce8e` |
| `r4_100kb_comp1/smaps_snapshots.json` | `36,938` | `06a0a944a2d8d69558ce5b8008b5ce125461c9c6153831099c1f323cb60201e7` |
| `r4_100kb_comp1/stdout.txt` | `72` | `7a4f041678bec21132fd75a05ff204d6764157306f010863caceece6b4df57ea` |
| `r4_100kb_comp1/time_v.txt` | `965` | `eb6300469a67dc1d657f924ee4a270f6b8c611e7a88edd0675702d5da8632251` |
| `r4_100kb_comp2/r4_100kb_2.cmix` | `13,262` | `f13658a2a063017f7c9679987e4e218b6b699d5fc22a08b33256d1c67f4e277a` |
| `r4_100kb_comp2/mem_timeline.csv` | `9,776` | `2deb862e3c0c821fbe7fdf1970e4761fc3c5dc1a09a0c7b6084bcad93465557d` |
| `r4_100kb_comp2/run_summary.json` | `9,593` | `7f8b887214d7ba2a7ed5a2594caedf684b63129355ed5cccb2d37ff5a3631eda` |
| `r4_100kb_comp2/smaps_snapshots.json` | `37,354` | `1a0bce01ef657a94825e49a99dd0ffcfc81572d78cd9f1d6aa7acf2841b686a0` |
| `r4_100kb_comp2/stdout.txt` | `72` | `e893e1d08abceab5c1ed81228e05feccfb96b6457694546c2a53371aba8ba2e9` |
| `r4_100kb_comp2/time_v.txt` | `965` | `814ee6e50dd9ddf390f25bc18c0f49cc36433788324456ad35a83306545dcbb4` |
| `r4_100kb_dec/r4_100kb_restored.dat` | `100,000` | `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` |
| `r4_100kb_dec/mem_timeline.csv` | `9,430` | `e36f54320c0e61b4ef71670edd0acf2ee7c046cd94f84a5d88bcd7f2f31b5389` |
| `r4_100kb_dec/run_summary.json` | `9,594` | `76fda221b58e3dd2c0f7a37d55f0308e8530239c4b4e08efed5c5ad82c4e9b8f` |
| `r4_100kb_dec/smaps_snapshots.json` | `34,229` | `365ce22ea6e72df396f0ede1fc6b84f5c1cb30d7729b22a9d4acfde0362d192a` |
| `r4_100kb_dec/stdout.txt` | `72` | `c5aa55fe0fbb3576e016a5788cabac9386c4661d61eebfa577da374fe2da9e71` |
| `r4_100kb_dec/time_v.txt` | `1,035` | `e32e76b51d1615b1b1731cd654d5772ae391fa325a8e3695d021726eeb5b0735` |
| `r4_1mb_comp1/r4_1mb_1.cmix` | `119,427` | `2d6936b69321702f68600663083238322398d09e60814576b91257c5de4adacd` |
| `r4_1mb_comp1/mem_timeline.csv` | `56,613` | `3980ca835af4e44d14c507b1694c9242dc9689e866d0d646b9bd7d58eed5242d` |
| `r4_1mb_comp1/run_summary.json` | `9,592` | `b5ad0dade44b93c86a6ff1ef20aa2d0cdb725cf5b8001f14a2f3228286d99b3e` |
| `r4_1mb_comp1/smaps_snapshots.json` | `43,489` | `21b936f7f11db7e48b8f666a80f2b6ef49aee1461cd1dae190a7b7fd623a6bee` |
| `r4_1mb_comp1/stdout.txt` | `75` | `d5cdd6997917f5a0324c19ab4aeab9563dafe987f1e6e7045d5d81dde9a879fe` |
| `r4_1mb_comp1/time_v.txt` | `962` | `3899f5e634128fd60827cace554c159c1eab71f82046de9e6e21dce90690672d` |
| `r4_1mb_comp2/r4_1mb_2.cmix` | `119,427` | `2d6936b69321702f68600663083238322398d09e60814576b91257c5de4adacd` |
| `r4_1mb_comp2/mem_timeline.csv` | `59,074` | `42dbf37367c8194e2f56ba4404be97a3e28f6658cdc4992694895074e530108f` |
| `r4_1mb_comp2/run_summary.json` | `9,604` | `fd574c87624c06f5636ef9eb962fc53cd849c008a286a89ee4eabe0cc6de28fc` |
| `r4_1mb_comp2/smaps_snapshots.json` | `44,656` | `03ad882d7141620e06fc95b9c599a56a71afb1f8bfbf06cd4333782aaeea245a` |
| `r4_1mb_comp2/stdout.txt` | `75` | `cb0b4506a87953241cf95690625ca09b4898ed82acfe6955dd326d090ea20a95` |
| `r4_1mb_comp2/time_v.txt` | `962` | `8124da2c0aa0a060e4ea6afbc6147e5cd7e3e04ecc177e8166b1b3ba17de4e77` |
| `r4_1mb_dec/r4_1mb_restored.dat` | `1,000,000` | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` |
| `r4_1mb_dec/mem_timeline.csv` | `54,015` | `7e957c591447dc1c3ba9c66f63edc438698b76ab37d96bcb25fff39ead668926` |
| `r4_1mb_dec/run_summary.json` | `9,594` | `c0d81a7fb8cbbd03d07c45648797b6d1d40ac8315708d57fcced72d318fac265` |
| `r4_1mb_dec/smaps_snapshots.json` | `45,265` | `b4439e0663a9d9dc03b6788da5d86714a124bf436ad19e6cb0a549bfaa8d6863` |
| `r4_1mb_dec/stdout.txt` | `75` | `b35fb0ec4dfd4144bc410656bd044c7761386d6108b82106859979f480aa2264` |
| `r4_1mb_dec/time_v.txt` | `1,030` | `56ba0bda2215c5f6f20199c97778f733e3b2394e20c106a58e819d926f159f9d` |
