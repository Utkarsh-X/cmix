# TASK012D2 — INTEGRITY MANIFEST

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** Task Order `012D2` — `10MB` FastWeights Controlled Compression Evaluation  
**Validation Workspace:** `/root/cmix-neif-2.0-neural-stage2-validation/`  
**Result Directory:** `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/`  

---

## 1. Immutable Baselines, Production Binaries & Shared Inputs

| Artifact | Path | Size (B) | SHA-256 / Git Status |
|---|---|---:|---|
| Upstream Source | `/root/cmix-neif-2.0-src/` | — | Commit `35d1957a5074db802fc134126afc77b76d931761`, `git status -s = ""` |
| `10MB` Corpus Fixture | `/root/benchmark/enwik8_10mb.dat` | `10,000,000` | `5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97` |
| Dictionary | `/root/cmix-neif-2.0-src/dictionary/english.dic` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| TF1 Weights | `/root/cmix-neif-2.0-neural-stage2-validation/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |
| Stage-0 `cmix_neural` | `/root/cmix-neif-2.0-neural/cmix_neural` | `480,248` | `5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe` |
| Stage-2 Prod `R1` | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r1` | `433,080` | `aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8` |
| Stage-2 Prod `R2` | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r2` | `444,344` | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` |

---

## 2. Archives, Restored Outputs & Authoritative `10MB` WRT/IP Reference

Clean production `cmix_neural_r1` and `cmix_neural_r2` use transient scratch storage (`tmpfile()`/unlinked temporary stream) and do not write a persistent post-WRT/IP file on `-c`/`-d`. The authoritative isolated Task `012D1` preflight reference is listed alongside the four `012D2` production outputs:

| Artifact | Path | Size (B) | SHA-256 |
|---|---|---:|---|
| **`10MB` `R1` Archive (`-c`)** | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r1_clean_comp1/r1.cmix` | `1,204,847` | `4784e4787e6f2250bc828d73094116f61a7f99e118040188ece32a74a7cf1e49` |
| **`10MB` `R1` Restored (`-d`)** | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r1_clean_dec/r1_restored.dat` | `10,000,000` | `5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97` |
| **`10MB` `R2` Archive (`-c`)** | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r2_clean_comp1/r2.cmix` | `1,201,592` | `b41b89cce0b68a8bd3c127240e34705755f3c472297a6784aa607cad06e33155` |
| **`10MB` `R2` Restored (`-d`)** | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r2_clean_dec/r2_restored.dat` | `10,000,000` | `5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97` |
| Ref `012D1` `post_wrt` / `post_mbf` | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/preflight_10mb/10mb.post_{wrt,mbf}` | `6,242,255` | `608850be04b9b5f20188b508998caa3a7625a0294226e1106982dcd4cd12cda5` |
| Ref `012D1` `post_ip` / `post_ts` | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/preflight_10mb/10mb.post_{ip,ts}` | `6,240,586` | `1ec8b84352f8595b76f31318a5dbcbf4bce55de74bc6bd68ea7ed2b665baf415` |

---

## 3. Resource Timelines, Snapshots & Run Logs

| Run | Artifact | Path | Size (B) | SHA-256 |
|---|---|---|---:|---|
| `r1_clean_comp1` | `mem_timeline.csv` | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r1_clean_comp1/mem_timeline.csv` | `1,734,402` | `b26374faf7051a695beeebe18f2c0e864642afc95792b32ee37cde875fe5ec30` |
| `r1_clean_comp1` | `smaps_snapshots.json` | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r1_clean_comp1/smaps_snapshots.json` | `294,463` | `486eee6115443f3717ee4e429d8cd6792e560f73908f56fd6218004be659a842` |
| `r1_clean_comp1` | `time_v.txt` | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r1_clean_comp1/time_v.txt` | `949` | `237ea8886cacf51da2d7401bcfd54e690a3b34145f58af2e1d423918c9de3d2a` |
| `r1_clean_comp1` | `stdout.txt` / `stderr.txt` | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r1_clean_comp1/{stdout,stderr}.txt` | `78` / `0` | `bbf9c009e7239ac3c01508a12b1a6a70b974ea193d0a985429d61bf64351fc9a` / `e3b0c442...b855` |
| `r1_clean_comp1` | `run_summary.json` | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r1_clean_comp1/run_summary.json` | `3,336` | `6f8950a0753eca02f843eba239646fb27ca2d2f9ed690b6ba83f5549dbee393c` |
| `r1_clean_dec` | `mem_timeline.csv` | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r1_clean_dec/mem_timeline.csv` | `1,253,402` | `88a4091ffb2c6a5013981fe2b5cbac076604c126229498d24402d58d7a7a974a` |
| `r1_clean_dec` | `smaps_snapshots.json` | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r1_clean_dec/smaps_snapshots.json` | `245,470` | `487b9a8b4a6cf15e4171e29bc78cb147c5f86b9af18bb78e8b6e2201f122d1e6` |
| `r1_clean_dec` | `time_v.txt` | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r1_clean_dec/time_v.txt` | `1,004` | `20d3a9998b4487c137fffcc6ee13bb6153cbf37e3e947fef9b54e8e437295990` |
| `r1_clean_dec` | `stdout.txt` / `stderr.txt` | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r1_clean_dec/{stdout,stderr}.txt` | `78` / `0` | `7149270673899ca07f44bea6bfd592d7ca43998fb4fad30dc7f2dce71ef4f2ba` / `e3b0c442...b855` |
| `r1_clean_dec` | `run_summary.json` | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r1_clean_dec/run_summary.json` | `3,349` | `f0d5d99d56f4c32d8d50f67879e363bcd48f05e9a2529cb86ac6f37ce102b7d5` |
| `r2_clean_comp1` | `mem_timeline.csv` | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r2_clean_comp1/mem_timeline.csv` | `1,543,302` | `61cf62c6eb0090e4b9db6033c73daf4c4ed4352a77383f2db88eadc4865db023` |
| `r2_clean_comp1` | `smaps_snapshots.json` | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r2_clean_comp1/smaps_snapshots.json` | `258,957` | `9093a4d5955ce38653267d1f1e3183efab6843a036225dfed25d97530a5e8876` |
| `r2_clean_comp1` | `time_v.txt` | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r2_clean_comp1/time_v.txt` | `949` | `a95973fde484cbe742fac5ccbdd1977fdf67f4eac30956b7a3e1724e2a586417` |
| `r2_clean_comp1` | `stdout.txt` / `stderr.txt` | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r2_clean_comp1/{stdout,stderr}.txt` | `78` / `0` | `106143e300ac61a7f9e934e92a2cf2c629833f1077ad8041f5e954fe18caa4ce` / `e3b0c442...b855` |
| `r2_clean_comp1` | `run_summary.json` | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r2_clean_comp1/run_summary.json` | `3,336` | `f4c90d019619f77e67193c6190450ab89ba3ef0b954a308803f814c3e8e51afc` |
| `r2_clean_dec` | `mem_timeline.csv` | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r2_clean_dec/mem_timeline.csv` | `1,873,701` | `40aeec5c3c040364496bed06e0606ccf6e40e4bf73054b3eb4a3d8ea8da17b67` |
| `r2_clean_dec` | `smaps_snapshots.json` | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r2_clean_dec/smaps_snapshots.json` | `334,492` | `02e7a34c2da82eb039b2c2c2d421e924b225d9dd0f517fda1518d3e527cb7669` |
| `r2_clean_dec` | `time_v.txt` | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r2_clean_dec/time_v.txt` | `1,005` | `66019b28c3ead461540f894d0de0d4d253aefb1b5b94a9e0b80b0112c457b169` |
| `r2_clean_dec` | `stdout.txt` / `stderr.txt` | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r2_clean_dec/{stdout,stderr}.txt` | `78` / `0` | `28d7b58bcd2c541f5a8b633f191a579bfee340653bb096515faaf6ecc777aeac` / `e3b0c442...b855` |
| `r2_clean_dec` | `run_summary.json` | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r2_clean_dec/run_summary.json` | `3,350` | `a3d06e26b35f3e24cd91c59d56de55e4a6640d876443725d6dc50f6a71a060b8` |

---

## 4. Reports, Raw Data & Scripts

| Deliverable / Script | Path | Size (B) | SHA-256 |
|---|---|---:|---|
| `10MB` Validation Report | `/root/cmix-neif-2.0-neural-stage2-validation/TASK012D2_FASTWEIGHTS_10MB_RUNTIME_VALIDATION.md` | `17,249` | `c8ec25242b9ef999f60d21581cd0a6262bb84179ffd815658c4560b974e62922` |
| Raw Results CSV | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/TASK012D2_RAW_RESULTS.csv` | `1,055` | `9a29faf65edb8590aaec1de9b1f3a83c11d1c00534f13cd491eae7bb2e2663a8` |
| Full JSON Ledger | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/TASK012D2_10MB_SUMMARY.json` | `15,314` | `5958e5b04273a6e684522d7c28f0c68356646d9cf08f179431034f4284e16f2f` |
| Monitored Runner Script | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/run_012d2.py` | `22,854` | `93abec52b4c6a7685bffe2fefc677bf9f344f6b560ea66811bcb466137043788` |

Mirrored Windows deliverables in [`E:\compress\competitive_architecture_research\`](file:///E:/compress/competitive_architecture_research/):
- [`TASK012D2_FASTWEIGHTS_10MB_RUNTIME_VALIDATION.md`](file:///E:/compress/competitive_architecture_research/TASK012D2_FASTWEIGHTS_10MB_RUNTIME_VALIDATION.md)
- [`TASK012D2_INTEGRITY_MANIFEST.md`](file:///E:/compress/competitive_architecture_research/TASK012D2_INTEGRITY_MANIFEST.md)
- [`TASK012D2_RAW_RESULTS.csv`](file:///E:/compress/competitive_architecture_research/TASK012D2_RAW_RESULTS.csv)

---

## 5. Final System State & Scope Compliance

- **Active `cmix` / build processes:** None (`0` running)
- **Host memory:** `9,243 MiB` available (`0 MiB` swap used / `3,072 MiB` free)
- **Out-of-scope workloads executed:** **None** (`diag`, repeated `comp2`, `20MB`, `50MB`, `100MB`, `enwik9`, `comp9 -e`, and Task `012E` were not executed)
