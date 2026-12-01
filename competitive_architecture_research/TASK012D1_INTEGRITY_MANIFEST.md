# TASK012D1 — INTEGRITY MANIFEST

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** Task Order `012D1` — `4MB` Resource Preflight & `10MB` Input Feasibility Verification  
**Validation Workspace:** `/root/cmix-neif-2.0-neural-stage2-validation/`  
**Result Directory:** `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/`  

---

## 1. Immutable Baselines, Production Binaries & Corpus Assets

| Artifact | Path | Size (B) | SHA-256 / Git Status |
|---|---|---:|---|
| Upstream Source | `/root/cmix-neif-2.0-src/` | — | Commit `35d1957a5074db802fc134126afc77b76d931761`, `git status -s = ""` |
| Dictionary | `/root/cmix-neif-2.0-src/dictionary/english.dic` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| TF1 Weights | `/root/cmix-neif-2.0-neural-stage2-validation/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |
| Stage-0 `cmix_neural` | `/root/cmix-neif-2.0-neural/cmix_neural` | `480,248` | `5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe` |
| Stage-2 Prod `R1` | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r1` | `433,080` | `aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8` |
| Stage-2 Prod `R2` | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r2` | `444,344` | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` |
| `100KB` Fixture | `/root/benchmark/enwik8_100kb.dat` | `100,000` | `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` |
| `1MB` Fixture | `/root/benchmark/enwik8_1mb.dat` | `1,000,000` | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` |
| **`10MB` Target Fixture** | `/root/benchmark/enwik8_10mb.dat` | `10,000,000` | `5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97` |

---

## 2. Isolated Preflight Binary, Transformed Streams & `4MB` Clean `R2` Artifacts

| Artifact | Path | Size (B) | SHA-256 |
|---|---|---:|---|
| Preflight Source | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/wrt_preflight.cpp` | `3,323` | `b05773b35922b6b999797a0c130fa9eaee8ee01b38c3fd20ac61a21e63a20828` |
| Preflight Binary | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/wrt_preflight` | `48,928` | `9a4d13792a17627333cf2bfabb4aab17565324eea88a7d6163218159e0c78cd0` |
| `100KB` `post_ts` (Parity Check) | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/preflight_100kb/100kb.post_ts` | `55,608` | `a93d0246bb0c7da6828f4e2055fbd75e09f34fc1bfc466016f88c62b502dc970` |
| `1MB` `post_wrt` (Parity Check) | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/preflight_1mb/1mb.post_wrt` | `599,872` | `f287b62764496d764763092271dce7d81651726036d3c1183f9f661a9e09f624` |
| `1MB` `post_ts` (Parity Check) | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/preflight_1mb/1mb.post_ts` | `599,778` | `fa663ba0994b63b6c99fdb280f3793f913a4bd3b6d576754c779457dfbe076c9` |
| `10MB` `post_wrt` / `post_mbf` | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/preflight_10mb/10mb.post_{wrt,mbf}` | `6,242,255` | `608850be04b9b5f20188b508998caa3a7625a0294226e1106982dcd4cd12cda5` |
| **`10MB` `post_ip` / `post_ts`** | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/preflight_10mb/10mb.post_{ip,ts}` | `6,240,586` | `1ec8b84352f8595b76f31318a5dbcbf4bce55de74bc6bd68ea7ed2b665baf415` |
| **`4MB` Prefix Corpus** | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/enwik8_4mb_prefix.dat` | `4,000,000` | `9f9ca3a41e2b87a0268d00380577e2c308e07959b22a94c8d7b1e8901bdefc37` |
| `4MB` `post_wrt` / `post_mbf` | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/preflight_4mb/4mb.post_{wrt,mbf}` | `2,450,482` | `e759c8da50ec85f3b7188cb4737c77d131c2b8bb2feacb3049ba788fa8770b00` |
| **`4MB` `post_ip` / `post_ts`** | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/preflight_4mb/4mb.post_{ip,ts}` | `2,449,847` | `5120e9794a29aca13f2accae4736829c80d2462f13f7c6a810bc0044c57c64fd` |
| **`4MB` `R2` Archive (`-c`)** | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/4mb_r2_clean_comp/4mb_r2.cmix` | `484,496` | `2da2fb3f661104c233d9a41ef42f91ef7a7068e2549b8c261b50804add1cfcf9` |
| **`4MB` `R2` Restored (`-d`)** | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/4mb_r2_clean_dec/4mb_r2_restored.dat` | `4,000,000` | `9f9ca3a41e2b87a0268d00380577e2c308e07959b22a94c8d7b1e8901bdefc37` |

---

## 3. Telemetry Logs, Scripts & Reports

| Deliverable / Data File | Path | Size (B) | SHA-256 |
|---|---|---:|---|
| `4MB` Preflight Report | `/root/cmix-neif-2.0-neural-stage2-validation/TASK012D1_4MB_RESOURCE_PREFLIGHT.md` | `20,418` | `8fa6f237a1e44b3da72d5ecdf1336dc86f02c5cd4eae41e6048e890af1acb3ed` |
| Raw CSV Summary | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/TASK012D1_RAW_RESULTS.csv` | `609` | `1cf61c5f50fd97833cc00df79f9f93db0f2d95a88fc410fd7b43f75067d030ea` |
| Full Run JSON Summary | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/TASK012D1_4MB_SUMMARY.json` | `3,696` | `70dc0598f52d1ed141a70f7c0ce67a2e33c282dd172071906ac6afbefb94849b` |
| WRT Preflight JSON Summary | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/preflight_summary.json` | `2,787` | `8119c3328b39ae10e4b252504f4224314bc1a8467166c654b8797889c1ae682b` |
| Preflight Driver Script | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/run_012d1_preflight.py` | `5,537` | `9e14e865846170408e2e681e06cec604d8a485668290fe522669331306448c98` |
| `4MB` Monitored Runner Script | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/run_012d1_4mb.py` | `15,517` | `02831ff186dbf1eb06d006631bb723de5cc91ff38d478aeb3ab1dcece9f1d166` |
| `4MB` `-c` Memory Timeline | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/4mb_r2_clean_comp/mem_timeline.csv` | `737,058` | `9f8adfbc2a62eda44bd8d8376f434cbe11623bfdd513cd478fc6f7f8c46caed0` |
| `4MB` `-c` `smaps` Snapshots | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/4mb_r2_clean_comp/smaps_snapshots.json` | `916,052` | `ebb8e2aa5139b9f822405596e9ba49f21732c98bea5235514ccf20cb1080ab52` |
| `4MB` `-d` Memory Timeline | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/4mb_r2_clean_dec/mem_timeline.csv` | `575,841` | `c88e4bea36d89d9286e4c20a433cf225cd35e877891ab5e2ddf101315106ddef` |
| `4MB` `-d` `smaps` Snapshots | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/4mb_r2_clean_dec/smaps_snapshots.json` | `705,656` | `081e6083af250a9a4292ff36479a0909fbdf55a7ad0d027ab23528ec7de37867` |

Mirrored Windows deliverables in [`E:\compress\competitive_architecture_research\`](file:///E:/compress/competitive_architecture_research/):
- [`TASK012D1_4MB_RESOURCE_PREFLIGHT.md`](file:///E:/compress/competitive_architecture_research/TASK012D1_4MB_RESOURCE_PREFLIGHT.md)
- [`TASK012D1_INTEGRITY_MANIFEST.md`](file:///E:/compress/competitive_architecture_research/TASK012D1_INTEGRITY_MANIFEST.md)
- [`TASK012D1_RAW_RESULTS.csv`](file:///E:/compress/competitive_architecture_research/TASK012D1_RAW_RESULTS.csv)

---

## 4. Final System State & Scope Compliance

- **Active `cmix` / build processes:** None (`0` running)
- **Host available memory:** `9,264 MiB` (`9,489,820 KiB` `MemAvailable`, `0 MiB` swap used / `3,072 MiB` `SwapFree`)
- **Out-of-scope workloads executed:** **None** (`10MB` compression/decompression, `-e`, `enwik9`, `R1` `4MB`, multi-run matrices, and Task `012D2` were not executed)
