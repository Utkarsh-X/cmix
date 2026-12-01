# TASK012D2 — FASTWEIGHTS 10MB CONTROLLED COMPRESSION EVALUATION REPORT

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** Task Order `012D2` (`10MB` Clean Production `R1` vs `R2` Comparison)  
**Production Workspace:** `/root/cmix-neif-2.0-neural-stage2/` (unmodified)  
**Result Directory:** `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/`  

---

## 1. Executive Summary

Task Order `012D2` executed the first controlled `10MB` production comparison between `R1` (`TF1 ON, FastWeights OFF`) and `R2` (`TF1 ON, FastWeights ON`) on `/root/benchmark/enwik8_10mb.dat` (`10,000,000` B) using the unmodified Stage-2 production binaries under `CMIX_NEURAL_VOCAB=208`, strict single-process serialization, and live `/proc` + `/usr/bin/time -v` resource monitoring.

- **R1 vs R2 Compression Result:** `R1` compressed `10,000,000` B to **`1,204,847` B** (`0.963878` raw bpb) and `R2` compressed it to **`1,201,592` B** (`0.961274` raw bpb) — an absolute reduction of **`-3,255` B** (**`-0.270159%`**, **`-0.002604` raw bpb**). The incremental FastWeights gain observed on `100KB` (`-47` B, `-0.3527%`) and `1MB` (`-374` B, `-0.3116%`) expands `8.70×` in raw bytes on `10MB` while declining modestly in percentage terms (`-0.2702%`).
- **Exact Lossless Restoration:** Both `r1_clean_dec` and `r2_clean_dec` exited `0`, restored exact `10,000,000`-byte outputs with `SHA-256 = 5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97`, and passed `cmp -s` (`rc=0`).
- **Resource & PPMd Gate Compliance:** All four runs executed with **`0` major page faults**, **`0` swaps**, Peak RSS **`5,674,764–5,677,052 KiB` (`5.412–5.414 GiB`)** (well below the `7.00 GiB` stop limit and `8.00 GiB` ceiling), clean byte-`256` `PPMd` shrink (`1,048,584 KiB -> 65,544 KiB`), steady `RssShmem` locked at **`65,544 KiB`** across the remainder of every run, and symmetric `ppm.page` disk spill of **`95,096,832` B (`90.69 MiB`)** across all four runs.

**Final Verdict:** **`PASS — 10MB CONTROLLED VALIDATION`**

---

## 2. Fixture and Asset Hashes

All fixtures and shared model assets were SHA-256-verified before every run and after Run 4:

| Asset | Path | Size (B) | SHA-256 |
|---|---|---:|---|
| **`10MB` Corpus** | `/root/benchmark/enwik8_10mb.dat` | `10,000,000` | `5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97` |
| **Dictionary** | `/root/cmix-neif-2.0-src/dictionary/english.dic` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| **TF1 Weights** | `/root/cmix-neif-2.0-neural-stage2-validation/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |

---

## 3. Production Binary Verification

Zero builds were performed and all immutable workspaces (`/root/cmix-neif-2.0-src/`, `/root/cmix-neif-2.0-neural/`, `/root/cmix-neif-2.0-neural-stage1/`, `/root/cmix-neif-2.0-neural-stage2/`) remained untouched (`git -C /root/cmix-neif-2.0-src status -s = ""`, commit `35d1957a5074db802fc134126afc77b76d931761`):

| Component | Path | Size (B) | SHA-256 | Status |
|---|---|---:|---|---|
| **Stage-2 Prod `R1`** | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r1` | `433,080` | `aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8` | Verified pre & post |
| **Stage-2 Prod `R2`** | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r2` | `444,344` | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` | Verified pre & post |
| Stage-0 `cmix_neural` | `/root/cmix-neif-2.0-neural/cmix_neural` | `480,248` | `5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe` | Verified intact |

Configuration in force across both binaries: `TF1 ON`, `FastWeights` (`OFF` in `R1`, `ON` in `R2`), `BITLSTM OFF`, `SEMCACHE OFF`, `Gate = kZoneNone`, `Prompt OFF`, `Z3 OFF`, `enwik9` metadata automata `OFF`, `CMIX_NEURAL_VOCAB=208`.

---

## 4. Four-Run Execution Results

Executed sequentially via `run_012d2.py` (`CMIX_NEURAL_VOCAB=208`, `/usr/bin/time -v`, `0.25 s` live polling):

| Run ID | Cfg | Mode | RC | Output (B) | Wall (s / h:m:s) | User (s) | Sys (s) | CPU | Peak RSS (KiB / GiB) | MajFlt | MinFlt | FS In / Out | Swaps | Pre / Post Avail (KiB) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `r1_clean_comp1` | `R1` | `-c` | `0` | `1,204,847` | `4,094.00` (`1:08:14`) | `4,028.86` | `60.35` | `99%` | `5,674,764` (`5.412`) | `0` | `2,735,967` | `0` / `2,868,888` | `0` | `9,473,800` / `9,597,872` |
| `r1_clean_dec` | `R1` | `-d` | `0` | `10,000,000` | `2,965.39` (`49:25.39`) | `2,906.51` | `54.73` | `99%` | `5,677,052` (`5.414`) | `0` | `2,734,533` | `0` / `2,575,296` | `0` | `9,596,168` / `9,593,884` |
| `r2_clean_comp1` | `R2` | `-c` | `0` | `1,201,592` | `3,637.00` (`1:00:37`) | `3,583.84` | `48.86` | `99%` | `5,675,560` (`5.413`) | `0` | `2,736,064` | `0` / `2,922,040` | `0` | `9,484,028` / `9,592,324` |
| `r2_clean_dec` | `R2` | `-d` | `0` | `10,000,000` | `4,508.00` (`1:15:08`) | `4,440.78` | `62.01` | `99%` | `5,676,760` (`5.414`) | `0` | `2,734,098` | `0` / `2,737,496` | `0` | `9,582,668` / `9,585,452` |

Internal coding/decoding wall times printed by `cmix` (`stdout.txt`, each accompanied by `dictionary: Loaded 54857 words` and empty `stderr.txt`):
- `r1_clean_comp1`: `10000000 bytes -> 1204847 bytes in 4088.46 s.`
- `r1_clean_dec`: `1204847 bytes -> 10000000 bytes in 2961.13 s.`
- `r2_clean_comp1`: `10000000 bytes -> 1201592 bytes in 3631.74 s.`
- `r2_clean_dec`: `1201592 bytes -> 10000000 bytes in 4502.64 s.`

---

## 5. `R1` / `R2` Archive Comparison

| Metric | `R1` (`TF1 ON, FW OFF`) | `R2` (`TF1 ON, FW ON`) | Difference (`R2 - R1`) |
|---|---:|---:|---|
| **Archive Bytes** | `1,204,847` B | `1,201,592` B | **`-3,255` B** |
| **Archive SHA-256** | `4784e4787e6f2250bc828d73094116f61a7f99e118040188ece32a74a7cf1e49` | `b41b89cce0b68a8bd3c127240e34705755f3c472297a6784aa607cad06e33155` | Distinct compressed streams |
| **Percentage Size Change** | Baseline | `-0.270159%` | **`0.2702%` smaller** |
| **Raw Bits per Byte (`bytes * 8 / 10,000,000`)** | `0.963878` bpb | `0.961274` bpb | **`-0.002604` raw bpb** |
| **Post-WRT/IP bpb (`bytes * 8 / 6,240,586`)** | `1.544530` bpb | `1.540358` bpb | `-0.004172` stream bpb |

*(Note: `100KB` and `1MB` `Stage 2` tests ran identical `208`-token vocabulary, `english.dic`, and `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5`.)*

---

## 6. Exact Roundtrip Verification

Both decompression processes executed independently after their respective compression runs and restored byte-identical `10,000,000`-byte outputs:

| Run | Exit Code | Restored Bytes | `cmp -s` vs `enwik8_10mb.dat` | Restored SHA-256 | Match |
|---|---:|---:|---:|---|---|
| `r1_clean_dec` | `0` | `10,000,000` | `0` (`rc=0`) | `5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97` | Exact |
| `r2_clean_dec` | `0` | `10,000,000` | `0` (`rc=0`) | `5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97` | Exact |

---

## 7. Preprocessing Consistency

- **Limitation Observed on Clean Production Runs:** Neither `cmix_neural_r1` nor `cmix_neural_r2` leaves behind an exported transformed `.wrt`/`.ts` file (their internal preprocessing uses transient `tmpfile()`/unlinked scratch during `-c`, leaving only `.dict` plus standard outputs in `residual_files`). Per Task `012D2` rules, production binaries were not modified to dump `.wrt`.
- **Authoritative Preflight & Indirect Parity Evidence:** Both runs shared the identical SHA-256-verified `enwik8_10mb.dat` input (`5985c81c...`), identical `english.dic` (`0ab9f2d2...`), identical `CMIX_NEURAL_VOCAB=208`, and `weights-...c5` (`729694cb...`). Per the calibrated Task `012D1` `wrt_preflight` measurement (`TASK012D1_4MB_RESOURCE_PREFLIGHT.md`), this input/vocabulary deterministically yields `post_wrt = 6,242,255` B and `post_ip = post_ts = 6,240,586` B (`SHA-256 = 1ec8b84352f8595b76f31318a5dbcbf4bce55de74bc6bd68ea7ed2b665baf415`), well below the `8,000,000` B hard gate and `DYN_HALTE = 8,388,608` B. Consistently, all four clean runs hit the exact same `ppm.page` disk spill (`95,096,832` B) and byte-exact `10,000,000`-byte roundtrips.

---

## 8. `PPMd` Memory Lifecycle

Live polling across `/proc/<pid>/status`, `/proc/<pid>/smaps`, and `ppm.page` captured the identical `hilfs=1` lifecycle across all four `10MB` runs:

| Phase / Metric | `r1_clean_comp1` | `r1_clean_dec` | `r2_clean_comp1` | `r2_clean_dec` |
|---|---:|---:|---:|---:|
| Initial `/memfd:ppmd_page` growth | `t=0.76s..2.64s` (`1,048,584 KiB`) | `t=3.83s..8.16s` (`1,048,584 KiB`) | `t=0.77s..2.12s` (`1,048,584 KiB`) | `t=3.83s..5.98s` (`1,048,584 KiB`) |
| Byte-`256` Shrink Time (`RssShmem` clamp) | `t = 4.31 s` | `t = 9.82 s` | `t = 3.23 s` | `t = 7.95 s` |
| **Post-Shrink `RssShmem` Min Nonzero (`KiB`)** | **`65,544`** | **`65,544`** | **`65,544`** | **`65,544`** |
| **Post-Shrink `RssShmem` Max (`KiB`)** | **`65,544`** | **`65,544`** | **`65,544`** | **`65,544`** |
| `ppm.page` Virtual Mapped Size (B) | `14,680,064,000` | `14,680,064,000` | `14,680,064,000` | `14,680,064,000` |
| **`ppm.page` Peak Disk Spill (B)** | **`95,096,832`** | **`95,096,832`** | **`95,096,832`** | **`95,096,832`** |

1. Every run initially committed `1,048,584 KiB` (`1,024 MiB` cache + `8 KiB` trailing page) inside `/memfd:ppmd_page (deleted)`.
2. At byte `256` (`4.31 s` / `9.82 s` in `R1`; `3.23 s` / `7.95 s` in `R2`), `ppmd_page` shrunk cleanly and held the `/memfd:ppmd_page` resident footprint locked at **`65,544 KiB` (`64.008 MiB`, `ShmemPmdMapped = 0 KiB`)** through EOF — zero regrowth occurred across the `6,240,586`-byte transformed stream (`< 8,388,608` B `DYN_HALTE`).
3. Once PPMd arenas exceeded `64 MiB`, cold blocks paged identically to disk: `ppm.page` allocated size climbed cleanly to **`95,096,832` B (`90.691 MiB`)** (`23,217 × 4,096` B) in **all four runs** without elevating `RssShmem` or `majflt`.

---

## 9. RSS and Memory Timelines

Live `/proc/<pid>/status` and `/proc/<pid>/smaps_rollup` monitoring (`15,011` / `10,886` / `13,371` / `16,249` samples at ~`0.27 s` spacing) verified smooth bounded memory behavior:

- **Peak RSS Parity Across `R1` and `R2`:**
  - `R1 -c` vs `R2 -c`: `5,674,764 KiB` (`5.412 GiB`) vs `5,675,560 KiB` (`5.413 GiB`) -> **`+796 KiB` (`+0.78 MiB`)**.
  - `R1 -d` vs `R2 -d`: `5,677,052 KiB` (`5.414 GiB`) vs `5,676,760 KiB` (`5.414 GiB`) -> **`-292 KiB` (`-0.29 MiB`)**.
  - `FastWeights` added essentially **`~0 MiB` (`< 1 MiB`)** net RSS at `10MB`, consistent with `100KB` and `1MB`.
- **Huge-Page (`AnonHugePages`) Collapse Behavior:** All four runs showed the expected startup `init` collapse (`~463–479 MiB`), steady working-set ramp (`~480 -> ~718 MiB`), the main **`1 MiB` `HUGEPAGE_TICK`** surge collapsing `~4.4 GiB` in place (`t=662..681 s` in `R1 -c` `710,656 -> 5,171,200 KiB`; `t=503..517 s` in `R1 -d`; `t=534..552 s` in `R2 -c`; `t=739..762 s` in `R2 -d`) with negligible net `VmRSS` jump, followed by **`2 MiB`** (`-> ~5.25–5.26 GiB` `AnonHugePages`) and **`4 MiB`** (`-> ~5.27–5.29 GiB` `AnonHugePages`) tick promotions, peaking at **`5,294,080–5,308,416 KiB` (`5.05–5.06 GiB`)** `AnonHugePages` (`~93.3%–93.5%` of total `VmRSS`, primarily `4,792,320–4,794,368 KiB` inside the `5,450–5,451 MiB` main classical arena).

---

## 10. Runtime Comparison

| Mode | `R1` Wall (s) | `R2` Wall (s) | Difference (`R2 - R1`) | `R1` User / Sys (s) | `R2` User / Sys (s) |
|---|---:|---:|---:|---:|---:|
| **Compression (`-c`)** | `4,094.00` (`68m14s`) | `3,637.00` (`60m37s`) | **`-457.00 s` (`-11.16%`)** | `4,028.86` / `60.35` | `3,583.84` / `48.86` |
| **Decompression (`-d`)** | `2,965.39` (`49m25s`) | `4,508.00` (`75m08s`) | **`+1,542.61 s` (`+52.02%`)** | `2,906.51` / `54.73` | `4,440.78` / `62.01` |

Because only one compression and one decompression execution per configuration was performed under clean production binaries without hardware frequency/thermal instrumentation, `R2 - R1` runtime differences (`-11.16%` in `-c` vs `+52.02%` in `-d`) reflect single-run wall-time variability at `99%` CPU (`0` swap, `0` major faults); no physical cause such as CPU throttling is inferred from runtime alone. Notice total wall time across all 4 sequential runs was `15,204.39 s` (`4h 13m 24s`).

---

## 11. Resource Gate Compliance

| Stop Condition / Gate | Required Threshold | Worst Observed Across Runs 1–4 | Status |
|---|---|---|---|
| Pre-Run `MemAvailable` | `>= 7,500 MiB` | `9,253 MiB` (`9,473,800 KiB`) | **PASS** |
| Pre-Run / Live / Time-v Swap | `0 MiB` (`swaps == 0`) | `0 MiB` / `0` | **PASS** |
| Peak RSS (`VmRSS` & `max_rss_kb`) | `<= 7.00 GiB` stop / `< 8.00 GiB` hard cap | `5,677,052 KiB` (`5.414 GiB`, `live max 5,677,756 KiB`) | **PASS** |
| Major Page Faults (`majflt`) | `<= 5` | `0` on all 4 runs | **PASS** |
| Steady-State `RssShmem` | `~64 MiB`, no unexplained regrowth | Locked at `65,544 KiB` (`64.008 MiB`) post-shrink | **PASS** |
| Concurrency | Strict single-process | `0` concurrent builds or `cmix` jobs | **PASS** |

---

## 12. Historical `100KB` / `1MB` / `4MB` / `10MB` Comparison

| Fixture | Raw Bytes | Post-WRT/IP Bytes | `R1` Archive (B / Raw bpb) | `R2` Archive (B / Raw bpb) | `R2 - R1` Delta (B) | Relative Gain | Raw bpb Delta | Clean `-c` Peak RSS (`R2`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`100KB`** (`012C1`) | `100,000` | `55,608` | `13,327` (`1.066160`) | `13,280` (`1.062400`) | **`-47`** | **`-0.3527%`** | `-0.003760` | `4,385,224` (`4.182 GiB`) |
| **`1MB`** (`012C2`) | `1,000,000` | `599,778` | `120,039` (`0.960312`) | `119,665` (`0.957320`) | **`-374`** | **`-0.3116%`** | `-0.002992` | `5,532,968` (`5.277 GiB`) |
| **`4MB`** (`012D1`) | `4,000,000` | `2,449,847` | *Not run* | `484,496` (`0.968992`) | *N/A* | *N/A* | *N/A* | `5,624,268` (`5.364 GiB`) |
| **`10MB`** (`012D2`) | `10,000,000` | `6,240,586` | `1,204,847` (`0.963878`) | `1,201,592` (`0.961274`) | **`-3,255`** | **`-0.2702%`** | `-0.002604` | `5,675,560` (`5.413 GiB`) |

**Scaling & Generalization Assessment:**
- **Compression Effect:** The FastWeights compression advantage persists cleanly across `100KB`, `1MB`, and `10MB`, scaling in raw byte savings (`47 -> 374 -> 3,255` B; `8.70×` from `1MB` to `10MB` alongside `10.40×` stream growth), while its relative improvement declines smoothly (`-0.3527%` -> `-0.3116%` -> `-0.2702%`, `-0.003760` -> `-0.002992` -> `-0.002604` raw bpb). Note these numbers remain **fixture-specific** measurements on `enwik8` prefixes under isolated Stage-2 (`BITLSTM=0, SEMCACHE=0`); they should not be over-generalized to unseen corpora or to the full architecture once `BITLSTM` and `SEMCACHE` are active.
- **Memory Scaling:** Peak RSS appears well-saturated beyond `1MB` (`5.279 GiB` @ `1MB` -> `5.365 GiB` @ `4MB` -> `5.414 GiB` @ `10MB`, only `+49.9 MiB` from `4MB` to `10MB`), confirming fixed-capacity classical arenas dominate RSS while `PPMd` remains safely clamped at `65,544 KiB`.

---

## 13. Limitations and Unresolved Issues

1. **No Repeated Compression Run at `10MB`:** Because Task `012D2` authorized only one clean `-c` per configuration (`r1_clean_comp1`, `r2_clean_comp1`), archive-hash repeatability was **not** independently re-established at `10MB` (previously verified via `comp1 == comp2` at `100KB` and `1MB`).
2. **Transformed Stream Export:** Clean production binaries do not emit persistent `.wrt`/`.ts` files; internal stream equality rests on verified shared inputs, identical Task `012D1` WRT/IP preflight (`6,240,586` B), symmetric `ppm.page` spill (`95,096,832` B), and exact roundtrips.
3. **No Internal FastWeights Counter Telemetry on `10MB`:** Clean production binaries (`NEURAL_DIAGNOSTICS=0`) were required here, so `10MB` internal `dW` norm / `.p32` / article-break counters were not collected.
4. **PPMd Regrowth Ceiling Beyond `10MB`:** Although `10MB` stayed safely at `64 MiB` `RssShmem`, `6,240,586` B is only `~2.15 MiB` below `DYN_HALTE = 8,388,608` B. **Any larger corpus (`>= 14 MB` raw `enwik8`, e.g., `20MB`/`50MB`/`100MB`) will cross `DYN_HALTE` and unlock `ppmd_page` regrowth up to `deckel = 9.75 GiB`**, which would breach the `8.00 GiB` RSS ceiling and exhaust `9.71 GiB` host RAM unless `ppmd_page.h` clamps are audited/adjusted first.

---

## 14. Final Verdict & Next-Step Conclusion

**Verdict:** **`PASS — 10MB CONTROLLED VALIDATION`**

**Evidence-Based Conclusion on Larger-Scale Evaluation:**
- Stage 2 (`TF1 + FastWeights`) is now functionally, numerically, and resource-validated through `10MB` (`-3,255` B, `-0.2702%`, exact restoration, `5.414 GiB` Peak RSS).
- However, larger `Stage 2` tests (`20MB`, `50MB`, `100MB`) are **NOT immediately safe on unmodified binaries** on this `9.71 GiB` host because `enwik8` post-WRT/IP streams above `8,388,608` model bytes (`>= 14 MB` raw) will unlock `ppmd_page` regrowth toward `9.75 GiB`.
- Therefore, the evidence **justifies advancing to Stage 3 / `BITLSTM` planning & implementation on `<= 10MB`** (or auditing/capping `ppmd_page.h` regrowth in an isolated build before attempting `> 10MB`), rather than launching unmodified `> 10MB` runs directly.

**Task Order `012E` or any experiment above `10MB` has NOT been started.**
