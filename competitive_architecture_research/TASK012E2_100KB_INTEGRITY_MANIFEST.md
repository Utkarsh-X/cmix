# TASK012E2 — 100KB INTEGRITY MANIFEST

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** Task Order `012E2` — Phase `012E2-A` (`100KB` Clean Production Functional Gate)  
**Validation Directory (WSL):** `/root/cmix-neif-2.0-neural-stage3-validation/`  
**Mirror Directory (Windows):** `E:\compress\competitive_architecture_research\`  
**Verdict:** `PASS — 100KB FUNCTIONAL VALIDATION`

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
| Dictionary | `/root/cmix-neif-2.0-src/dictionary/english.dic` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| `100KB` Benchmark Fixture | `/root/benchmark/enwik8_100kb.dat` | `100,000` | `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` |

---

## 2. Top-Level Deliverables & Control Records

| File | Path (WSL `/root/cmix-neif-2.0-neural-stage3-validation/`) | Mirror (Windows `E:\compress\competitive_architecture_research\`) | Size (B) | SHA-256 |
|---|---|---|---:|---|
| Validation Report | `TASK012E2_100KB_BITLSTM_RUNTIME_VALIDATION.md` | `TASK012E2_100KB_BITLSTM_RUNTIME_VALIDATION.md` | `14,574` | `41825bae5091a6d80397ba61873769661715ddb0e8d90c244c904e2c5b49a7c8` |
| Raw Results CSV | `TASK012E2_100KB_RAW_RESULTS.csv` | `TASK012E2_100KB_RAW_RESULTS.csv` | `2,130` | `07f37e4d8a6c0bd0f5e61f59bac58e647d98955291b297914ef8a092380f3593` |
| Integrity Manifest | `TASK012E2_100KB_INTEGRITY_MANIFEST.md` | `TASK012E2_100KB_INTEGRITY_MANIFEST.md` | — | *(this file; mirrored identically in both paths)* |
| Pre-Run Stage-3 `git status` | `pre_012e2_stage3_git_status.txt` | — | `409` | `7d1b4812adc29d568a1853191907dc66862828c6a18293d9206b6d40879c2271` |
| Post-Run Stage-3 `git status` | `post_012e2_stage3_git_status.txt` | — | `409` | `7d1b4812adc29d568a1853191907dc66862828c6a18293d9206b6d40879c2271` |
| Monitored Runner Script | `results_012e2_100kb/run_012e2_100kb.py` | — | `21,427` | `6528b840e4b9312c49e8a47911238405fbad16f54edf5634f3a8992446fe5256` |
| Aggregated Run Summary | `results_012e2_100kb/TASK012E2_100KB_SUMMARY.json` | — | `55,822` | `b25de62563f46cbf930d24de8e066ac027dfa8bb331776af7f5cf94ef26211ea` |

---

## 3. Per-Run Output & Telemetry Artifacts (`/root/cmix-neif-2.0-neural-stage3-validation/results_012e2_100kb/<run>/`)

All six runs produced empty `stderr.txt` (`0` B, `SHA-256 = e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`).

### 3.1 Run 1 — `r2_clean_comp1` (`R2 -c`)

| Artifact | Size (B) | SHA-256 |
|---|---:|---|
| `r2_comp1.cmix` | `13,280` | `6d42c4b8ac3ec02acd24f261a03b642a84190402e7c4d0169c45e3d0c7df7966` |
| `mem_timeline.csv` | `16,340` | `2a81c47921bdf56d7a82cb5d887dcada5750ad3b2bc9b25e7e680804feed31c3` |
| `smaps_snapshots.json` | `37,232` | `5a8e8462b4a05a86f17803e48364ce9372e16529669640b271d5dd2135ecbce7` |
| `time_v.txt` | `954` | `6b419dd3d02c2fc952b064d161ff84f9ab09459354ac7531e4a21217e12755ea` |
| `stdout.txt` | `72` | `1f04bb4d86a8a0f66210d148b31140eb82e5050840b203c45e2d433f9c8a7024` |
| `stderr.txt` | `0` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `run_summary.json` | `8,754` | `f48e7c1c41de4ae140536fa99545ec1326ef9e80ddc105dddbb6a5975c43364e` |

### 3.2 Run 2 — `r3_clean_comp1` (`R3 -c`)

| Artifact | Size (B) | SHA-256 |
|---|---:|---|
| `r3_comp1.cmix` | `13,317` | `25fea763aa72a394d364523c1a40b6025eafacd0163e3a37ffcf4adcd29c7414` |
| `mem_timeline.csv` | `16,410` | `2dcfa638abc5c09e04e2fde16382457c49a88cbb2931fe1798a3cdaa9f1595ef` |
| `smaps_snapshots.json` | `31,449` | `bc34084e3c5202e7efc1239dbbae1dfe16dc75cfce369a39a2ba658ca1342a99` |
| `time_v.txt` | `952` | `8aabbac040bd9a3736ac5d674aa224bf00726d834c83a60cd11d363095155cfd` |
| `stdout.txt` | `72` | `0e36eb3359cb8768d2811c64829e99a377e57133a1aae7d832e98167bd8ab3b2` |
| `stderr.txt` | `0` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `run_summary.json` | `8,752` | `57268f7e1d70d5db73935a66ee920e77d5d99c5f2f115cc7ab24c0d009c14dba` |

### 3.3 Run 3 — `r2_clean_comp2` (`R2 -c`)

| Artifact | Size (B) | SHA-256 |
|---|---:|---|
| `r2_comp2.cmix` | `13,280` | `6d42c4b8ac3ec02acd24f261a03b642a84190402e7c4d0169c45e3d0c7df7966` |
| `mem_timeline.csv` | `16,087` | `5212564e5423a6c81afb630ebdfaf9dffdb5336cb3569c64e2f3ab9dd6b2d463` |
| `smaps_snapshots.json` | `31,469` | `5527723df08dabef5915ad96f2f1e3682478d3d1242b0bf99b5a4d5bd2fe83dc` |
| `time_v.txt` | `952` | `060882f3fdfe6c262a93f652a0452777e6fcbbd942dc7ba66edf74b267798ad0` |
| `stdout.txt` | `72` | `78475f5c9afe9900fc0f848809b9ddba8d212b6b19d1b2b9831dcfeefd181a48` |
| `stderr.txt` | `0` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `run_summary.json` | `8,752` | `81d0f57e4ef78b3a416effbd2d5319a9160e60164aced68bc1a4997c889bc97a` |

### 3.4 Run 4 — `r3_clean_comp2` (`R3 -c`)

| Artifact | Size (B) | SHA-256 |
|---|---:|---|
| `r3_comp2.cmix` | `13,317` | `25fea763aa72a394d364523c1a40b6025eafacd0163e3a37ffcf4adcd29c7414` |
| `mem_timeline.csv` | `16,081` | `443e1932e4af5252c048c4fa6bb2df8e544122f7189d7afc448202b08c51d684` |
| `smaps_snapshots.json` | `30,443` | `ec1665986c134aefe7e822ca229c84c91b1ee723fdd9cd488297ff95242fa8e6` |
| `time_v.txt` | `953` | `a97998a8f9757c63a63846abb4a0aeea9fa7190c24a05047156014dd286ecfa8` |
| `stdout.txt` | `72` | `016ef3849254ab7a08710787f797c56517e3aa9ea551fd6b2d46304d82b8c920` |
| `stderr.txt` | `0` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `run_summary.json` | `8,753` | `ecf3a2c03da55a5cf2f3d985b820d2292f9537c32596f3d5602777823edcfef3` |

### 3.5 Run 5 — `r2_clean_dec` (`R2 -d`)

| Artifact | Size (B) | SHA-256 |
|---|---:|---|
| `r2_restored.dat` | `100,000` | `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` |
| `mem_timeline.csv` | `15,431` | `7671755b61dd91486d698b323c4dee03cd1bfa573f8708fbc9345329a8a7f613` |
| `smaps_snapshots.json` | `31,332` | `a3250e5f0287545527f3a2d1ac05f7e1af13c7431eb546c26e7a0d83407d767c` |
| `time_v.txt` | `1,013` | `6fcedb3997dab00962f647ba96b3968ad4ea116e6654dad9b6df8822c6e4eacd` |
| `stdout.txt` | `72` | `8e1b779b669f4f7fa82892632f5f18897a119d26f57791dddb719f660b7a7a93` |
| `stderr.txt` | `0` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `run_summary.json` | `8,746` | `add86877e4893d224f65fa8b769761448021e28db2ec6d42fe9b0e1c44a3b3fb` |

### 3.6 Run 6 — `r3_clean_dec` (`R3 -d`)

| Artifact | Size (B) | SHA-256 |
|---|---:|---|
| `r3_restored.dat` | `100,000` | `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` |
| `mem_timeline.csv` | `16,184` | `18993d57a79f21991d3df075b083bc3ead819ed6c9dfec100556e81418ee4f86` |
| `smaps_snapshots.json` | `33,724` | `991c486f4eb99d6190f606e8b9716867a51c2bc9f7d86c731f0f76dd49672aa7` |
| `time_v.txt` | `1,014` | `de1fed61ab1123e2fa8913f355ba51161910c661365c45c96ebf6bb5e29d0bf6` |
| `stdout.txt` | `72` | `858dbb2a571f01f79ecabf895e0cbe9244b20c616655eb03c99646c520283c49` |
| `stderr.txt` | `0` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `run_summary.json` | `8,747` | `4236e3886d3c6e847e2f014905b14d1d3920c07b4a8b785cd02cec6736571a9b` |

---

## 4. Cryptographic & Structural Parity Summary

- **Determinism (`cmp -s`):**
  - `r2_comp1.cmix == r2_comp2.cmix`: `rc=0`, `13,280` B, `SHA-256 = 6d42c4b8ac3ec02acd24f261a03b642a84190402e7c4d0169c45e3d0c7df7966`.
  - `r3_comp1.cmix == r3_comp2.cmix`: `rc=0`, `13,317` B, `SHA-256 = 25fea763aa72a394d364523c1a40b6025eafacd0163e3a37ffcf4adcd29c7414`.
- **Roundtrip Losslessness (`cmp -s`):**
  - `r2_restored.dat == /root/benchmark/enwik8_100kb.dat`: `rc=0`, `100,000` B, `SHA-256 = 581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072`.
  - `r3_restored.dat == /root/benchmark/enwik8_100kb.dat`: `rc=0`, `100,000` B, `SHA-256 = 581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072`.
- **Workspace Immutability:**
  - `pre_012e2_stage3_git_status.txt == post_012e2_stage3_git_status.txt` (`409` B, `SHA-256 = 7d1b4812adc29d568a1853191907dc66862828c6a18293d9206b6d40879c2271`).
  - `/root/cmix-neif-2.0-src/` clean at `35d1957a5074db802fc134126afc77b76d931761`.
