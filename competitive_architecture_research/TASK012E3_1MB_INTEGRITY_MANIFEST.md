# TASK012E3 — 1MB INTEGRITY MANIFEST

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** Task Order `012E3` — Stage 3 `BITLSTM` `1MB` Scale Validation  
**Validation Directory (WSL):** `/root/cmix-neif-2.0-neural-stage3-validation/`  
**Mirror Directory (Windows):** `E:\compress\competitive_architecture_research\`  
**Verdict:** `PASS — 1MB FUNCTIONAL VALIDATION`

---

## 1. Immutable Baselines, Binaries & Assets

Verified unchanged before Run 1 and after Run 6:

| Artifact | Path | Size (B) | SHA-256 / Repository State |
|---|---|---:|---|
| Pinned Upstream Source | `/root/cmix-neif-2.0-src/` | — | Commit `35d1957a5074db802fc134126afc77b76d931761`, `git status -s = ""` |
| Stage-0 Baseline Binary | `/root/cmix-neif-2.0-neural/cmix_neural` | `480,248` | `5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe` |
| Stage-1 Baseline Binary | `/root/cmix-neif-2.0-neural-stage1/cmix_neural_r1` | `433,080` | `aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8` |
| Stage-2 Control Binary | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r2` | `444,344` | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` |
| Stage-3 `R2` Control Binary | `/root/cmix-neif-2.0-neural-stage3/cmix_neural_r2` | `444,344` | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` |
| Stage-3 `R3` BITLSTM Binary | `/root/cmix-neif-2.0-neural-stage3/cmix_neural_r3` | `499,896` | `118b1afd3f567e272c5dda5ab82e660b50b778ffebc0f40cdae60170e5715604` |
| TF1 Frozen Weights (`.c5`) | `/root/cmix-neif-2.0-neural-stage3/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |
| Shared Dictionary | `/root/cmix-neif-2.0-src/dictionary/english.dic` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| `1MB` Benchmark Fixture | `/root/benchmark/enwik8_1mb.dat` | `1,000,000` | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` |

---

## 2. Top-Level Deliverables & Control Records

| File | Path (WSL `/root/cmix-neif-2.0-neural-stage3-validation/`) | Mirror (Windows `E:\compress\competitive_architecture_research\`) | Size (B) | SHA-256 |
|---|---|---|---:|---|
| Validation Report | `TASK012E3_1MB_BITLSTM_RUNTIME_VALIDATION.md` | `TASK012E3_1MB_BITLSTM_RUNTIME_VALIDATION.md` | `16,067` | `ebbf7862d0379158a12d17f066dd569e14b4d0353a92a88908fd9c5709033a0d` |
| Raw Results CSV | `TASK012E3_1MB_RAW_RESULTS.csv` | `TASK012E3_1MB_RAW_RESULTS.csv` | `2,176` | `1a320ccd5766a23214e9314927f13aaec6aad17dc95b2c86a095378076543d14` |
| Integrity Manifest | `TASK012E3_1MB_INTEGRITY_MANIFEST.md` | `TASK012E3_1MB_INTEGRITY_MANIFEST.md` | — | *(this file; mirrored identically in both paths)* |
| Pre-Run Stage-3 `git status` | `pre_012e3_stage3_git_status.txt` | — | `409` | `7d1b4812adc29d568a1853191907dc66862828c6a18293d9206b6d40879c2271` |
| Post-Run Stage-3 `git status` | `post_012e3_stage3_git_status.txt` | — | `409` | `7d1b4812adc29d568a1853191907dc66862828c6a18293d9206b6d40879c2271` |
| Monitored Runner Script | `results_012e3_1mb/run_012e3_1mb.py` | — | `22,864` | `55c86c1ee7ed9a54edad18714ac08ccb6c215481de6f11d0fda8376725b5472c` |
| Serial Runner Log | `results_012e3_1mb/runner.log` | — | `1,504` | `6c2b28e4ea35b93f6397233bfb4ec22f709ba83591e7cda9fbf387a2a731d569` |
| Aggregated Run Summary | `results_012e3_1mb/TASK012E3_1MB_SUMMARY.json` | — | `58,547` | `c2eba1a3d4c1b5cc228ca90cc1a5b1303233fc19301af8dcbe61006bb02adb31` |

---

## 3. Per-Run Output & Telemetry Artifacts (`/root/cmix-neif-2.0-neural-stage3-validation/results_012e3_1mb/<run>/`)

All six runs produced empty `stderr.txt` (`0` B, `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`), residual `.dict` matching `english.dic` (`520,804` B, `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535`), and symlinked `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` (`3,744,629` B, `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563`).

### 3.1 Run 1 — `r2_clean_comp1` (`R2 -c`)

| Artifact | Size (B) | SHA-256 |
|---|---:|---|
| `r2_comp1.cmix` | `119,665` | `614931dea2ad3baf7d62c4c293e6a9ddfec04663f42343f36f03744104b35556` |
| `mem_timeline.csv` | `60,384` | `90e713b6cd45224bd2158f1b91907802c46d6925ac278ba5f268d6d682e3bcd4` |
| `smaps_snapshots.json` | `51,958` | `1d77ce0c174c55e7a3f1a4bce360e06467e5ed425f227f69203d4c1cf3c29b02` |
| `time_v.txt` | `950` | `acb3ef342c61323fca2a6263c3bbe755239941c839dbd3037954c6781cbc6b6e` |
| `stdout.txt` | `75` | `95dba1d6638fdb73826b03033ca2ad30b3f4afbfe77517bcfd45dbca5675c383` |
| `stderr.txt` | `0` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `run_summary.json` | `9,156` | `aeb59e7d105f6b400e2fdb76abdf5bb1bf61420ddc23c4f4875647c22555ebf5` |

### 3.2 Run 2 — `r3_clean_comp1` (`R3 -c`)

| Artifact | Size (B) | SHA-256 |
|---|---:|---|
| `r3_comp1.cmix` | `119,826` | `28c72fc5c60e09841145b8fbf71adf0c919f84cdb8b81ede10d87ec39e8f8ac9` |
| `mem_timeline.csv` | `58,138` | `6118a4fa2bdd4bf7357d5cd033d14234eec565d39367eea4f0c7c3fc70cf7711` |
| `smaps_snapshots.json` | `48,047` | `fca565340ca0f256d721f300364b3b911426906185217552a7c7e3b28dedd83f` |
| `time_v.txt` | `950` | `b1c48363cb4e64e4ea58d5923549e74458f01a0fb5cfa42053cd92eef8fb04d1` |
| `stdout.txt` | `75` | `3728ba1a69fef6a079d18e9a0995c030a2419aeb88e25b3351d4b9483c5a837d` |
| `stderr.txt` | `0` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `run_summary.json` | `9,156` | `a47be41676fd16e0325543be9d9391d9bca8e96b36b80d62217b7bb7c413fecc` |

### 3.3 Run 3 — `r2_clean_comp2` (`R2 -c`)

| Artifact | Size (B) | SHA-256 |
|---|---:|---|
| `r2_comp2.cmix` | `119,665` | `614931dea2ad3baf7d62c4c293e6a9ddfec04663f42343f36f03744104b35556` |
| `mem_timeline.csv` | `56,920` | `eab6b109802b2177ccbacb4b63b6600bfe6fc1bc23abac6d690f0801625678a8` |
| `smaps_snapshots.json` | `47,331` | `7afe31a2a81b3bd32af53dd9b9cb33f5dbacb6d083456e54576a026b09f5dab2` |
| `time_v.txt` | `951` | `68e5c4701cb34ea045e7a15d2528e79fd2790afd83fbcbec2ff849715e07836d` |
| `stdout.txt` | `75` | `d135eca78666d963480ada11309ecdc8dbf3676099166e1c65ffe932d4d905ea` |
| `stderr.txt` | `0` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `run_summary.json` | `9,157` | `80cb1d136c119574845fd8580f9754d7c208710568a333d182fd235382ba18f8` |

### 3.4 Run 4 — `r3_clean_comp2` (`R3 -c`)

| Artifact | Size (B) | SHA-256 |
|---|---:|---|
| `r3_comp2.cmix` | `119,826` | `28c72fc5c60e09841145b8fbf71adf0c919f84cdb8b81ede10d87ec39e8f8ac9` |
| `mem_timeline.csv` | `54,668` | `9fc40faa9fb11c1acdeee30633f70c61755a2fd9feea097d3b53f3406e7b8922` |
| `smaps_snapshots.json` | `47,605` | `aee79701f859ea9e198bd61c817847b8867ee6c2695740e521f6432ee0ad1fe4` |
| `time_v.txt` | `950` | `da90294796de45d18045895b57b5448433ece858d7f3988d46838001f38dea37` |
| `stdout.txt` | `75` | `6ad2807f4f04b8a63adadacc5945dcdb0a2c56047e80b31097652357d46ccf29` |
| `stderr.txt` | `0` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `run_summary.json` | `9,168` | `d1a80eef35fe6e47639f04946431ecc43b53fb011890e099630921f5d4b6fe6c` |

### 3.5 Run 5 — `r2_clean_dec` (`R2 -d`)

| Artifact | Size (B) | SHA-256 |
|---|---:|---|
| `r2_restored.dat` | `1,000,000` | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` |
| `mem_timeline.csv` | `50,839` | `cba318e48e15cea9e662062b76bb0e2db189294dea5ab3d502717368755a5925` |
| `smaps_snapshots.json` | `45,271` | `3dca7da90481967c75d6f0f10795116663ffc49f610152111985188b7899e27b` |
| `time_v.txt` | `1,011` | `b22543486bb9333edf39016032e3e119ae124555d4b308c06f5a0318a6390131` |
| `stdout.txt` | `75` | `fd24322e94cdd5078781b329f56dc22f7b5263c09cbc596871d81850e7af6af9` |
| `stderr.txt` | `0` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `run_summary.json` | `9,149` | `3565de88b089ccfa31f53ee4613dcfaaccbd153d45fae2ad1cd099b60c5adf8d` |

### 3.6 Run 6 — `r3_clean_dec` (`R3 -d`)

| Artifact | Size (B) | SHA-256 |
|---|---:|---|
| `r3_restored.dat` | `1,000,000` | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` |
| `mem_timeline.csv` | `55,434` | `d4ff72ace02619151d50fa62e2f029382e7834b90d0eb6af9b1699e12d0c52bd` |
| `smaps_snapshots.json` | `50,358` | `64ff8a1df4e48c5a589279bbd522ffb1d88360359a9429d7ab7f9894285ad646` |
| `time_v.txt` | `1,013` | `1de1e91f540dd62183f6093ec3712e149d3f817484a426144da24d1e444c03b6` |
| `stdout.txt` | `75` | `e4b1b20561b96fa43553b872a4a7422a0cdf64df8c49df725c4a240c0ace33ce` |
| `stderr.txt` | `0` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `run_summary.json` | `9,164` | `79af794430f4a2018a592ff45847245f01f31dd9aa4578f14d3d8d0223d9086b` |

---

## 4. Cryptographic, Structural & Scope Boundary Confirmation

- **Historical Control & Determinism (`cmp -s`):**
  - `r2_comp1.cmix == r2_comp2.cmix` == Task `012C2` `R2` `1MB`: `rc=0`, `119,665` B, `SHA-256 = 614931dea2ad3baf7d62c4c293e6a9ddfec04663f42343f36f03744104b35556`.
  - `r3_comp1.cmix == r3_comp2.cmix`: `rc=0`, `119,826` B, `SHA-256 = 28c72fc5c60e09841145b8fbf71adf0c919f84cdb8b81ede10d87ec39e8f8ac9`.
- **Exact Roundtrip Losslessness (`cmp -s`):**
  - `r2_restored.dat == /root/benchmark/enwik8_1mb.dat`: `rc=0`, `1,000,000` B, `SHA-256 = 369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad`.
  - `r3_restored.dat == /root/benchmark/enwik8_1mb.dat`: `rc=0`, `1,000,000` B, `SHA-256 = 369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad`.
- **Workspace & Baseline Immutability:**
  - `pre_012e3_stage3_git_status.txt == post_012e3_stage3_git_status.txt` (`409` B, `SHA-256 = 7d1b4812adc29d568a1853191907dc66862828c6a18293d9206b6d40879c2271`).
  - `/root/cmix-neif-2.0-src/` clean at `35d1957a5074db802fc134126afc77b76d931761`.
  - Stage `0`–`3` binaries, dictionary, TF1 weights, and `enwik8_1mb.dat` untouched.
- **Scope Compliance Confirmation:** Only `/root/benchmark/enwik8_1mb.dat` was executed; no `4MB`, `10MB`, `20MB`, `50MB`, `100MB`, or `enwik9` run, no `-e` export, no source or binary edits, no instrumentation, and no Task `012E4` work were performed.
