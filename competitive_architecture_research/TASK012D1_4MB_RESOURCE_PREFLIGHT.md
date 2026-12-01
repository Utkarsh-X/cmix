# TASK012D1 — 4MB RESOURCE PREFLIGHT & 10MB INPUT FEASIBILITY VERIFICATION

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** Task Order `012D1` (Intermediate `4MB` Resource Preflight & `10MB` WRT/IP Input Verification)  
**Target Binary:** `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r2` (`Stage 2 / R2`, clean production build)  
**Result Directory:** `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/`  

---

## 1. Executive Summary & Verdict

Task Order `012D1` completed both authorized workstreams cleanly without running `10MB` compression/decompression, without rebuilding or modifying any Stage-0/1/2 production binaries, and without modifying `/root/cmix-neif-2.0-src/`:

1. **`10MB` Transformed Stream Hard Gate (`< 8,000,000` B): PASSED.** Using an isolated preprocessing-only executable ([`wrt_preflight`](file:///C:/Users/Utkarsh/.gemini/antigravity/brain/8fe24b79-10b4-422c-9512-0cea510736a2/scratch/wrt_preflight.cpp)) linked without `Predictor`, `PPMd`, `FXCM`, `TF1`, or entropy coding and verified byte-for-byte against canonical `100KB` and `1MB` references, `/root/benchmark/enwik8_10mb.dat` (`10,000,000` B) produced an exact post-WRT/IP (`post_ts`) stream of **`6,240,586` B** (`SHA-256 = 1ec8b84352f8595b76f31318a5dbcbf4bce55de74bc6bd68ea7ed2b665baf415`). This sits **`1,759,414` B** (`21.99%`) below the `8,000,000`-byte hard gate and **`2,148,022` B** below PPMd's `DYN_HALTE = 8,388,608`-byte re-expansion threshold.
2. **`4MB` Clean Production `R2` Compression & Separate-Process Decompression: PASSED.** On a deterministic `4,000,000`-byte prefix (`enwik8_4mb_prefix.dat`, post-WRT/IP stream `2,449,847` B), unmodified `cmix_neural_r2` with `CMIX_NEURAL_VOCAB=208` compressed to **`484,496` B** (`0.968992` raw bpb; `1.58213` post-WRT bpb) in **`2,246.63 s`** (`37m26.63s` wall) and decoded in a separate process to a bit-exact `4,000,000`-byte restoration (`cmp -s` exit `0`, exact SHA-256 parity) in **`1,756.27 s`** (`29m16.27s` wall).
3. **Memory, THP Collapse & PPMd Clamp Verification: PASSED.** Host kernel `6.18.33.2-microsoft-standard-WSL2` (`THP [madvise]`) executed `MADV_COLLAPSE` cleanly (`probe rc=0`). Peak RSS stayed at **`5,624,268 KiB` (`5.364 GiB`)** during `-c` and **`5,625,944 KiB` (`5.365 GiB`)** during `-d` — only **`+88.17 MiB`** above `1MB` `R2` (`5,535,660 KiB`) and **`+2.63 GiB`** below the `8.00 GiB` hard ceiling (`+1.64 GiB` below the `7.00 GiB` abort threshold) — with **`0` major page faults** and **`0` swap**. Live `/proc/<pid>/smaps_rollup` and `smaps` telemetry captured `AnonHugePages` collapsing in place up to **`5,249,024 KiB` (`5.01 GiB`)** (`-c`) / **`5,259,264 KiB` (`5.02 GiB`)** (`-d`) across startup `init` and the `1 MiB` / `2 MiB` `HUGEPAGE_TICK` crossings with minimal net RSS impact (`~+6.5 MiB` during the `1 MiB` surge), alongside permanent clamping of `/memfd:ppmd_page` `RssShmem` from `1,048,584 KiB` (`1,024 MiB`) to **`65,544 KiB` (`64 MiB` + `8 KiB`)** after byte `256` with `4,411,392` B paged cleanly to `ppm.page`.

**Verdict:** **`PASS — 4MB PREFLIGHT`**  
**Recommendation:** **AUTHORIZE Task Order `012D2` (`10MB` `R1`-vs-`R2` Evaluation)** under strict single-process serialization (`MemAvailable >= 7,500 MiB`, `SwapUsed == 0`, live RSS guard `7.00 GiB`) and a realistic wall-time budget of **~2.5–3.2 hours per full `-c` + `-d` configuration pair** (excluding optional repeats/diagnostics). Do not begin `012D2` without explicit authorization.

---

## 2. Baseline, Environment & Scope Verification

All immutable baselines matched prior manifests cleanly with zero modifications:
- **Pinned Upstream (`/root/cmix-neif-2.0-src/`):** Commit `35d1957a5074db802fc134126afc77b76d931761`, `git status -s = ""`.
- **Stage-2 Production Binaries (`/root/cmix-neif-2.0-neural-stage2/`):**
  - `cmix_neural_r2`: `444,344` B, `SHA-256 = 3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea`.
  - `cmix_neural_r1`: `433,080` B, `SHA-256 = aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8`.
- **Stage-0 Reference (`/root/cmix-neif-2.0-neural/cmix_neural`):** `480,248` B, `SHA-256 = 5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe`.
- **Immutable Corpus & Shared Assets:**
  - `/root/benchmark/enwik8_10mb.dat`: `10,000,000` B, `SHA-256 = 5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97` (verified before and after `4MB` prefix extraction).
  - `/root/cmix-neif-2.0-src/dictionary/english.dic`: `520,804` B, `SHA-256 = 0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535`.
  - `/root/cmix-neif-2.0-neural-stage2-validation/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5`: `3,744,629` B, `SHA-256 = 729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563`.
- **Host Kernel & THP Probe:**
  - `uname -r`: `6.18.33.2-microsoft-standard-WSL2`
  - `/sys/kernel/mm/transparent_hugepage/enabled`: `always [madvise] never`
  - `/sys/kernel/mm/transparent_hugepage/defrag`: `always defer defer+madvise [madvise] never`
  - Isolated `2 MiB` `mmap` + `MADV_COLLAPSE` test (`wrt_preflight --probe-thp`): `MADV_COLLAPSE_PROBE rc=0 errno=0 (Success)`.

---

## 3. Isolated `10MB` & `4MB` WRT/IP Stream Preflight (`< 8,000,000` B Gate)

### 3.1 Methodology & Calibration

[`wrt_preflight`](file:///C:/Users/Utkarsh/.gemini/antigravity/brain/8fe24b79-10b4-422c-9512-0cea510736a2/scratch/wrt_preflight.cpp) was compiled inside `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/` (`clang++-18 -O2 -std=c++17 -march=x86-64-v3 -mtune=znver2 -DNDEBUG -DAUX_BUILD=1 -DNEURAL_HARNESS=1 -DNEURAL_TF1_ONLY=1`, `48,928` B) from `preprocess/preprocessor.cpp`, `preprocess/dictionary.cpp`, and header-only `metablock_form.h`, `ip_pack.h`, `isbn_check.h`, and `text_start_pack.h`, matching `src/runner.cpp`'s `-c` transform order with `vocab_frozen::g_aux = false` (`CMIX_NEURAL_VOCAB=208`) and `text_start::Pack(work_path, false, false)`. No `Predictor`, `PPMd`, `FXCM`, `TF1`, or `Encoder` code was linked.

### 3.2 Stage-by-Stage Stream Results

| Fixture | Raw Input (B) | `post_wrt` (B) | `post_mbf` (B) | `post_ip` (B) | `post_ts` Final Stream (B) | Reference Parity / Gate |
|---|---:|---:|---:|---:|---:|---|
| `100KB` | `100,000` | `55,608` | `55,608` | `55,608` | **`55,608`** | Exact match (`a93d0246bb0c7da6...2dc970`) |
| `1MB` | `1,000,000` | `599,872` | `599,872` | `599,778` | **`599,778`** | Exact match (`fa663ba0994b63b6...be076c9`) |
| **`4MB` prefix** | `4,000,000` | `2,450,482` | `2,450,482` | `2,449,847` | **`2,449,847`** | Crosses `1 MiB` & `2 MiB` ticks (`0.6125×`) |
| **`10MB` target** | `10,000,000` | `6,242,255` | `6,242,255` | `6,240,586` | **`6,240,586`** | **PASS (`< 8,000,000` B; margin `-1,759,414` B)** |

Exact intermediate and final SHA-256 digests:
- **`10MB` (`enwik8_10mb.dat`):**
  - `10mb.post_wrt` = `10mb.post_mbf`: `6,242,255` B, `SHA-256 = 608850be04b9b5f20188b508998caa3a7625a0294226e1106982dcd4cd12cda5`
  - `10mb.post_ip` = `10mb.post_ts`: **`6,240,586` B**, `SHA-256 = 1ec8b84352f8595b76f31318a5dbcbf4bce55de74bc6bd68ea7ed2b665baf415`
  - Expansion ratio (`post_ts / raw`): **`0.624059`** (`-3,759,414` B WRT+IP compaction); safety margin vs `8,000,000` B gate: **`-1,759,414` B**; margin vs `DYN_HALTE = 8,388,608` B: **`-2,148,022` B**.
- **`4MB` prefix (`enwik8_4mb_prefix.dat`, exact first `4,000,000` B of `enwik8_10mb.dat`):**
  - `4mb.post_wrt` = `4mb.post_mbf`: `2,450,482` B, `SHA-256 = e759c8da50ec85f3b7188cb4737c77d131c2b8bb2feacb3049ba788fa8770b00`
  - `4mb.post_ip` = `4mb.post_ts`: **`2,449,847` B**, `SHA-256 = 5120e9794a29aca13f2accae4736829c80d2462f13f7c6a810bc0044c57c64fd`
  - Expansion ratio (`post_ts / raw`): **`0.612462`**.

Note that `post_wrt == post_mbf` (`metablock_form::Pack`) and `post_ip == post_ts` (`text_start::Pack(false, false)`) hold across all four fixtures because no metablock/text-start markers were triggered under the `208`-token English Wikipedia setting on these `enwik8` prefixes, while `ip_pack::Pack` compressed `1,669` B on `10MB` and `635` B on `4MB`.

---

## 4. `4MB` Clean Production `R2` Execution Results

Executed sequentially via [`run_012d1_4mb.py`](file:///C:/Users/Utkarsh/.gemini/antigravity/brain/8fe24b79-10b4-422c-9512-0cea510736a2/scratch/run_012d1_4mb.py) under single-process isolation (`pgrep` clean before each run, `CMIX_NEURAL_VOCAB=208`, `/usr/bin/time -v`, `0.25 s` `/proc/<pid>/status` + `smaps_rollup` + `ppm.page` polling):

### 4.1 Compression, Roundtrip & Resource Summary

| Metric | `4mb_r2_clean_comp` (`-c`) | `4mb_r2_clean_dec` (`-d`) | Gate / Verification |
|---|---:|---:|---|
| Exit Code | `0` | `0` | PASS |
| Output Size (B) | `484,496` (`4mb_r2.cmix`) | `4,000,000` (`4mb_r2_restored.dat`) | `cmp -s == 0` |
| Output SHA-256 | `2da2fb3f661104c233d9a41ef42f91ef7a7068e2549b8c261b50804add1cfcf9` | `9f9ca3a41e2b87a0268d00380577e2c308e07959b22a94c8d7b1e8901bdefc37` | Bit-exact roundtrip |
| Compression Rate | `0.968992` raw bpb (`1.58213` post-WRT bpb) | `12.1117%` of raw | — |
| Wall Time (`time -v`) | `2,246.63 s` (`37:26.63`) | `1,756.27 s` (`29:16.27`) | `99%` CPU on both |
| Internal `cmix` Reported Time | `2,228.70 s` | `1,747.68 s` | — |
| User / Sys Time | `2,156.16 s` / `73.93 s` | `1,676.94 s` / `70.82 s` | — |
| **Peak RSS (`max_rss_kb`)** | **`5,624,268 KiB` (`5.364 GiB`)** | **`5,625,944 KiB` (`5.365 GiB`)** | **`< 7.00 GiB` / `8.00 GiB`** |
| Major Page Faults (`majflt`) | `0` | `0` | Zero major faults |
| Minor Page Faults (`minflt`) | `2,720,590` | `2,720,177` | `~0.8%` vs `1MB` (`2,698,687`) |
| FS Inputs / Outputs / Swaps | `0` / `40,504` / `0` | `0` / `37,808` / `0` | `swaps == 0` |
| Pre-Run `MemAvailable` | `9,432,352 KiB` (`9,211 MiB` `free -m`) | `9,578,632 KiB` (`9,354 MiB` `free -m`) | `>= 7,500 MiB`, `SwapUsed == 0` |
| Post-Run `MemAvailable` | `9,579,028 KiB` (`9,354 MiB` `free -m`) | `9,594,056 KiB` (`9,369 MiB` `free -m`) | Clean memory release |
| Peak `AnonHugePages` | `5,249,024 KiB` (`5.006 GiB`) | `5,259,264 KiB` (`5.016 GiB`) | `2 MiB` THP collapse active |
| Steady `RssShmem` (`/memfd:ppmd_page`) | `65,544 KiB` (`64.008 MiB`, from `t=4.90s`) | `65,544 KiB` (`64.008 MiB`, from `t=25.76s`) | Clamped from `1,048,584 KiB` |
| `ppm.page` Virtual / Peak Disk | `14,680,064,000` B / `4,411,392` B (`4.21 MiB`) | `14,680,064,000` B / `4,411,392` B (`4.21 MiB`) | Identical `-c` / `-d` spill |

*Note on `TASK012D1_RAW_RESULTS.csv` column `steady_shmem_max_kb` for `4mb_r2_clean_dec`:* the runner script (`run_012d1_4mb.py:306`) computed `steady_shmem_max_kb` using a fixed `t_s >= 5.0` cutoff, reporting `1,048,584 KiB` because `-d` did not reach `d-init` / byte `256` until `t = 25.18s`. Once past `t = 25.76s`, `RssShmem` in `-d` remained strictly constant at **`65,544 KiB`** across all remaining `5,447` samples (`t = 25.76s .. 1,903.29s`).

### 4.2 Progression Across Fixtures (`100KB` -> `1MB` -> `4MB`, Clean `R2` Production)

| Fixture | Raw Bytes | Post-WRT/IP Bytes | `R2` Archive (B) | Raw bpb | Post-WRT bpb | Clean `-c` Wall (s) | Clean `-d` Wall (s) | Peak RSS `-c` (`KiB` / `GiB`) | Peak RSS `-d` (`KiB` / `GiB`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `100KB` (Task 012C1) | `100,000` | `55,608` | `13,280` | `1.06240` | `1.91052` | `77.47` / `83.45` | `77.20` | `4,385,224` / `4.182` | `4,389,512` / `4.186` |
| `1MB` (Task 012C2) | `1,000,000` | `599,778` | `119,665` | `0.95732` | `1.59612` | `431.33` / `450.88` | `445.97` | `5,532,968` / `5.277` | `5,535,660` / `5.279` |
| **`4MB` (Task 012D1)** | `4,000,000` | `2,449,847` | **`484,496`** | **`0.96899`** | **`1.58213`** | **`2,246.63`** | **`1,756.27`** | **`5,624,268` / `5.364`** | **`5,625,944` / `5.365`** |

Two scaling observations stand out:
- **Peak RSS plateaued nearly flat (`+88.17 MiB` from `1MB` to `4MB`):** Peak RSS rose from `5,535,660 KiB` (`1MB`) to `5,625,944 KiB` (`4MB`, a `4.08×` larger transformed stream), confirming that the bulk of `~5.36 GiB` consists of fixed/initial arenas already touched by `1MB`.
- **Stream throughput:** Post-WRT/IP effective throughput (`stream_bytes / wall_s`, inclusive of startup/shutdown) on `4MB` was **`1,090.45` stream-B/s** (`917.05 us/B`) in `-c` vs **`1,394.91` stream-B/s** (`716.89 us/B`) in `-d`, compared to `1MB`'s `1,330–1,391` stream-B/s (`-c`) and `1,345` stream-B/s (`-d`). Thus `-d` scaled slightly *faster* per byte than `1MB`, while `-c` was slower (~`+200 us/B` above `-d`), consistent with host scheduling variance plus longer `-c` collapse/WRT phases.

---

## 5. `HUGEPAGE_TICK` (`MADV_COLLAPSE`) & `PPMd` `hilfs=1` Evidence Audit

### 5.1 Live Timeline of Huge-Page Collapse (`AnonHugePages` & `smaps`)

In unmodified `src/huge_pages.h` (`runner.cpp` + `predictor.cpp`), collapse runs at `c-init` / `d-init` before byte `0` (`HUGEPAGE_COLLAPSE`) and whenever coded position `pos` crosses `naechste = 1 MiB, 2 MiB, ...` (`HUGEPAGE_TICK(pos)`), skipping any 2 MiB block with `< 448/512` (`87.5%`) present 4 KiB pages and calling `madvise(..., 2 MiB, MADV_COLLAPSE)`. Because clean production `cmix_neural_r2` logs no huge-page counters directly (`Quiet()` active and `huge_pages.h` prints nothing), `012D1` observes behavior indirectly through `/proc/<pid>/smaps_rollup` and `/proc/<pid>/smaps` paired with source semantics and the standalone `wrt_preflight --probe-thp` kernel probe (`rc=0`).

Both `-c` (`7,123` samples) and `-d` (`5,537` samples) exhibited the exact same **four-phase huge-page profile**:

| Phase | Trigger Mechanism (Source + Kernel) | `4mb_r2_clean_comp` (`-c`) Observed | `4mb_r2_clean_dec` (`-d`) Observed | Net `VmRSS` Delta During Collapse |
|---|---|---|---|---|
| **1. `c-init` / `d-init`** | Startup `HUGEPAGE_COLLAPSE` on static/pre-populated VMAs before byte `256` | `t=3.77s..4.64s`: `AnonHugePages` `0 -> 477,184 KiB` (`+466.0 MiB`) | `t=22.88s..25.18s`: `AnonHugePages` `0 -> 487,424 KiB` (`+476.0 MiB`) | `~+49–69 MiB` mixed with pre-byte-256 allocations |
| **2. Early streaming** | Page faults / `khugepaged` on touched 2 MiB blocks while `5.45 GiB` arena fills past `87.5%` | `t=4.90s..630.93s`: steady `+2 MiB` increments `479,232 -> 718,848 KiB`; `VmRSS` climbs `690 MiB -> 5.28 GiB` | `t=25.76s..577.63s`: steady `+2 MiB` increments `491,520 -> 729,088 KiB`; `VmRSS` climbs `698 MiB -> 5.28 GiB` | Gradual working-set fault growth |
| **3. `1 MiB` `HUGEPAGE_TICK`** | Stream position crosses **`1,048,576` B** (`42.80%` of `2,449,847` B); main `5.45 GiB` arena passes `448/512` threshold | **`t=1017.43s..1084.67s`** (~`67 s` collapse sweep): `AnonHugePages` **`718,848 -> 5,183,488 KiB` (`+4,464,640 KiB` = `+4,360 MiB`)** | **`t=914.74s..949.34s`** (~`35 s` collapse sweep): `AnonHugePages` **`729,088 -> 5,138,432 KiB` (`+4,409,344 KiB` = `+4,306 MiB`)** | **`+6,808 KiB` (`+6.6 MiB`) `-c`** / **`+6,580 KiB` (`+6.4 MiB`) `-d`** (pure in-place 4K->2M collapse) |
| **4. `2 MiB` `HUGEPAGE_TICK`** | Stream position crosses **`2,097,152` B** (`85.60%` of `2,449,847` B) | **`t=2097.84s..2098.20s`**: `AnonHugePages` `5,185,536 -> 5,249,024 KiB` (**`+63,488 KiB` = `+62 MiB`**) | **`t=1715.32s`**: `AnonHugePages` `5,140,480 -> 5,259,264 KiB` (**`+118,784 KiB` = `+116 MiB`**) | **`+2,012 KiB`** (`-c`) / **`+1,996 KiB`** (`-d`) |

Key VMA breakdown at peak (`Snap[259]` at `t=2098.20s` for `-c`; `Snap[200]` at `t=1715.32s` for `-d`):
- Main `5,451,388 KiB` (`5.20 GiB`) anonymous arena (`flags: rd wr mr mw me ac sd`): `Rss = 5,028,472 KiB`, **`AnonHugePages = 4,751,360 KiB` (`4.53 GiB`, `94.49%` collapsed)** in **both** `-c` and `-d`.
- Six `hg`-flagged (`MADV_HUGEPAGE`) anonymous arenas (`8 MiB`, `20 MiB`, three `64 MiB` regions) plus `[anon]` static/BSS (`124 MiB`, `114 MiB` `ahp`), `[heap]` (`20–22 MiB`, `10–20 MiB` `ahp`), and intermediate anonymous arenas contribute the remaining `~497–508 MiB` of `AnonHugePages`.

**Scope & Measurement Precision Note:** Because `cmix_neural_r2` itself does not log per-call `MADV_COLLAPSE` return codes or `< 448/512` skip counts, exact per-VMA call counts and failure counts are **not directly logged** by the clean binary. Rather, live kernel accounting (`/proc/<pid>/smaps_rollup` and `smaps`) proves unambiguously that **in-place physical 2 MiB huge-page conversion executed at `c-init`/`d-init`, `1 MiB`, and `2 MiB`** with `~5.0 GiB` of `AnonHugePages` backing `88.7%–93.5%` of total process `VmRSS` and **zero runaway RSS growth** (`+6.4..+6.6 MiB` net RSS delta across a `+4.25 GiB` huge-page conversion). Conversely, on the `10MB` `~6.24M`-byte stream, the `4 MiB` (`4,194,304` B) tick will fire (collapsing remaining late-populating 2 MiB blocks), while the `8 MiB` (`8,388,608` B) tick will not be reached.

### 5.2 `PPMd` `hilfs=1` `64 MiB` Clamp & Paging Telemetry

Both `-c` and `-d` confirmed exact `ppmd_page` `hilfs=1` protection (`DYN_TAKT=256`, `DYN_MIN_MIB=64`, `DYN_HALTE=8 MiB`):
1. **Initial Allocation:** `/memfd:ppmd_page (deleted)` (`1,048,576 KiB` + `8 KiB` metadata VMA, backed by `14,680,064,000`-byte `ppm.page` sparse file) populates from `0 -> 1,048,584 KiB` (`1,024 MiB`) during model initialization (`t=0.77s..2.96s` in `-c`; `t=9.93s..21.04s` in `-d`).
2. **Clamping Shrink at Byte `256`:** Immediately after byte `256` (`t=4.64s..4.90s` in `-c`; `t=25.18s..25.76s` in `-d`), `ppmd_page` executes its shrink, dropping `RssShmem` transiently to `0` (`MADV_DONTNEED`) and remapping/holding the `/memfd:ppmd_page` active window at **`65,544 KiB` (`64 MiB` cache + `8 KiB` metadata)** (`ShmemPmdMapped = 0 KiB`) for the entire remainder of both runs (`-960 MiB` immediate RSS reduction).
3. **`ppm.page` Spill Behavior:** Once PPMd's working set exceeded `64 MiB` late in the `2.45M`-byte stream, cold pages spilled identically to `ppm.page` on disk (`0` -> **`4,411,392` B = `4.21 MiB`** peaked symmetrically in both `-c` from `t=2112.99s` and `-d` ending at `t=1901.33s`) without increasing `RssShmem` (`65,544 KiB` invariant).

---

## 6. Projected `10MB` Feasibility & Authorizing Recommendation (`Task 012D2`)

1. **Stream Length Margin:** **SAFE (`6,240,586` B vs `8,000,000` B gate, `1.76M` B headroom).** Because `6,240,586 < 8,388,608` (`DYN_HALTE`), PPMd stays permanently clamped at `64 MiB` `RssShmem` for 100% of the `10MB` `R1` and `R2` runs (though `ppm.page` disk spill will grow noticeably beyond `4.21 MiB`).
2. **Peak RSS Margin:** `1MB` (`5.279 GiB`) -> `4MB` (`5.365 GiB`, `+88.17 MiB` for `+1.85M` stream bytes). Linear extrapolation over an additional `+3.79M` stream bytes adds `~+180 MiB`, plus bounded hash/model arena residency (`~5.45 GiB` arena currently at `92.2%` of virtual size, at most `+413 MiB` even if `100%` populated) -> realistic **`10MB` Peak RSS ~`5.8–6.2 GiB`**, comfortably inside the **`7.00 GiB` abort guard** and **`8.00 GiB` hard ceiling** when run strictly single-process with `MemAvailable >= 7,500 MiB` and `SwapUsed == 0`.
3. **Runtime Budget (CRITICAL FOR SCHEDULING):** Scaling `4MB` (`2,449,847` stream B; `-c = 2,246.63 s`, `-d = 1,756.27 s`) linearly by stream ratio (`6,240,586 / 2,449,847 = 2.5473×`) yields **`~5,720 s` (`~95 min`) per `10MB` `-c` run** and **`~4,475 s` (`~75 min`) per `10MB` `-d` run**, or **`~1.25–1.60 hours` per process** (plus modest extra `ppm.page` write/read overhead). A minimal 4-run clean `R1` (`-c`, `-d`) + `R2` (`-c`, `-d`) paired comparison on `10MB` therefore requires **~5.2–6.0 hours of wall time** (or **~8–10 hours** if diagnostic `.p32`/`.trace` runs are also included).

**Final Recommendation:** **APPROVE AND AUTHORIZE Task Order `012D2` (`10MB` `R1` vs `R2`)**, prioritizing clean `R1` (`-c`, `-d`) and clean `R2` (`-c`, `-d`) first under a generous timeout / backgrounded task plan with live `7.00 GiB` RSS guard, then optionally running diagnostic verification if required. `012D2` has **NOT** been started in this task.

---

## 7. Compliance & Final System State

- **Clean Scope Preserved:** `0` bytes of `10MB` compression or decompression executed; `-e` / `enwik9` / `R1` `4MB` / `10`-run matrices not run; `/root/cmix-neif-2.0-src/`, `/root/cmix-neif-2.0-neural/`, `/root/cmix-neif-2.0-neural-stage1/`, and `/root/cmix-neif-2.0-neural-stage2/` untouched.
- **Residual Processes:** None (`pgrep -fa "cmix|wrt_preflight"` empty, `rc=1`).
- **Host Memory at Handoff:** `free -m` reports **`9,264 MiB` available** (`9,489,820 KiB` `MemAvailable`), **`0 MiB` swap used** (`3,072 MiB` `SwapFree`).
