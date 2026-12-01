# TASK012C1 — INTEGRITY MANIFEST

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** Task Order 012C1 — FastWeights Runtime Validation & Controlled 100KB Experiment  
**Validation Workspace:** `/root/cmix-neif-2.0-neural-stage2-validation/`

---

## 1. Immutable Upstream & Prior Stage Baselines

| Artifact | Path | Size (B) | SHA-256 / Git Status |
|---|---|---:|---|
| Upstream Source | `/root/cmix-neif-2.0-src/` | — | Commit `35d1957a5074db802fc134126afc77b76d931761`, `git status -s = ""` |
| Dictionary | `/root/cmix-neif-2.0-src/dictionary/english.dic` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| 100KB Corpus | `/root/benchmark/enwik8_100kb.dat` | `100,000` | `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` |
| TF1 Weights | `/root/cmix-neif-2.0-neural-stage2/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |
| Stage-0 `cmix_neural` | `/root/cmix-neif-2.0-neural/cmix_neural` | `480,248` | `5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe` |
| Stage-1 `cmix_neural_r0b` | `/root/cmix-neif-2.0-neural-stage1/cmix_neural_r0b` | `480,248` | `5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe` |
| Stage-1 `cmix_neural_r1` | `/root/cmix-neif-2.0-neural-stage1/cmix_neural_r1` | `433,080` | `aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8` |
| Stage-2 `cmix_neural_r0b` | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r0b` | `480,248` | `5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe` |
| Stage-2 `cmix_neural_r1` | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r1` | `433,080` | `aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8` |
| Stage-2 `cmix_neural_r2` | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r2` | `444,344` | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` |

---

## 2. Diagnostic Patch, Binaries, Build Logs & Scripts

| Artifact | Path | Size (B) | SHA-256 |
|---|---|---:|---|
| Diagnostic Patch | `/root/cmix-neif-2.0-neural-stage2-validation/neural_fastweights_diagnostics.patch` | `59,305` | `05ca997bc32b46054546f13d018b051c757c0f0078ea3d3afea9aa1fe2b1af77` |
| R1 Diagnostic Binary | `/root/cmix-neif-2.0-neural-stage2-validation/cmix_neural_r1_diag` | `443,320` | `e48c4b7b6ed8172adaf17b2d66a9fc1741a5370f598f5f412608e7d1383f8cd6` |
| R2 Diagnostic Binary | `/root/cmix-neif-2.0-neural-stage2-validation/cmix_neural_r2_diag` | `455,800` | `b0f66c74532644aea9513e6af307286ef7224c05170903f526773307c173d5e8` |
| R1 Diag Build Log | `/root/cmix-neif-2.0-neural-stage2-validation/artifacts/build_logs/build_cmix_neural_r1_diag.log` | `33,271` | `09a6a6f7912a7470f6fb438f553b267098024d959b211f42c1a88132708c2f89` |
| R2 Diag Build Log | `/root/cmix-neif-2.0-neural-stage2-validation/artifacts/build_logs/build_cmix_neural_r2_diag.log` | `33,271` | `bd575e2ea0a76cd0313c1c3265ca21345849300fb07622c28d6354d382aafe94` |
| Build Script | `/root/cmix-neif-2.0-neural-stage2-validation/artifacts/build_scripts/build_diag.py` | `2,131` | `807c4af76bf50d2a3341f41732831b21ad7cf4f8abbc66cc2b29c1d5b5348a94` |

Modified source files inside `/root/cmix-neif-2.0-neural-stage2-validation/` (vs Stage-2 source tree `8030feb32fe910d1b49dcab67590d7f644564750dd4ef593d6a29775ab050a04`):
`makefile`, `src/stage2_diag.h` (new), `src/coder/decoder.cpp`, `src/coder/encoder.cpp`, `src/predictor.cpp`, `src/runner.cpp`, `src/tf1/opt/model_opt.cpp`, `src/tf1/opt/model_opt.h`, `src/tf1/tf1_engine.cpp`, `src/tf1/tf1_gate.cpp`, `src/tf1/tf1_z3.cpp`.

---

## 3. Experimental Result Files, Archives & Traces

| Artifact | Path | Size (B) | SHA-256 |
|---|---|---:|---|
| Raw CSV Ledger | `/root/cmix-neif-2.0-neural-stage2-validation/results/TASK012C1_RAW_RESULTS.csv` | `1,728` | `4bddf47132e03f95da83f33b38f466958069ed1ed2ce63c230451fb43ec5ad0f` |
| Full Run JSON Summary | `/root/cmix-neif-2.0-neural-stage2-validation/results/TASK012C1_RUN_SUMMARY.json` | `33,566` | `432b7c7f8fac04fed19d0b87dcf48b9d699c0e051b4d66107e92f8041b2cdbad` |
| Smoke Test JSON Summary | `/root/cmix-neif-2.0-neural-stage2-validation/results/smoke_r2_summary.json` | `12,030` | `7996c81221f0622d27c57f930c9ab91f666c5642e521f7d1aa6ee98c5af78c65` |
| `R1` Archive (`comp1`/`comp2`/`diag`) | `/root/cmix-neif-2.0-neural-stage2-validation/results/paired_100kb/r1_clean_comp1/r1.cmix` | `13,327` | `cea359578fbd8fed36ac258b9dee09a081ee7c177198414740ad30da986f819a` |
| `R2` Archive (`comp1`/`comp2`/`diag`) | `/root/cmix-neif-2.0-neural-stage2-validation/results/paired_100kb/r2_clean_comp1/r2.cmix` | `13,280` | `6d42c4b8ac3ec02acd24f261a03b642a84190402e7c4d0169c45e3d0c7df7966` |
| `R1` Enc/Dec `p32` Binary | `/root/cmix-neif-2.0-neural-stage2-validation/results/paired_100kb/r1_diag_comp/r1_enc.p32` | `1,732,440` | `d5ff9ca3d668d65a3b363911934de1522a0849a4d8aa569449ec1e202f745eee` |
| `R2` Enc/Dec `p32` Binary | `/root/cmix-neif-2.0-neural-stage2-validation/results/paired_100kb/r2_diag_comp/r2_enc.p32` | `1,732,440` | `7dc9917f69547b0678d1e6b4f40cd9c870ba83f71f823f11d405566034e64c90` |
| `R1` Enc & Dec Boundary Traces | `/root/cmix-neif-2.0-neural-stage2-validation/artifacts/traces/r1_{enc,dec}.trace` | `5,789` | `03409a053be9419e618d427b3178a0199c553013f72b5ebd3e564910fb7c169c` |
| `R2` Enc & Dec Boundary Traces | `/root/cmix-neif-2.0-neural-stage2-validation/artifacts/traces/r2_{enc,dec}.trace` | `7,113` | `cd0525740a8cb922f08dd3acf051c883dee401079d5351d8f0c86ac2d7661cb1` |
| Post-WRT Stream (`R1` & `R2`, enc & dec) | `/root/cmix-neif-2.0-neural-stage2-validation/results/paired_100kb/r2_diag_comp/r2_enc.wrt` | `55,608` | `a93d0246bb0c7da6828f4e2055fbd75e09f34fc1bfc466016f88c62b502dc970` |

---

## 4. Final System State

- Active `cmix` processes at handoff: None (`0` running)
- Available host memory: `9,189 MiB` (`0 MiB` swap used)
- Larger experiments run: **None** (`1MB`, `10MB`, `100MB`, `enwik9`, `comp9 -e`, Task `012C2` not executed)
