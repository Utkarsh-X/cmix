# TASK012E2 — 100KB BITLSTM CLEAN PRODUCTION FUNCTIONAL VALIDATION REPORT

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** Task Order `012E2` — Phase `012E2-A` (`100KB` Clean Production Functional Gate)  
**Stage 3 Binary Workspace:** `/root/cmix-neif-2.0-neural-stage3/` (unmodified)  
**Result Directory:** `/root/cmix-neif-2.0-neural-stage3-validation/results_012e2_100kb/`  

---

## 1. Executive Summary

Task Order `012E2` executed the first clean production runtime validation of Stage 3 `R3` (`TF1 + FastWeights + BITLSTM`) against the Stage 2 `R2` control (`TF1 + FastWeights`, `BITLSTM OFF`) on `/root/benchmark/enwik8_100kb.dat` (`100,000` B) across six strictly serialized executions (`R2 comp1`, `R3 comp1`, `R2 comp2`, `R3 comp2`, `R2 dec`, `R3 dec`).

- **Functional Execution & Exact Roundtrip (`R2` & `R3`):** All six executions exited cleanly with return code `0`, empty `stderr.txt`, and exact lossless restoration (`100,000` B, `cmp -s` exit `0`, restored `SHA-256 = 581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072`).
- **Archive Determinism:** Both configurations produced bit-identical archives across repeats (`r2_comp1 == r2_comp2` = `13,280` B, `SHA-256 = 6d42c4b8ac3ec02acd24f261a03b642a84190402e7c4d0169c45e3d0c7df7966`, matching Stage 2 `012C1`; `r3_comp1 == r3_comp2` = `13,317` B, `SHA-256 = 25fea763aa72a394d364523c1a40b6025eafacd0163e3a37ffcf4adcd29c7414`, `cmp -s` exit `0`).
- **Archive Size Comparison (`100KB` Only):** `R3` produced a **`+37` B (`+0.278614%`, `+0.002960` raw bpb)** larger archive than `R2` (`13,317` B vs `13,280` B). Under Task `012E2` rules, this is recorded transparently as a fixture-specific functional outcome (consistent with frozen Slot-1 weights trained with live SEMCACHE running against zero-filled `x[33..36]` on a cold `100KB` prefix), without diminishing functional validation.
- **Resource & PPMd Safety:** Peak RSS remained bounded at **`4,384,220–4,388,892 KiB` (`4.181–4.186 GiB`)**, **`0` major page faults**, **`0` swaps**, and clean byte-`256` `PPMd` shrink (`1,048,584 KiB -> 65,544 KiB`) across all six runs.

**Final Verdict:** **`PASS — 100KB FUNCTIONAL VALIDATION`**

---

## 2. Immutable Baseline Verification

Verified before Run 1 and re-verified after Run 6 with zero modifications to any code or binary:

| Baseline Asset | Path | Size (B) | SHA-256 / Git State |
|---|---|---:|---|
| Pinned Upstream Repo | `/root/cmix-neif-2.0-src/` | — | Commit `35d1957a5074db802fc134126afc77b76d931761`, `git status -s = ""` |
| Stage-0 `cmix_neural` | `/root/cmix-neif-2.0-neural/cmix_neural` | `480,248` | `5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe` |
| Stage-1 `cmix_neural_r1` | `/root/cmix-neif-2.0-neural-stage1/cmix_neural_r1` | `433,080` | `aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8` |
| Stage-2 `cmix_neural_r2` | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r2` | `444,344` | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` |
| **Stage-3 `R2` Control** | `/root/cmix-neif-2.0-neural-stage3/cmix_neural_r2` | `444,344` | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` |
| **Stage-3 `R3` BITLSTM ON** | `/root/cmix-neif-2.0-neural-stage3/cmix_neural_r3` | `499,896` | `118b1afd3f567e272c5dda5ab82e660b50b778ffebc0f40cdae60170e5715604` |

Stage-3 workspace `git status -s` (`pre_012e2_stage3_git_status.txt` == `post_012e2_stage3_git_status.txt`, `SHA-256 = 7d1b4812adc29d568a1853191907dc66862828c6a18293d9206b6d40879c2271`) remained completely unchanged.

---

## 3. Fixture and Asset Verification

Verified pre- and post-execution before every run:

| Asset | Path | Size (B) | SHA-256 |
|---|---|---:|---|
| **`100KB` Fixture** | `/root/benchmark/enwik8_100kb.dat` | `100,000` | `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` |
| **Dictionary** | `/root/cmix-neif-2.0-src/dictionary/english.dic` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| **TF1 Weights** | `/root/cmix-neif-2.0-neural-stage3/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |

*(Each isolated `run_dir` linked `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` directly to `/root/cmix-neif-2.0-neural-stage3/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` via symlink without duplicating files, and passed `/root/cmix-neif-2.0-src/dictionary/english.dic` on the CLI.)*

---

## 4. Runtime Configuration

- **CLI Invocation:** `/usr/bin/time -v -o <run_dir>/time_v.txt <binary> <-c|-d> /root/cmix-neif-2.0-src/dictionary/english.dic <input> <output>` executed from isolated `cwd = <run_dir>`.
- **Effective Process Environment (`child_proc_environ`, verified via `/proc/<pid>/environ` on all 6 runs):**
  - `CMIX_NEURAL_VOCAB=208`
  - `HOME=/root`
  - `LANG=C.UTF-8`
- **Subsystem Matrix:** `TF1=ON`, `FastWeights=ON`, `BITLSTM` (`OFF` in `R2`, `ON` in `R3`), `SEMCACHE=OFF`, `Gate=kZoneNone`, `Prompt=OFF`, `Z3=OFF`, `enwik9 automata=OFF`, `Vocabulary=208`.
- **Auxiliary-Mode Runtime Verification Status:** `/proc/<pid>/environ` confirms `CMIX_NEURAL_VOCAB=208` was set identically on every run, and `R2` matched the exact historical `208`-vocab `13,280`-byte archive. However, internal C++ `vocab_frozen::g_aux` and `bit_head::AuxOff()` values are **not emitted by unmodified clean production binaries** (`stdout` prints only `dictionary: Loaded 54857 words` and byte/time summary) and therefore remain **unverified by direct runtime counter output** under strict no-instrumentation rules.

---

## 5. Six-Run Execution Table

Executed sequentially (`TASK012E2_100KB_RAW_RESULTS.csv`):

| Run | Run ID | Cfg | Op | RC | Output (B) | Output SHA-256 | Wall (s) | User / Sys (s) | CPU | Peak RSS (`KiB` / `GiB`) | Maj / Min Flt | Swaps | Pre / Post Avail (`KiB`) |
|---|---|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `r2_clean_comp1` | `R2` | `-c` (`#1`) | `0` | `13,280` | `6d42c4b8...7df7966` | `46.05` | `35.68` / `10.75` | `100%` | `4,384,884` (`4.182`) | `0` / `2,189,946` | `0` | `9,493,724` / `9,597,344` |
| 2 | `r3_clean_comp1` | `R3` | `-c` (`#1`) | `0` | `13,317` | `25fea763...dc29c7414` | `46.43` | `37.43` / `8.87` | `99%` | `4,384,364` (`4.181`) | `0` / `2,190,313` | `0` | `9,597,344` / `9,597,304` |
| 3 | `r2_clean_comp2` | `R2` | `-c` (`#2`) | `0` | `13,280` | `6d42c4b8...7df7966` | `46.58` | `38.22` / `7.77` | `98%` | `4,385,736` (`4.183`) | `0` / `2,190,026` | `0` | `9,596,980` / `9,605,576` |
| 4 | `r3_clean_comp2` | `R3` | `-c` (`#2`) | `0` | `13,317` | `25fea763...dc29c7414` | `45.91` | `38.17` / `8.04` | `100%` | `4,384,220` (`4.181`) | `0` / `2,190,147` | `0` | `9,601,616` / `9,588,920` |
| 5 | `r2_clean_dec` | `R2` | `-d` | `0` | `100,000` | `581bee97...e22a9072` | `44.61` | `35.93` / `7.96` | `98%` | `4,388,148` (`4.185`) | `0` / `2,188,844` | `0` | `9,589,132` / `9,589,132` |
| 6 | `r3_clean_dec` | `R3` | `-d` | `0` | `100,000` | `581bee97...e22a9072` | `45.73` | `37.49` / `8.39` | `100%` | `4,388,892` (`4.186`) | `0` / `2,188,943` | `0` | `9,583,436` / `9,578,840` |

Internal `cmix` `stdout.txt` reported coding times (`stderr.txt` empty on all 6 runs):
- `r2_clean_comp1`: `100000 bytes -> 13280 bytes in 45.95 s.`
- `r3_clean_comp1`: `100000 bytes -> 13317 bytes in 45.77 s.`
- `r2_clean_comp2`: `100000 bytes -> 13280 bytes in 45.53 s.`
- `r3_clean_comp2`: `100000 bytes -> 13317 bytes in 45.67 s.`
- `r2_clean_dec`: `13280 bytes -> 100000 bytes in 43.89 s.`
- `r3_clean_dec`: `13317 bytes -> 100000 bytes in 45.87 s.`

---

## 6. Compression Determinism

| Configuration | `comp1` Bytes / SHA-256 | `comp2` Bytes / SHA-256 | Exit Codes | `cmp -s` | Status |
|---|---|---|---|---:|---|
| **`R2` Control** | `13,280` / `6d42c4b8ac3ec02acd24f261a03b642a84190402e7c4d0169c45e3d0c7df7966` | Identical | `0` == `0` | `0` (`rc=0`) | **Deterministic** |
| **`R3` BITLSTM ON** | `13,317` / `25fea763aa72a394d364523c1a40b6025eafacd0163e3a37ffcf4adcd29c7414` | Identical | `0` == `0` | `0` (`rc=0`) | **Deterministic** |

Note also that fresh `R2` `13,280` B matched the Task `012C1` `R2` control archive hash (`6d42c4b8...`) byte-for-byte.

---

## 7. Exact Roundtrip Verification

| Run ID | Input Archive | Exit Code | Restored Size | Restored SHA-256 | `cmp -s` vs `enwik8_100kb.dat` | Status |
|---|---|---:|---:|---|---:|---|
| `r2_clean_dec` | `r2_comp1.cmix` (`13,280` B) | `0` | `100,000` B | `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` | `0` | **Bit-exact** |
| `r3_clean_dec` | `r3_comp1.cmix` (`13,317` B) | `0` | `100,000` B | `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` | `0` | **Bit-exact** |

---

## 8. `BITLSTM` Runtime Observations & Boundaries

- **`R3` Execution Outcome:** `cmix_neural_r3` initialized cleanly, compressed `enwik8_100kb.dat` deterministically twice to `13,317` B (`+37` B relative to `R2`), and decoded cleanly in a separate process without crashes, non-zero exit codes, or memory anomalies.
- **Explicit Distinctions Preserved (Clean Production Scope):**
  1. **Archive Difference (`+37` B) Indicates Altered Runtime Behavior Without Pinpointing Internals:** `R3` produced a different bitstream (`13,317` B vs `13,280` B) while sharing identical Stage-2 `R2` preprocessing, TF1 weights, and FastWeights code, proving empirically that the `NEURAL_BITLSTM=1` path changed coded predictions. However, binary presence and an archive-size difference do not independently measure per-bit `delta` magnitude, invocation counts, or `.p32` lockstep parity at intermediate bits.
  2. **Roundtrip Parity:** Exact lossless restoration (`cmp -s == 0`) confirms valid end-to-end decoding, while explicit per-bit probability trace parity requires dedicated diagnostic instrumentation (prohibited in `012E2`).
  3. **No Larger-Corpus Generalization:** A `+37` B delta on a `100,000`-byte cold prefix (with `SEMCACHE` cols `x[33..36] == 0.0f` and Slot-1 pretrained weights trained with live `SEMCACHE` / post-metablock warmup) cannot be generalized to `1MB`, `10MB`, or full `enwik9`.

---

## 9. Memory and `PPMd` Behavior

All six runs satisfied every live and `/usr/bin/time -v` safety threshold with `~2.81 GiB` margin below the `7.00 GiB` early-stop limit:

| Run ID | Peak RSS (`KiB` / `GiB`) | `majflt` / `minflt` | `swaps` | `PPMd` Peak `RssShmem` (`KiB`) | Post-Shrink `RssShmem` Min/Max (`KiB`) | `ppm.page` Disk (`B`) | Max `AnonHugePages` (`KiB`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `r2_clean_comp1` | `4,384,884` (`4.182`) | `0` / `2,189,946` | `0` | `1,048,584` (`t=2.38s`) | `65,544` / `65,544` (`t>=4.01s`) | `12,288` | `649,216` |
| `r3_clean_comp1` | `4,384,364` (`4.181`) | `0` / `2,190,313` | `0` | `1,048,584` (`t=1.33s`) | `65,544` / `65,544` (`t>=2.69s`) | `12,288` | `645,120` |
| `r2_clean_comp2` | `4,385,736` (`4.183`) | `0` / `2,190,026` | `0` | `1,048,584` (`t=1.33s`) | `65,544` / `65,544` (`t>=2.43s`) | `12,288` | `649,216` |
| `r3_clean_comp2` | `4,384,220` (`4.181`) | `0` / `2,190,147` | `0` | `1,048,584` (`t=1.59s`) | `65,544` / `65,544` (`t>=2.65s`) | `12,288` | `647,168` |
| `r2_clean_dec` | `4,388,148` (`4.185`) | `0` / `2,188,844` | `0` | `1,048,584` (`t=1.34s`) | `65,544` / `65,544` (`t>=2.44s`) | `12,288` | `657,408` |
| `r3_clean_dec` | `4,388,892` (`4.186`) | `0` / `2,188,943` | `0` | `1,048,584` (`t=1.35s`) | `65,544` / `65,544` (`t>=2.73s`) | `12,288` | `657,408` |

`R3` added **`~0 MiB`** (`-520 KiB` / `-1,516 KiB` in `-c`, `+744 KiB` in `-d`) relative to `R2`, consistent with Stage-3's `73,568`-byte heap allocation being smaller than run-to-run page-fault noise. `PPMd` shrunk after `256` bytes in every run (`65,544 KiB` steady `RssShmem`, `0` regrowth, `12,288` B disk spill).

---

## 10. Archive Comparison (`enwik8_100kb.dat`)

| Metric | `R2` (`TF1 + FW`) | `R3` (`TF1 + FW + BITLSTM`) | Delta (`R3 - R2`) |
|---|---:|---:|---:|
| **Archive Size (B)** | `13,280` | `13,317` | **`+37` B** |
| **Relative Size Change** | Baseline | **`+0.278614%`** | **`+0.2786%` larger** |
| **Raw Bits per Byte (`bytes * 8 / 100,000`)** | `1.062400` bpb | `1.065360` bpb | **`+0.002960` raw bpb** |

Per Section 7: `R3` produced a larger archive than `R2` (`+37` B) on `enwik8_100kb.dat`, showing that frozen Slot-1 `BITLSTM` hurt or slightly degraded compression on this `100KB` prefix under `SEMCACHE=OFF`. This observation is reported transparently without tuning or hiding.

---

## 11. Runtime Comparison

| Operation | `R2` Wall (s) | `R3` Wall (s) | `R3 - R2` Delta |
|---|---:|---:|---|
| Compression repeat 1 (`-c`) | `46.05` (`user 35.68, sys 10.75`) | `46.43` (`user 37.43, sys 8.87`) | `+0.38 s` (`+0.83%`) |
| Compression repeat 2 (`-c`) | `46.58` (`user 38.22, sys 7.77`) | `45.91` (`user 38.17, sys 8.04`) | `-0.67 s` (`-1.44%`) |
| Compression mean (`-c`) | `46.32` | `46.17` | `-0.15 s` (`-0.31%`) |
| Decompression (`-d`) | `44.61` (`user 35.93, sys 7.96`) | `45.73` (`user 37.49, sys 8.39`) | `+1.12 s` (`+2.51%`) |

All six wall times fell tightly within `44.61–46.58 s`; differences (`< 1.2 s`) lie within normal single-run host scheduling variance (`98%–100%` CPU, `0` swaps, `0` major faults) and are not causally attributed to `BITLSTM`.

---

## 12. Deviations and Unresolved Issues

1. **Zero Deviations from Protocol:** All 6 required clean runs executed in exact order with unmodified binaries, zero retries, and zero larger fixtures.
2. **Runtime `AuxOff()` Direct Observability:** Unmodified clean binaries do not print `vocab_frozen::g_aux` or `AuxOff()` (`unverified` directly by stdout/counters, while `CMIX_NEURAL_VOCAB=208` was verified in `/proc/<pid>/environ`).
3. **Internal Prediction Attribution & Compression Loss Cause:** Whether the `+37` B degradation on `100KB` stems from zero-filled SEMCACHE features (`x[33..36] = 0.0f`), cold `100KB` prefix calibration mismatch, or normal prefix sensitivity cannot be established without authorized diagnostic instrumentation (e.g., `1MB` clean comparison or isolated diagnostic pass).

---

## 13. Final Engineering Verdict

**Verdict:** **`PASS — 100KB FUNCTIONAL VALIDATION`**

Both `R2` and `R3` are bit-deterministic across compression repeats (`13,280` B and `13,317` B), both decode identically (`cmp -s` exit `0`, `100,000` B), Peak RSS (`~4.18 GiB`) and `PPMd` (`65,544 KiB` steady) behaved cleanly with zero faults/swap, and all immutable Stage `0`–`3` / upstream baselines remain intact. Execution paused here as required (`1MB` and Task `012E3` not started).
