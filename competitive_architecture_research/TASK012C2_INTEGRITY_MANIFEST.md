# TASK012C2 — INTEGRITY MANIFEST

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** Task Order 012C2 — FastWeights 1MB Validation & Controlled Compression Comparison  
**Validation Workspace:** `/root/cmix-neif-2.0-neural-stage2-validation/`  
**Result Directory:** `/root/cmix-neif-2.0-neural-stage2-validation/results_012c2/`

---

## 1. Immutable Baselines, Fixtures & Assets

| Artifact | Path | Size (B) | SHA-256 / Git Status |
|---|---|---:|---|
| Upstream Source | `/root/cmix-neif-2.0-src/` | — | Commit `35d1957a5074db802fc134126afc77b76d931761`, `git status -s = ""` |
| 1MB Corpus | `/root/benchmark/enwik8_1mb.dat` | `1,000,000` | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` |
| Dictionary | `/root/cmix-neif-2.0-src/dictionary/english.dic` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| TF1 Weights | `/root/cmix-neif-2.0-neural-stage2/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |
| Stage-0 `cmix_neural` | `/root/cmix-neif-2.0-neural/cmix_neural` | `480,248` | `5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe` |
| Stage-1 `cmix_neural_r0b` | `/root/cmix-neif-2.0-neural-stage1/cmix_neural_r0b` | `480,248` | `5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe` |
| Stage-1 `cmix_neural_r1` | `/root/cmix-neif-2.0-neural-stage1/cmix_neural_r1` | `433,080` | `aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8` |
| Stage-2 `cmix_neural_r0b` | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r0b` | `480,248` | `5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe` |
| Stage-2 `cmix_neural_r1` | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r1` | `433,080` | `aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8` |
| Stage-2 `cmix_neural_r2` | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r2` | `444,344` | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` |
| Diag `R1` Binary | `/root/cmix-neif-2.0-neural-stage2-validation/cmix_neural_r1_diag` | `443,320` | `e48c4b7b6ed8172adaf17b2d66a9fc1741a5370f598f5f412608e7d1383f8cd6` |
| Diag `R2` Binary | `/root/cmix-neif-2.0-neural-stage2-validation/cmix_neural_r2_diag` | `455,800` | `b0f66c74532644aea9513e6af307286ef7224c05170903f526773307c173d5e8` |
| Diagnostic Patch | `/root/cmix-neif-2.0-neural-stage2-validation/neural_fastweights_diagnostics.patch` | `59,305` | `05ca997bc32b46054546f13d018b051c757c0f0078ea3d3afea9aa1fe2b1af77` |

---

## 2. 1MB Experimental Archives, Restored Files, WRT Streams & Traces

| Artifact | Path | Size (B) | SHA-256 |
|---|---|---:|---|
| Smoke `R2` Archive | `/root/cmix-neif-2.0-neural-stage2-validation/results_012c2/smoke_r2_diag/enc/smoke_r2_1mb.cmix` | `119,665` | `614931dea2ad3baf7d62c4c293e6a9ddfec04663f42343f36f03744104b35556` |
| Smoke `R2` Restored | `/root/cmix-neif-2.0-neural-stage2-validation/results_012c2/smoke_r2_diag/dec/smoke_r2_1mb_restored.dat` | `1,000,000` | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` |
| `R1` Archives (`comp1`/`diag`/`comp2`) | `/root/cmix-neif-2.0-neural-stage2-validation/results_012c2/paired_1mb/r1_{clean_comp1,diag_comp,clean_comp2}/r1.cmix` | `120,039` | `6556e80635f8e5a1d412ad5008e9e2da9cdc76ed7413404377c2a3bfd093b4b2` |
| `R1` Restored (`diag_dec` & `clean_dec`) | `/root/cmix-neif-2.0-neural-stage2-validation/results_012c2/paired_1mb/r1_{diag_dec,clean_dec}/r1_restored.dat` | `1,000,000` | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` |
| `R2` Archives (`comp1`/`diag`/`comp2`) | `/root/cmix-neif-2.0-neural-stage2-validation/results_012c2/paired_1mb/r2_{clean_comp1,diag_comp,clean_comp2}/r2.cmix` | `119,665` | `614931dea2ad3baf7d62c4c293e6a9ddfec04663f42343f36f03744104b35556` |
| `R2` Restored (`diag_dec` & `clean_dec`) | `/root/cmix-neif-2.0-neural-stage2-validation/results_012c2/paired_1mb/r2_{diag_dec,clean_dec}/r2_restored.dat` | `1,000,000` | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` |
| Post-WRT/IP Stream (`R1` & `R2`, enc/dec) | `/root/cmix-neif-2.0-neural-stage2-validation/results_012c2/paired_1mb/r2_diag_comp/r2_enc.wrt` | `599,778` | `fa663ba0994b63b6c99fdb280f3793f913a4bd3b6d576754c779457dfbe076c9` |
| `R1` Enc & Dec `p32` Binary | `/root/cmix-neif-2.0-neural-stage2-validation/results_012c2/paired_1mb/r1_diag_{comp,dec}/r1_{enc,dec}.p32` | `18,478,292` | `3bbfb2b7766b7487b80371e938d0451394852c551daaf006b77c06d9ffa25d94` |
| `R2` Enc & Dec `p32` Binary | `/root/cmix-neif-2.0-neural-stage2-validation/results_012c2/paired_1mb/r2_diag_{comp,dec}/r2_{enc,dec}.p32` | `18,478,292` | `6fa03c403b29b1f6188317be7f26cdd540c296eda811e94d0a286a47f70ef69f` |
| `R1` Boundary Trace (`343` lines) | `/root/cmix-neif-2.0-neural-stage2-validation/results_012c2/traces/r1_{enc,dec}.trace` | `54,284` | `93a7a366d3a6ef97effe180b5ebe61b9562ffa61ab42a04f5853c9685a69cfaf` |
| `R2` Boundary Trace (`343` lines) | `/root/cmix-neif-2.0-neural-stage2-validation/results_012c2/traces/r2_{enc,dec}.trace` | `67,758` | `10dd36fe4da5986387fc6b13ca7924dd62fcdb443afb78baa03ad42d131675b2` |

---

## 3. Data & Summary Deliverables

| Deliverable | Path | Size (B) | SHA-256 |
|---|---|---:|---|
| 1MB Runtime Validation Report | `/root/cmix-neif-2.0-neural-stage2-validation/TASK012C2_FASTWEIGHTS_1MB_RUNTIME_VALIDATION.md` | `22,832` | `dfd1dd0553cd4e3af08e1deb268037b9eb7655bc6d98c248de302ffe1160881a` |
| Raw CSV Results | `/root/cmix-neif-2.0-neural-stage2-validation/results_012c2/TASK012C2_RAW_RESULTS.csv` | `1,859` | `ef52ec229bb186a39bc175868f000c083e98809cf4786bc8c71c7f201d1d38f4` |
| Full Run JSON Summary | `/root/cmix-neif-2.0-neural-stage2-validation/results_012c2/TASK012C2_RUN_SUMMARY.json` | `36,267` | `371fdcd5d6de29f49380f16953e5f94b39015e96d05b231d7b8c44ef946e90d4` |
| Smoke Test JSON Summary | `/root/cmix-neif-2.0-neural-stage2-validation/results_012c2/smoke_r2_1mb_summary.json` | `12,257` | `28569549f52c6347d029f2432274198e35b0528618a1365e45f5ffb6b0c5ef28` |

---

## 4. Final System State & Compliance

- Active `cmix` processes at handoff: None (`0` running)
- Available host memory: `9,139 MiB` (`0 MiB` swap used)
- Larger corpora executed: **None** (`10MB`, `100MB`, `enwik9`, `comp9 -e`, Task `012D` not run)
