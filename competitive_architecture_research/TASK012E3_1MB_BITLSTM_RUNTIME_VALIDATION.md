# TASK012E3 — 1MB BITLSTM CLEAN PRODUCTION COMPARISON REPORT

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** Task Order `012E3` — Stage 3 `BITLSTM` `1MB` Scale Validation  
**Stage 3 Binary Workspace:** `/root/cmix-neif-2.0-neural-stage3/` (unmodified)  
**Result Directory:** `/root/cmix-neif-2.0-neural-stage3-validation/results_012e3_1mb/`

---

## 1. Executive Summary

Task Order `012E3` executed the clean production `1MB` comparison between Stage 3 `R3` (`TF1 + FastWeights + BITLSTM`) and the Stage 2 `R2` control (`TF1 + FastWeights`, `BITLSTM OFF`) on `/root/benchmark/enwik8_1mb.dat` (`1,000,000` B) across six strictly serialized executions (`R2 comp1`, `R3 comp1`, `R2 comp2`, `R3 comp2`, `R2 dec`, `R3 dec`).

- **Historical Control Parity (`R2`):** Fresh `R2` compression matched the Task `012C2` `R2` `1MB` control archive byte-for-byte (**`119,665` B**, `SHA-256 = 614931dea2ad3baf7d62c4c293e6a9ddfec04663f42343f36f03744104b35556`).
- **Functional Execution & Exact Roundtrip (`R2` & `R3`):** All six executions exited with return code `0`, empty `stderr.txt`, and exact lossless restoration (`1,000,000` B, `cmp -s` exit `0`, restored `SHA-256 = 369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad`).
- **Archive Determinism:** Both configurations produced bit-identical archives across clean repeats (`r2_comp1 == r2_comp2` = `119,665` B; `r3_comp1 == r3_comp2` = `119,826` B, `SHA-256 = 28c72fc5c60e09841145b8fbf71adf0c919f84cdb8b81ede10d87ec39e8f8ac9`, `cmp -s` exit `0`).
- **Archive Size Comparison (`1MB`):** `R3` produced a **`+161` B (`+0.134542%`, `+0.001288` raw bpb)** larger archive than `R2` (`119,826` B vs `119,665` B). While the relative per-byte penalty is smaller than at `100KB` (`+0.278614%`), `R3` remains worse than `R2` and is **not** promoted as a compression improvement; a dedicated diagnostic attribution task is recommended before scaling to `4MB+`.
- **Resource & `PPMd` Safety:** Peak RSS stayed within **`5,533,068–5,535,792 KiB` (`5.277–5.279 GiB`)** (`~1.72 GiB` below the `7.00 GiB` stop limit), with **`0` major page faults**, **`0` swaps**, and clean byte-`256` `PPMd` shrink (`1,048,584 KiB -> 65,544 KiB`, `0` regrowth).

**Final Verdict:** **`PASS — 1MB FUNCTIONAL VALIDATION`** *(applies strictly to the tested `1MB` prefix)*

---

## 2. Immutable Baseline Verification

Verified before Run 1 and re-verified after Run 6 with zero rebuilds or modifications:

| Baseline Asset | Path | Size (B) | SHA-256 / Repository State |
|---|---|---:|---|
| Pinned Upstream Repo | `/root/cmix-neif-2.0-src/` | — | Commit `35d1957a5074db802fc134126afc77b76d931761`, `git status -s = ""` |
| Stage-0 `cmix_neural` | `/root/cmix-neif-2.0-neural/cmix_neural` | `480,248` | `5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe` |
| Stage-1 `cmix_neural_r1` | `/root/cmix-neif-2.0-neural-stage1/cmix_neural_r1` | `433,080` | `aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8` |
| Stage-2 `cmix_neural_r2` | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r2` | `444,344` | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` |
| **Stage-3 `R2` Control** | `/root/cmix-neif-2.0-neural-stage3/cmix_neural_r2` | `444,344` | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` |
| **Stage-3 `R3` BITLSTM ON** | `/root/cmix-neif-2.0-neural-stage3/cmix_neural_r3` | `499,896` | `118b1afd3f567e272c5dda5ab82e660b50b778ffebc0f40cdae60170e5715604` |

Stage-3 workspace `git status -s` (`pre_012e3_stage3_git_status.txt` == `post_012e3_stage3_git_status.txt`, `409` B, `SHA-256 = 7d1b4812adc29d568a1853191907dc66862828c6a18293d9206b6d40879c2271`) remained completely unchanged.

---

## 3. Fixture and Shared Asset Hashes

Verified before and after every execution:

| Asset | Path | Size (B) | SHA-256 |
|---|---|---:|---|
| **`1MB` Benchmark Fixture** | `/root/benchmark/enwik8_1mb.dat` | `1,000,000` | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` |
| **Shared Dictionary** | `/root/cmix-neif-2.0-src/dictionary/english.dic` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| **TF1 Frozen Weights** | `/root/cmix-neif-2.0-neural-stage3/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |

*(Each isolated `<run_dir>` symlinked `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` to `/root/cmix-neif-2.0-neural-stage3/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` without copying weights, and passed `/root/cmix-neif-2.0-src/dictionary/english.dic` on the CLI.)*

### Historical Preprocessing Reference (`Task 012C2`)

Clean production binaries did not re-export the transformed stream in this task. Per the calibrated Task `012C2` reference for `enwik8_1mb.dat`:
- Post-WRT stream length: `599,872` bytes.
- Post-IP/TS stream length: `599,778` bytes (`SHA-256 = fa663ba0994b63b6b99fdb280f3793f913a4bd3b6d576754c779457dfbe076c9`).
- Calibrated transformed size (`599,778` B) sits comfortably below the PPMd `DYN_HALTE = 8,388,608` threshold.

---

## 4. Runtime Configuration

- **CLI Invocation:** `/usr/bin/time -v -o <run_dir>/time_v.txt <binary> <-c|-d> /root/cmix-neif-2.0-src/dictionary/english.dic <input> <output>` from isolated `cwd = <run_dir>`.
- **Effective Child Environment (`/proc/<pid>/environ` on all 6 runs):**
  - `CMIX_NEURAL_VOCAB=208`
  - `HOME=/root`
  - `LANG=C.UTF-8`
- **Subsystem Matrix:** `TF1=ON`, `FastWeights=ON`, `BITLSTM` (`OFF` in `R2`, `ON` in `R3`), `SEMCACHE=OFF`, `Gate=kZoneNone`, `Prompt=OFF`, `Z3=OFF`, `enwik9 metadata automata=OFF`, `Vocabulary=208`.
- **Unverified Internal Telemetry Note:** Clean production binaries emit only dictionary load confirmation (`dictionary: Loaded 54857 words`) and final byte/time summary to `stdout.txt`. Internal C++ `vocab_frozen::g_aux` and `bit_head::AuxOff()` states and per-bit `BITLSTM` delta/invocation counts are not directly verified by runtime counter output under clean-binary rules.

---

## 5. Six-Run Results

Executed sequentially (`TASK012E3_1MB_RAW_RESULTS.csv`):

| Run | Run ID | Cfg | Op | RC | Output (B) | Output SHA-256 | Wall (s) | User / Sys (s) | CPU | Peak RSS (`KiB` / `GiB`) | Maj / Min Flt | Swaps | Pre / Post Avail (`KiB`) |
|---|---|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `r2_clean_comp1` | `R2` | `-c` (`#1`) | `0` | `119,665` | `614931de...b35556` | `311.26` | `298.48` / `12.26` | `99%` | `5,533,352` (`5.277`) | `0` / `2,698,529` | `0` | `9,578,056` / `9,575,712` |
| 2 | `r3_clean_comp1` | `R3` | `-c` (`#1`) | `0` | `119,826` | `28c72fc5...f8ac9` | `298.21` | `285.43` / `12.64` | `99%` | `5,533,088` (`5.277`) | `0` / `2,698,634` | `0` | `9,574,764` / `9,584,116` |
| 3 | `r2_clean_comp2` | `R2` | `-c` (`#2`) | `0` | `119,665` | `614931de...b35556` | `290.44` | `278.16` / `12.83` | `100%` | `5,533,160` (`5.277`) | `0` / `2,698,619` | `0` | `9,575,436` / `9,588,804` |
| 4 | `r3_clean_comp2` | `R3` | `-c` (`#2`) | `0` | `119,826` | `28c72fc5...f8ac9` | `277.84` | `266.08` / `11.09` | `99%` | `5,533,068` (`5.277`) | `0` / `2,698,546` | `0` | `9,585,696` / `9,593,880` |
| 5 | `r2_clean_dec` | `R2` | `-d` | `0` | `1,000,000` | `369b6889...552cad` | `256.98` | `246.53` / `10.17` | `99%` | `5,535,792` (`5.279`) | `0` / `2,696,865` | `0` | `9,591,608` / `9,595,496` |
| 6 | `r3_clean_dec` | `R3` | `-d` | `0` | `1,000,000` | `369b6889...552cad` | `282.16` | `272.06` / `10.54` | `100%` | `5,535,028` (`5.279`) | `0` / `2,696,615` | `0` | `9,578,172` / `9,580,760` |

Internal `cmix` `stdout.txt` reported lines (`stderr.txt` = `0` B on all 6 runs):
- `r2_clean_comp1`: `1000000 bytes -> 119665 bytes in 310.16 s.`
- `r3_clean_comp1`: `1000000 bytes -> 119826 bytes in 297.29 s.`
- `r2_clean_comp2`: `1000000 bytes -> 119665 bytes in 290.43 s.`
- `r3_clean_comp2`: `1000000 bytes -> 119826 bytes in 276.67 s.`
- `r2_clean_dec`: `119665 bytes -> 1000000 bytes in 256.68 s.`
- `r3_clean_dec`: `119826 bytes -> 1000000 bytes in 282.59 s.`

---

## 6. Compression Determinism

| Configuration | `comp1` Bytes / SHA-256 | `comp2` Bytes / SHA-256 | Exit Codes | `cmp -s` | Status |
|---|---|---|---|---:|---|
| **`R2` Control** | `119,665` / `614931dea2ad3baf7d62c4c293e6a9ddfec04663f42343f36f03744104b35556` | Identical | `0` == `0` | `0` (`rc=0`) | **Deterministic & `012C2`-matched** |
| **`R3` BITLSTM ON** | `119,826` / `28c72fc5c60e09841145b8fbf71adf0c919f84cdb8b81ede10d87ec39e8f8ac9` | Identical | `0` == `0` | `0` (`rc=0`) | **Deterministic** |

`r2_clean_comp1` was verified immediately after Run 1 against the historical Task `012C2` `R2` archive (`119,665` B, `614931dea2ad3baf7d62c4c293e6a9ddfec04663f42343f36f03744104b35556`) before proceeding to Run 2.

---

## 7. Exact Roundtrip Validation

Separate-process `-d` decoding used each configuration's `comp1` archive (`r2_comp1.cmix` and `r3_comp1.cmix`):

| Run ID | Input Archive | Exit Code | Restored Size | Restored SHA-256 | `cmp -s` vs `enwik8_1mb.dat` | Status |
|---|---|---:|---:|---|---:|---|
| `r2_clean_dec` | `r2_comp1.cmix` (`119,665` B) | `0` | `1,000,000` B | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` | `0` | **Bit-exact** |
| `r3_clean_dec` | `r3_comp1.cmix` (`119,826` B) | `0` | `1,000,000` B | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` | `0` | **Bit-exact** |

---

## 8. Archive Size Comparison (`enwik8_1mb.dat`)

| Metric | `R2` (`TF1 + FW`) | `R3` (`TF1 + FW + BITLSTM`) | Delta (`R3 - R2`) |
|---|---:|---:|---:|
| **Archive Size (B)** | `119,665` | `119,826` | **`+161` B** |
| **Relative Size Change** | Baseline | **`+0.134542%`** | **`+0.1345%` larger** |
| **Raw Bits per Byte (`bytes * 8 / 1,000,000`)** | `0.957320` bpb | `0.958608` bpb | **`+0.001288` raw bpb** |

Because `R3` produced a larger archive than `R2` (`+161` B), Stage 3 `R3` is **not** promoted as a compression improvement on `1MB` under `SEMCACHE=OFF`. Consistent with Task `012E3` Section 8, a dedicated diagnostic attribution investigation is recommended before any further corpus scaling (`4MB+`).

---

## 9. `100KB` vs `1MB` Trend

| Fixture | Input Size (B) | `R2` Archive (B) | `R3` Archive (B) | `R3 - R2` (B) | Relative Delta (`%`) | `R2` Raw bpb | `R3` Raw bpb | Delta bpb (`R3 - R2`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`100KB` (`012E2`)** | `100,000` | `13,280` | `13,317` | **`+37`** | `+0.278614%` | `1.062400` | `1.065360` | `+0.002960` |
| **`1MB` (`012E3`)** | `1,000,000` | `119,665` | `119,826` | **`+161`** | `+0.134542%` | `0.957320` | `0.958608` | `+0.001288` |

Distinguishing the four observable axes from internal attribution:
1. **Repeated Compression Determinism:** Verified for both `R2` and `R3` at `100KB` and `1MB`.
2. **Exact Decoder Correctness:** Verified via separate-process `-d` and `cmp -s == 0` at both `100KB` and `1MB`.
3. **End-to-End Archive Effect:** Negative (larger archive) in both tests (`+37` B at `100KB`, `+161` B at `1MB`). The relative per-byte loss roughly halved from `+0.2786%` (`+0.002960` bpb) at `100KB` to `+0.1345%` (`+0.001288` bpb) at `1MB`, while the absolute byte penalty grew by `+124` B across the additional `900,000` bytes. These measurements apply strictly to `enwik8_100kb.dat` and `enwik8_1mb.dat` and are not extrapolated to `4MB`, `10MB`, or `enwik9`.
4. **Runtime Performance:** Neutral/within single-host scheduling variance.
5. **Internal Prediction Attribution:** Unverified in clean production runs (no probability tracing or counter telemetry enabled).

---

## 10. Memory and `PPMd` Lifecycle

All six runs stayed cleanly below the `7.00 GiB` (`7,340,032 KiB`) and `8.00 GiB` (`8,388,608 KiB`) ceilings, with zero swaps and zero major page faults:

| Run ID | Peak RSS (`KiB` / `GiB`) | `majflt` / `minflt` | `swaps` | `PPMd` Peak `RssShmem` (`KiB`) | Post-Shrink Steady `RssShmem` Min/Max (`KiB`) | `ppm.page` Max Size / Disk (`B`) | Max `AnonHugePages` (`KiB`) | `smaps` Snaps |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `r2_clean_comp1` | `5,533,352` (`5.277`) | `0` / `2,698,529` | `0` | `1,048,584` (`t=1.85s`) | `65,544` / `65,544` (`t>=2.94s`) | `14,680,064,000` / `12,288` | `716,800` | `20` |
| `r3_clean_comp1` | `5,533,088` (`5.277`) | `0` / `2,698,634` | `0` | `1,048,584` (`t=1.59s`) | `65,544` / `65,544` (`t>=2.68s`) | `14,680,064,000` / `12,288` | `714,752` | `18` |
| `r2_clean_comp2` | `5,533,160` (`5.277`) | `0` / `2,698,619` | `0` | `1,048,584` (`t=1.59s`) | `65,544` / `65,544` (`t>=2.68s`) | `14,680,064,000` / `12,288` | `714,752` | `18` |
| `r3_clean_comp2` | `5,533,068` (`5.277`) | `0` / `2,698,546` | `0` | `1,048,584` (`t=1.86s`) | `65,544` / `65,544` (`t>=2.97s`) | `14,680,064,000` / `12,288` | `716,800` | `18` |
| `r2_clean_dec` | `5,535,792` (`5.279`) | `0` / `2,696,865` | `0` | `1,048,584` (`t=1.32s`) | `65,544` / `65,544` (`t>=2.40s`) | `14,680,064,000` / `12,288` | `729,088` | `16` |
| `r3_clean_dec` | `5,535,028` (`5.279`) | `0` / `2,696,615` | `0` | `1,048,584` (`t=1.06s`) | `65,544` / `65,544` (`t>=2.13s`) | `14,680,064,000` / `12,288` | `727,040` | `18` |

*(Note: During final process exit in `r3_clean_dec`, `t=274.44 s` captured `ppmd_page` teardown where `RssShmem` dropped cleanly to `0` after `ppm.page` was unlinked; throughout execution from byte `256` shrink to teardown, `RssShmem` remained strictly flat at `65,544 KiB` in every run.)*

`R3` Peak RSS differed from `R2` by `-264 KiB` (`comp1`), `-92 KiB` (`comp2`), and `-764 KiB` (`dec`) — effectively zero memory overhead beyond normal allocator/page variance.

---

## 11. Runtime Comparison

| Operation | `R2` Wall (s) | `R3` Wall (s) | `R3 - R2` Delta |
|---|---:|---:|---|
| Compression repeat 1 (`-c`) | `311.26` (`user 298.48, sys 12.26`) | `298.21` (`user 285.43, sys 12.64`) | `-13.05 s` (`-4.19%`) |
| Compression repeat 2 (`-c`) | `290.44` (`user 278.16, sys 12.83`) | `277.84` (`user 266.08, sys 11.09`) | `-12.60 s` (`-4.34%`) |
| **Compression Mean (`-c`)** | **`300.85`** | **`288.03`** | **`-12.83 s` (`-4.26%`)** |
| Decompression (`-d`) | `256.98` (`user 246.53, sys 10.17`) | `282.16` (`user 272.06, sys 10.54`) | `+25.18 s` (`+9.80%`) |

Peak RSS across all runs was effectively identical (`5,533,068–5,535,792 KiB`, `0` swaps, `0` major faults). Because compression appeared `~4.26%` faster while single-run decompression was `+9.80%` slower, runtime differences reflect normal host scheduling variance on `99%–100%` single-core CPU runs and **do not** support any performance claim for `BITLSTM`.

---

## 12. Limitations and Unresolved Questions

1. **Internal Prediction Attribution Unverified:** Because clean production binaries forbid telemetry counters and probability dumps, we cannot distinguish how much of the `+161` B penalty stems from frozen Slot-1 `BITLSTM` training distribution mismatch (`SEMCACHE` cols `x[33..36] = 0.0f` during Stage 3), calibration/mixer weighting, or stream-region behavior.
2. **`AuxOff()` / `g_aux` Direct Telemetry:** Verified indirectly via `CMIX_NEURAL_VOCAB=208` in `/proc/<pid>/environ` and exact `012C2` `R2` bitstream parity, not via internal C++ stdout counters.
3. **Scale Scope Bound:** Results apply strictly to `100KB` and `1MB`; `4MB`, `10MB`, and `enwik9` remain untested and unauthorized until a dedicated diagnostic pass investigates why `R3 > R2`.

---

## 13. Final Engineering Verdict

**Verdict:** **`PASS — 1MB FUNCTIONAL VALIDATION`** *(valid strictly for `/root/benchmark/enwik8_1mb.dat`)*

Both `R2` and `R3` compressed deterministically (`119,665` B and `119,826` B), `R2` matched the historical `012C2` control byte-for-byte, both decoders restored `/root/benchmark/enwik8_1mb.dat` bit-identically (`cmp -s` exit `0`), and Peak RSS (`~5.28 GiB`) and `PPMd` (`65,544 KiB` steady) passed all resource/integrity checks with zero faults or swaps. However, because `R3` degraded compression by `+161` B (`+0.1345%`) relative to `R2`, **do not advance to `4MB` (`012E4`) yet**; a dedicated diagnostic attribution task is recommended first.
