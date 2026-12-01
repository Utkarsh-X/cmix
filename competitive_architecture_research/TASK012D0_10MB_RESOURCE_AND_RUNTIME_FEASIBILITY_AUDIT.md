# TASK ORDER 012D0 — 10MB Resource Feasibility & Runtime Scaling Audit

**Programme:** Hutter Prize — Competitive Architecture Research  
**Foundation:** Task Orders 012A, 012B, 012C1 and 012C2  
**Target System:** `cmix-neif 2.0` Stage 2 (`R2`: `TF1 ON, FastWeights ON`; `BITLSTM`, `SEMCACHE`, Gate/Prompt/Z3 OFF; `-DAUX_BUILD=1 -DNEURAL_HARNESS=1 -DNEURAL_TF1_ONLY=1 -DNEURAL_FASTWEIGHTS=1`, 208-byte vocabulary)  
**Pinned Upstream Commit:** `35d1957a5074db802fc134126afc77b76d931761`  
**Execution Type:** Read-only source and experiment-data investigation (no source edits, no builds, no new compression/decompression runs)

---

## 1. Executive Summary

- **Verdict: `CONDITIONAL GO`** for a gated, minimal clean-mode `10 MB` `R1`-vs-`R2` comparison (after an optional fast `2 MB`/`4 MB` `HUGEPAGE_TICK` saturation check); **`NO GO`** for an un-gated 10-run `10 MB` matrix or any fixture $\ge 14\text{ MB}$ raw without modifying `ppmd_page.h` clamps.
- **Root Cause of `100KB -> 1MB` (`+1.09 GiB`) Peak RSS Growth (`Measured` + `Source-Derived`):**
  1. `R2` (`FastWeights ON`) adds **essentially zero RSS (`< 1 MiB`)** over `R1` (`TF1 ON, FW OFF`) because `fw_dW` (`3.00 MiB`) already sits inside `TransformerOptImpl::spool` (`6.67 MiB`) and `OptModel` + `TF1` + `FW` together consume only `~59 MiB` fixed.
  2. Classical `R0b` (`TASK011`) jumped by the exact same **`+1,143,792 KiB` (`+1.091 GiB`)** between `100KB` and `1MB`. The jump comes from **demand-zero 4 KiB page committing (`calloc` / `mmap` / `.bss` / `rdyrow()` / `arena::Bump`) across `~5.07 GiB` of fixed-virtual-capacity classical `FXCMv1` hash/state tables and `Predictor` mixer weight arenas**, which were partially populated at `100KB` (`55,608` stream bytes) and near-saturated at `1MB` (`599,778` stream bytes).
- **10 MB Memory Safety (`8 GiB` Cap / `9,943 MiB` WSL2 Host RAM):**
  - Under Stage 2 `-c`/`-d` (`AUX_BUILD=1`), `ppmd_page::hilfs = 1` shrinks the initial `1024 MiB` `PPMD` pool to `64 MiB` at stream byte `256` and blocks regrowth until `dyn_halt_bytes >= 8,388,608` (`DYN_HALTE = 8 MiB` model bytes).
  - With `PPMD` held at `64 MiB` (expected on `10 MB` `enwik8` whose post-WRT stream is inferred at `~5.8–6.2 MB < 8.39 MB`), **even `100%` saturation of every lazy table + the theoretical maximum `20`-mixer arena caps at `~5.94 GiB` (`6,085 MiB`)**, leaving **`~2.06 GiB`** margin under the `8.00 GiB` RSS ceiling and **`~3.77 GiB`** under `9,943 MiB` physical RAM.
  - **Adverse Boundary Condition:** `ppmd_page.h` sets `deckel = 9.75 GiB` (`10 GiB - 256 MiB`). Any run that keeps `hilfs=0` (`-e`) or reaches $\ge 8.39\text{ MB}$ post-WRT model bytes (`>= 14 MB` raw `enwik8` or non-WRT data) allows `PPMD` to grow toward `9.75 GiB`, **breaching `8 GiB` and risking swap thrashing on WSL2**.
- **Runtime Projection (`10 MB`):**
  - `smoke_r2_enc` (`689.10 s` vs paired `431.33–450.88 s`) is ruled out as diagnostic overhead or paging/swap stall, but the `+52.8%` higher `user_s` (`661.55 s` vs `433.01 s`) at `100%` CPU cannot be causally attributed from existing `/usr/bin/time -v` logs alone (host CPU clock/power/scheduler telemetry was not logged).
  - Extrapolating marginal stream-byte cost gives **`~50–65 min` (`R1`)** and **`~58–75 min` (`R2`)** per clean `10 MB` run nominally (or up to **`~90–110 min`** per `R2` run if `smoke`-magnitude runtime slowdown recurs).

---

## 2. Verified Historical Memory Measurements

### 2.1 Host Hardware & OS Environment (`WSL2 Ubuntu 24.04`)

Verified from `TASK012C1_FASTWEIGHTS_100KB_RUNTIME_VALIDATION.md`, `TASK012C2_FASTWEIGHTS_1MB_RUNTIME_VALIDATION.md`, `TASK011_RESOURCE_AND_RUNTIME_REPORT.md`, and read-only host queries (`free -m`, `lscpu`, `/proc/meminfo`, `/sys/kernel/mm/transparent_hugepage/*`):

| Resource | Measured Value |
|---|---|
| CPU | `AMD Ryzen 7 250 w/ Radeon 780M Graphics` (`8` cores / `16` threads, x86-64 AVX2/FMA/AVX-512) |
| Physical RAM (`free -m`) | `9,943 MiB` (`10,182,304 kB` = **`9.71 GiB`**) |
| Idle Available RAM | `9,189–9,338 MiB` (`012c1`/`012c2` pre-run records; `9,265 MiB` idle at audit time) |
| Swap Configured | `3,072 MiB` (`3,145,728 kB` = `3.00 GiB`; `0` used in all prior runs) |
| Kernel THP Policy | `transparent_hugepage/enabled = [madvise]`, `defrag = [madvise]` |
| Process RSS Limit | `8.00 GiB` (`8,388,608 KiB`) |
| `10 MB` Fixture on Disk | `/root/benchmark/enwik8_10mb.dat` (`10,000,000` bytes) |

### 2.2 Cross-Scale Benchmark Matrix (`15 KB` -> `100 KB` -> `1 MB`)

| Fixture (Raw / Stream B) | Config / Mode | Wall (s) | User / Sys (s) | Peak RSS (KiB / GiB) | `minflt` | `majflt` / `swaps` | Source |
|---|---|---:|---:|---:|---:|---:|---|
| `15 KB` (`15,000` / ~raw) | `cmix_aux` (`EXP-1B`) | — | — | `2,509,144` (`2.393 GiB`) | — | `0` / `0` | `TASK008` |
| `100 KB` (`100,000` / `55,608`) | `R0b` (`Stage 0/1`, `-c`) | `12.85–15.92` | `8.10` / `5.71` | `4,332,984–4,333,136` (`4.132 GiB`) | `2,168,662` | `0` / `0` | `TASK010`/`011` |
| `100 KB` (`100,000` / `55,608`) | `R1` (`Stage 2`, clean `-c`) | `62.40–63.40` | `47.90–47.99` / `14.62–15.48` | `4,384,968` (`4.182 GiB`) | `2,189,842–2,190,090` | `0–1` / `0` | `TASK012C1` |
| `100 KB` (`100,000` / `55,608`) | `R2` (`Stage 2`, clean `-c`) | `77.47–83.45` | `62.15–66.73` / `14.89–16.61` | `4,385,224–4,386,948` (`4.182–4.184 GiB`) | `2,189,870–2,190,115` | `0–1` / `0` | `TASK012C1` |
| `100 KB` (`100,000` / `55,608`) | `R2` (`Stage 2`, `diag -d`) | `70.15` | `55.14` / `15.05` | `4,390,996` (`4.188 GiB`) | `2,188,793` | `0` / `0` | `TASK012C1` |
| `1 MB` (`1,000,000` / `599,778`) | `R0b` (`Stage 1`, `-c`) | `68.53–70.17` | `59.40–59.52` / `8.79–10.96` | `5,476,512–5,476,824` (`5.223 GiB`) | `2,677,428` | `0` / `0` | `TASK011` |
| `1 MB` (`1,000,000` / `599,778`) | `R1` (`Stage 2`, clean `-c`) | `345.18–392.10` | `328.06–375.72` / `15.50–17.31` | `5,533,356–5,533,736` (`5.277 GiB`) | `2,698,861–2,698,946` | `0` / `0` | `TASK012C2` |
| `1 MB` (`1,000,000` / `599,778`) | `R2` (`smoke_r2_enc`, `diag -c`) | `689.10` | `661.55` / `28.00` | `5,533,208` (`5.277 GiB`) | `2,698,938` | `0` / `0` | `TASK012C2` |
| `1 MB` (`1,000,000` / `599,778`) | `R2` (`Stage 2`, clean `-c`) | `431.33–450.88` | `416.66–427.39` / `14.92–21.78` | `5,532,968–5,533,096` (`5.277 GiB`) | `2,698,618–2,698,687` | `0` / `0` | `TASK012C2` |
| `1 MB` (`1,000,000` / `599,778`) | `R2` (`Stage 2`, `diag -d`) | `521.66` | `499.25` / `22.93` | `5,535,612` (`5.279 GiB`) | `2,696,793` | `0` / `0` | `TASK012C2` |
| `1 MB` (`1,000,000` / `599,778`) | `R2` (`Stage 2`, `clean -d`) | `445.97` | `422.71` / `23.20` | `5,535,660` (`5.279 GiB`) | `2,696,705` | `0` / `0` | `TASK012C2` |

---

## 3. RSS Growth Analysis (`100KB -> 1MB`: `+1,144,616` to `+1,147,744 KiB` / `+1.09 GiB`)

1. **Isolation Against Neural Subsystems (`Measured`):**
   - `R1 - R0b` (`1MB`): `5,533,456 - 5,476,824 = +56,632 KiB` (`+55.3 MiB`) for `TF1` alone ([TASK011_RESOURCE_AND_RUNTIME_REPORT.md](file:///e:/compress/competitive_architecture_research/TASK011_RESOURCE_AND_RUNTIME_REPORT.md#L44-L47)).
   - `R2 - R1` (`100KB` clean `comp1`): `+256 KiB`; (`1MB` clean `comp1`): `-768 KiB`; (`1MB` `diag_dec`): `-388 KiB`. FastWeights introduces **`< 1 MiB` marginal RSS** on top of `R1`.
   - Meanwhile, `100KB -> 1MB` grew by **`+1.091 GiB`** in `R0b` (`TF1 OFF, FW OFF`), **`+1.096 GiB`** in `R1`, and **`+1.092–1.095 GiB`** in `R2`. Thus **`~100%` of the `+1.09 GiB` growth is classical (`FXCMv1` + `Predictor` + `word_label`)**.
2. **Primary Physical Mechanism (`Source-Derived`):**
   - `runner.cpp:930` configures `mallopt(M_MMAP_THRESHOLD, 1 << 20);` (`1 MiB`), so every `calloc()` in `fxcmv1::alloc_kern()` $\ge 1\text{ MiB}$ maps lazy zero-on-demand anonymous pages (`.bss` arrays `ind3` `64 MiB` and `buffer` `16 MiB` behave identically).
   - At `100KB` (`55,608` stream bytes), large `64–256 MiB` `ContextMap3` tables with `C=1` or gated/conditional contexts (`cmC2[1..3,7,13..19]`, `cmcr2`, `cmNum`, `cmNumDate`), `DirectStateMap` (`dcsm0` `512 MiB`, `dcsm` `256 MiB`, etc.), high-cardinality `Mixer1` tables (`mxA[8]=128 MiB`, `mxA[9]=128 MiB`, `mxA[10]=64 MiB`, `mxA2[3]=68.4 MiB`), `StationaryMap` (`maps1+2=63.8 MiB`), `word_label` trie nodes (`48.5 MiB`), `Direct` (`40.0 MiB`), and `Predictor::mixer_0_` (`arena::Bump`) leave roughly `~1.5–1.7 GiB` of their `~5.34–5.53 GiB` total virtual address space untouched.
   - Moving from `55,608` to `599,778` stream bytes (`10.79x`) drives context/hash diversity across almost all remaining 4 KiB pages of `cmC2`/`dcsm`/`cmcr` plus substantial filling of `mxA[8..10]`, `mxA2[2..3]`, `maps1+2`, `mhashtable`, and `mixer_0_` — committing `~1.09 GiB` of additional physical pages (`minflt` rises from `~2.19M` to `~2.70M`, `+508,800` minor faults).
3. **Why `minflt` (`~2.70M`) Exceeds `MaxRSS / 4 KiB` (`~1.38M`):**
   - Two mechanisms multiply minor faults without proportional Peak RSS growth:
     1. **Read-before-write on lazy zero pages:** `ContextMap3::mix()`, `Direct::Ready()`, `Mixer1::rdyrow()`, and `StationaryMap::rdyrow()` inspect slots/flags (`ZERO_PAGE` read fault, `+1` `minflt`, `+0` RSS) before later writing (`+1` COW private fault, `+4 KiB` RSS).
     2. **`ppmd_page` startup + byte-256 shrink:** `memset(V.puffer, 0, 1024 MiB)` (`262,144` faults) followed immediately by `dyn_setze(64 MiB)` (`munmap` `1024 MiB` + `memset` `64 MiB` = `+16,384` faults) in a single run.
4. **Why `-d` Exceeds `-c` by `+2.5 to +5.8 MiB` (`Measured`):**
   - Observed consistently across `R0b`, `R1`, and `R2` (`1MB R2 clean_comp1 = 5,532,968 KiB` vs `clean_dec = 5,535,660 KiB`, `+2,692 KiB`). In `RunDecompression`, `Predictor` lives alongside `ReadHeaderVocfix` / output file buffers (`~2.5 MiB` offset), negligible (`< 0.05%`) vs total RSS.

---

## 4. Source-Level Memory Allocation Map (Active `R1`/`R2` Execution Path)

Every significant allocator/mapping across all 10 mandated subsystems, audited directly from source (`sources/cmix-neif-2.0/src/`):

| # | Subsystem & Symbol | File & Lines | Allocation API & Size | Fixed vs Input-Dep | Page Commit | Init vs Reserved | Grows During Stream? | Retained Until Exit? | Enc vs Dec |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **`PPMD` Frame Pool (`V.puffer`)** | `ppmd.cpp:163-177`; `ppmd_page.cpp:59-138, 160-208, 256-305`; `ppmd_page.h:12-33`; `runner.cpp:926-929` | `memfd_create` + `mmap(MAP_SHARED)` `1024 MiB` start (`4096 MiB` `max_kib`); `V.heap`: `14000 MiB` `MAP_NORESERVE` `PROT_NONE`; `"ppm.page"` sparse file | Start fixed (`1024 MiB`), target size input/miss/clamp-dependent | **Eager `memset(0)`** on current pool (`1024 MiB` at init $\rightarrow$ `64 MiB` at byte 256 when `hilfs=1`) | `V.puffer` zero-initialized upfront; `V.heap` `PROT_NONE` reserved | **Yes** (`dyn_setze` in `64 MiB` steps ONLY after `DYN_HALTE = 8 MiB` model bytes) | Until `~PPMD()` (`ppmd_page::schluss`) | Separate `-c` / `-d` processes |
| 2 | **`PPMD` Bookkeeping (`marke`, `schmutz`, `dat`)** | `ppmd_page.cpp:29, 125-134, 190-198` | `malloc`/`calloc`/`realloc`: `1.0 MiB` + `0.25 MiB` + `0.43 MiB` (`1.7 MiB`) | Scales with `V.rahmen` (`64 Ki`–`1 Mi` frames) | Eager (`V.marke` filled with `LEER`) | Initialized | Realloc'd on `dyn_setze()` | Until `~PPMD()` | Separate |
| 3 | **`FXCMv1` `ContextMap3`/`4`/`RunContextMap` (`cmC2`, `cmcr`, `cmcr2`, `cmNum`, `cmC`, `cmC4`, `cmCR`, `rcmA`)** | `fxcmv1.cpp:179-196, 896-918, 1395-1416, 1601-1617, 3767, 3785-3846, 6132-6176` | `alloc_kern` (`calloc` $\ge 1\text{ MiB} \rightarrow$ anon `mmap`): `2,725 + 288 + 128 + 64.5 + 16 + 8.78 + 1.81 + 3.06 = 3,235.2 MiB` | Fixed virtual size; **input-dependent resident occupancy** | **Lazy 4 KiB** demand-zero (`calloc` anon `mmap`) | Zeroed virtually by OS on page fault | No virtual growth; resident pages grow toward `3,235 MiB` | Retained through coding; freed after `Decompress` (`FreeFxcmMemory/Rest`, `runner.cpp:862-863`), exit in `Compress` | Separate |
| 4 | **`FXCMv1` `DirectStateMap` (`dcsm`, `dcsm0..2`, `dcsmN`)** | `fxcmv1.cpp:3456-3468, 3723-3727, 5695-5701` | `alloc_kern` (`calloc` anon `mmap`): `256 + 512 + 16 + 128 + 64 = 976.0 MiB` (`CxtState`) + `<1 MiB` `sm`/`mmm` | Fixed virtual; input-dependent resident pages | **Lazy 4 KiB** | Zeroed virtually on fault | Resident pages fill toward `976 MiB` | Same as above (`FreeFxcmRest`) | Separate |
| 5 | **`FXCMv1` Mixers (`mxA[0..16]`, `mxA1[0..5]`, `mxA2[0..3]`)** | `fxcmv1.cpp:139, 629-635, 787-794, 3730-3758, 3784` | `alloc_kern` (`calloc` + `rdy[]` `calloc`): `472.3 + 0.45 + 102.5 = 575.3 MiB` | Fixed virtual; **strong input-dependent residency** via `rdyrow()` | **Lazy 4 KiB** (`rdyrow` initializes row `w[j]=129` on first touch) | Virtually reserved zero; `rdyrow` fills on demand | Resident rows fill with unique `cxt` (`deccode`, `c4`, `stream2b`) | Same as above (`FreeFxcmRest`) | Separate |
| 6 | **`FXCMv1` `StationaryMap` (`maps1`, `maps2`), `mhashtable`, `APM` (`apmA0..5`), `smA`/`scmA`/`dictW`** | `fxcmv1.cpp:484-491, 836, 870, 987, 1759-1814, 3710-3721, 6094-6095` | `maps1+2`: `63.8 MiB` (`calloc`, `rdyrow()`); `mhashtable`: `48.0 MiB` (`calloc`); `apmA0..5`: **`49.5 MiB`**; `smA`/`scmA`/`dictW`: `~4.5 MiB` | Fixed virtual sizes | `APM` / `smA` / `dictW`: **Eager** (`54 MiB`); `maps1+2` / `mhashtable`: **Lazy** (`111.8 MiB`) | `APM` filled in `Init()`; `maps`/`mhashtable` lazy | `maps`/`mhashtable` fault pages as contexts diversify | `apm` static; `maps`/`mhashtable` freed in `FreeMemory/Rest` | Separate |
| 7 | **`FXCMv1` ELF `.bss` (`ind3`, `buffer`, `t2`/`wp`/`np`, etc.) & Binary** | `fxcmv1.cpp:3558-3574, 5123`; `size cmix_neural_r2` | Static `.bss` (`137.78 MiB` total ELF `.bss`, incl. `ind3` `64 MiB`, `buffer` `16 MiB`); `.text+.data` `~0.42 MiB` | Fixed ELF mapping; `buffer` touches `pos & 0xffffff` (`16 MiB` wrap) | **Lazy 4 KiB** (except early hot globals) | Demand-zero `.bss` | `buffer` fills `0 -> 16 MiB` linearly up to `16 MiB` stream | Until process exit | Separate |
| 8 | **`ContextManager` Vectors (`history_`, `shared_map_`, `hashes_ind1`)** | `context-manager.cpp:70-81`; `dense_index.h:8` | `std::vector` fill ctors: `history_` `57.2 MiB` (`60M B`), `shared_map_` `122.1 MiB` (`128M B`), `hashes_ind1` `8.7 MiB` (`209^3 B`) | Fixed (`188.0 MiB`) | **Eager** (fill constructor memsets all elements) | Initialized upfront | No | Until `~Predictor()` / process exit | Separate |
| 9 | **`Match` (`10` instances) & `Direct` (`1` instance)** | `predictor.cpp:96-98, 124-147`; `match.cpp:11, 18`; `direct.cpp:8-34` | `Match`: `8 × std::vector<uint32_t>(2M, 0)` = **`61.0 MiB`**; `Direct`: `mmap(MAP_ANONYMOUS)` `32,768` rows = `40.0 MiB` | Fixed virtual (`101.1 MiB`) | `Match`: **Eager** (`61.0 MiB`); `Direct`: **Lazy** (`Ready()`, `40.0 MiB`) | `Match` zeroed upfront; `Direct` lazy `mmap` | `Direct` faults on new bracket contexts | Until `~Predictor()` (`munmap` in `~Direct`) | Separate |
| 10 | **`SSE` (`M_T1`) & `word_label` (`Wordlbl`)** | `sse.cpp:232-261, 347-349`; `word_label.cpp:28-32, 234-258` | `SSE`: `new M_T1()` = **`87.8 MiB`**; `word_label`: `calloc` `68.6 MiB` (`20.1 MiB` `e1` + `48.5 MiB` `nd`/`nb`) | Fixed virtual (`156.4 MiB`) | `SSE`: **Eager** (`87.8 MiB`); `word_label`: `20.1 MiB` **Eager** + `48.5 MiB` **Lazy** | `M_Init()` & `e1` loop eager; `nd` zero-faulted | `nd` faults up to `48.5 MiB` as codeword trie nodes visit | Until `~Predictor()` / exit | Separate |
| 11 | **`Predictor` Mixers (`mixer_0_`, `mixer_1_`, `arena::Bump`, `emhash6`)** | `predictor.cpp:209-254`; `mixer.cpp:51-78`; `mixer.h:24-84`; `arena_alloc.h:22-91` | `arena::Bump` `mmap(64 MiB, MADV_HUGEPAGE)` chunks; `20` layer-0 mixers capped at `limit=10,000` cxts × `~2.29 KiB` = `437 MiB` max (**`~270–320 MiB`** realistic given `9` bounded mixers) + `~15 MiB` `emhash6` | **Dynamic allocation** up to `limit=10,000` cxts/mixer (`~448 MiB` cap) | New chunks virtual zero; `Row()` `memset(0)` commits `~2.29 KiB`/new cxt | Zero-initialized on allocation | **Yes**, chunk-by-chunk (`64 MiB`) until high-cardinality mixers hit `10,000` | **Until process exit** (never freed individually) | Separate |
| 12 | **`TF1` (`OptModel` + `spool` + `TransformerOptImpl`) & `HugeBuf`** | `arena_build.cpp:41-55, 105, 216, 316-323`; `arena_build.h:62-72, 138-160`; `model_opt.cpp:491-518`; `attn.h:92-117` | `HugeBuf::alloc`: `mmap(MAP_HUGEPAGE)` `pool` (`20 MiB` trimmed), `rope_sin/cos` (`32 MiB`), `MapNull` `TransformerOptImpl` (`0.9 MiB`), `spool.alloc` (`6.67 MiB`: `12×KdaState` `701 KiB` + `4×AttnKV` `3.00 MiB` + `fw_dW` `3.00 MiB`), `van.ve`/`unembed_f32` (`~0.4 MiB`) | **Strictly Fixed** (`ATTN_WIN=2048` ring wraps; `~59.3 MiB` measured `R1-R0b`) | **Eager** (weights unpacked + `HugeBuf` / `KDA` / `KV` touched/zeroed) | Initialized upfront (`pool` trimmed; `fw_dW` zeroed) | **No** (fixed ring/matrices) | Until `~Predictor()` (`munmap` in `~HugeBuf`/`operator delete`) | Separate |
| 13 | **`FastWeights` Scratch & Pending Ring (`TransformerOptImpl`)** | `model_opt.cpp:462-489` | Embedded inside `MapNull` `TransformerOptImpl` (`fw_v`, `fw_sq`, `fw_pt`, `fw_pc`, `fw_gxr[64][192]`, `fw_h[4][1024]`, etc. < `0.2 MiB`) + `3.00 MiB` `fw_dW` in `spool` | **Strictly Fixed** (`FWR=64`, `FWK=4`, `FW_TOPK=32`) | Eager inside `0.9 MiB` `MapNull` + `spool` | Zeroed via `MapNull` / `spool` | **No** | Until `~Predictor()` | Separate |
| 14 | **WRT `Dictionary` (`FastWordMap`) & `preprocessor::Encode`/`Decode`** | `dictionary.h:16-93`; `dictionary.cpp:53-87`; `preprocessor.cpp:117-155, 257-266` | `malloc`/`calloc`: `.dict` (`520,804 B`) $\rightarrow$ `~11.5 MiB` (`tab_`/`rtab_` `8 MiB` + indices/blob `3.5 MiB`); `tmpfile()` disk-backed | Proportional to `.dict` (`520 KB` fixed file) | Eagerly populated in `Add()` | Initialized upfront | No | **Destroyed BEFORE `Predictor` init** in `-c`; allocated **AFTER `Predictor` + `FreeFxcm*`** in `-d` | Separate (disjoint lifetime from `Predictor`) |
| 15 | **`IP` Pack/Unpack (`ip_pack.h`) & `runner` I/O Buffers** | `ip_pack.h:82-173`; `runner.cpp:587, 781, 862-867` | `std::vector<uint8_t> d, out` (`LiesDatei` + `reserve`): `~2 × temp_bytes` (`~1.2 MiB` @ 1MB, `~12–13 MiB` @ 10MB); `io_buffer_kb` static buffer in `.bss` | `ip_pack` proportional to post-WRT file (`~1.2×–1.25×` ×2) | Eager during `Pack`/`Unpack` | Initialized | No | **`ip_pack` vectors destroyed BEFORE `Predictor`** in `-c` and **AFTER `~Predictor`** in `-d` | Separate (disjoint lifetime from `Predictor`) |
| 16 | **`HUGEPAGE_COLLAPSE` / `HUGEPAGE_TICK`** | `page_registry.h:52-66`; `huge_pages.h:65-113`; `runner.cpp:634, 707, 821, 853` | Registry `Table` in `.bss` (`256` entries); `MADV_COLLAPSE` on 2 MiB blocks with `mincore` `present >= 448/512` (`>= 87.5%`) | Fires at `c-init`/`d-init`, then `pos >= 1, 2, ... 8 MiB`, every `16 MiB` | Promotes existing dense `4 KiB` pages to `2 MiB` THP (`<= +12.5%` on blocks `>= 87.5%` full) | Zero-alloc check | Fires at `>= 1 MiB` stream bytes (will trigger 5× at `10 MB`) | N/A | Both |

*(Note: `SEMCACHE` [`2,098 MiB`], `BITLSTM`, `tf_z3::MentionIndex` [`16 MiB`], `alias_prompt`, `tf_author_prompt`, and `census_block`/`metablock` are verified compiled/gated OFF in Stage 2 `R1`/`R2`, consuming `0 B` RSS and `0 B` VSZ.)*

---

## 5. PPMd Memory Behavior

1. **Virtual Heap & Pool Architecture:** `Predictor::AddPPMD()` (`predictor.cpp:106`) constructs `PPMD(order=25, memory=14000, ...)` -> `StartSubAllocator(14000)` (`ppmd.cpp:163-177`). `ppmd_page::start()` reserves `14,000 MiB` (`13.67 GiB`) `PROT_NONE` canonical virtual address space (`V.heap`), opens sparse disk backing file `"ppm.page"`, creates an anonymous `memfd` frame pool initialized at `puf = 1024 MiB` (`262,144` frames) plus mirror pages, and executes **`memset(V.puffer, 0, 1024 MiB)` upfront** (`ppmd_page.cpp:137`).
2. **`hilfs=1` Early Shrink & Hold Behavior in Stage 2:** Because `cmix_neural_r1` and `cmix_neural_r2` compile with `-DAUX_BUILD=1` (`makefile:206-220`) and invoke `-c`/`-d`, `runner.cpp:926-929` sets `ppmd_page::hilfs = 1`.
   - At `DYN_TAKT = 256` model bytes (`ppmd_page.h:30-31`, ticked once per post-WRT byte by `ppmd_PrepareByte()` at `ppmd.cpp:1554`), `dyn_pruefe()` (`ppmd_page.cpp:256-260`) caps `frei_kib` at `ber_kib = (V.fehlgriff * 4096) >> 10` (only misses so far) and shrinks immediately (`ppmd_page.cpp:293-294`) to **`DYN_MIN_MIB = 64 MiB`** via `dyn_setze()`, reclaiming **`960 MiB`**.
   - **Growth Gate (`DYN_HALTE = 8ULL << 20`):** Growth back above `64 MiB` (`ppmd_page.cpp:296-303`) requires `zw >= V.rahmen + 64 MiB` to hold continuously for **`DYN_HALTE = 8,388,608` model bytes (`8 MiB`)**. Because `MetablockInert() == true` disables `PpmdWaermen()` (`runner.cpp:453-459`), `dyn_uhr` advances strictly 1:1 with post-WRT stream bytes (`temp_bytes`).
   - **Target Ceiling Hazard:** Above `8,388,608` model bytes, `dyn_pruefe()` grows `V.puffer` in `64 MiB` steps up to `min(max_kib = 4096 MiB, ber_kib, deckel - fremd_kib)`, where **`deckel = DYN_KLEMME_KIB - DYN_ABSTAND_KIB = 10,485,760 - 262,144 KiB = 9.75 GiB`** (`ppmd_page.h:21-27`). Note `9.75 GiB > 8.00 GiB` policy cap and `> 9.71 GiB` WSL2 physical RAM.

---

## 6. FXCM Memory Behavior

- **`FXCM` Allocates Fixed Virtual Buffers Once, Commits Pages Lazily:** `fxcmv1::Predictor` + `PredictorInit()` allocates all memory up front via static arrays (`.bss` `137.78 MiB`, inline `APM` `49.5 MiB`) and `alloc_kern()` (`calloc()` $\rightarrow$ `mmap` above `1 MiB` per `runner.cpp:930`). It performs **zero dynamic heap resizing or `realloc` growth during coding** (`ColumnContext` uses fixed inline `vec<U8, 2048>` and `vec<U32, 32>` at `fxcmv1.cpp:2070-2076`).
- **Virtual Capacity Breakdown (`~4,965 MiB` Lazy + `~54 MiB` Eager + `~82 MiB` `.bss`):**
  - `cmC2[0..20]` (`2,725.0 MiB`), `dcsm/0/1/2/N` (`976.0 MiB`), `mxA[0..16]` (`472.3 MiB`), `cmcr[0..8]` (`288.0 MiB`), `cmcr2[0..3]` (`128.0 MiB`), `mxA2[0..3]` (`102.5 MiB`), `cmNum/Link/Date` (`64.5 MiB`), `maps1+2` (`63.8 MiB`), `ind3` (`.bss`, `64.0 MiB`), `mhashtable` (`48.0 MiB`), `rcmA[0]` (`16.0 MiB`), `buffer` (`.bss`, `16.0 MiB`), `cmC`/`cmC4`/`cmCR`/`mxA1` (`14.1 MiB`), eager `APM`/`smA`/`scmA`/`dictW` (`~54.0 MiB`).
- **Lifetime:** All `FXCM` memory stays live until `Predictor::FreeFxcmMemory()` / `FreeFxcmRest()` runs immediately **after** `Decompress()` in `-d` (`runner.cpp:862-863`), or until process exit in `-c`.

---

## 7. TF1 and FastWeights Fixed Memory

| Component | Exact Allocation | Virtual / RSS | Growth Across `100KB -> 1MB -> 10MB`? |
|---|---|---:|---|
| **`TF1` Static Weights & Arenas (`OptModel`)** | `pool` (`20 MiB` `HugeBuf` trimmed), `rope_sin`/`cos` (`32 MiB`), `unembed_f32` (`156 KiB`), `van[0..3].ve` (`208 KiB`) | `~51.7 MiB` | **Constant (`0 B` growth)** |
| **`TF1` State Pool (`spool`) + `TransformerOptImpl`** | `12 × KdaState` (`701,184 B`) + `4 × AttnKV` (`3,145,728 B`, `ATTN_WIN = 2048`) + `MapNull` `TransformerOptImpl` (`~0.9 MiB`) | `~4.6 MiB` | **Constant (`0 B` growth; `AttnKV` wraps cleanly at `2048`)** |
| **`FastWeights` (`R2` incremental over `R1`)** | `fw_dW` inside `spool` (`4 × 1024 × 192 × 4 B = 3,145,728 B`) + fixed scratch/pending ring inside `TransformerOptImpl` (`FWR=64`, `FWK=4`, `FW_TOPK=32`) | **`3.00 MiB` (`fw_dW`) + `<0.2 MiB`** | **Constant (`0 B` growth)** |
| **Measured Total (`R1` / `R2` vs `R0b`)** | Verified `TASK011` (`R1-R0b = +55.3 MiB` `comp1` / `+59.3 MiB` `dec1`) & `TASK012C2` (`R2-R1 < 1 MiB`) | **`~55–60 MiB`** | **Strictly constant (`O(1)`)** |

---

## 8. Input-Dependent Memory Mechanisms (Workstream B — Explicit Answers)

1. **Does PPMd have a fixed memory ceiling?** **Yes:** `SASize = 14000 MiB` virtual heap + sparse `"ppm.page"` backing file (`ppmd.cpp:163`), `ppmd_page` resident frame pool ceiling `max_kib = 4096 MiB`, and process-RSS clamp `deckel = 9.75 GiB` (`ppmd_page.h:21-27`) plus the `hilfs=1` miss cap `ber_kib = (V.fehlgriff * 4096) >> 10`.
2. **Does its resident memory approach that ceiling progressively?** **Only past `DYN_HALTE = 8 MiB` (`8,388,608` model bytes).** Under `hilfs=1`, `PPMD` commits `1024 MiB` at startup, drops immediately to `64 MiB` at byte `256`, and stays flat at `64 MiB` until `dyn_halt_bytes >= 8,388,608`, after which it grows in `64 MiB` increments toward `min(4096 MiB, ber_kib, 9.75 GiB - fremd_kib)`.
3. **Does FXCM allocate data-dependent memory?** **Not dynamically via heap growth (`realloc`), yes via lazy page faulting:** virtual sizes (`~5.02 GiB`) are allocated once at init, and physical 4 KiB pages are faulted on demand as distinct contexts/hashes/bytes are visited.
4. **Does TF1 memory remain essentially constant across corpus sizes?** **Yes** (`~56 MiB`, fixed `ATTN_WIN = 2048` KV ring, `KDA` states, and `OptModel` arenas).
5. **Does FastWeights memory remain essentially constant?** **Yes** (`3.00 MiB` `fw_dW` inside `spool` + fixed `FWR = 64` ring).
6. **Which component is responsible for the majority of the measured `+1.09 GiB` increase?** **Demand-zero 4 KiB page population across `FXCMv1` lazy tables (`cmC2`, `dcsm0..2/N`, `cmcr`, `cmcr2`, `mxA`, `mxA2`, `maps1+2`, `mhashtable`, `ind3`) plus `Predictor`'s `mixer_0_` `arena::Bump` (`~11` high-cardinality mixers filling toward `10,000` contexts each) and `word_label` trie nodes.** *(Exact per-table split at 100KB vs 1MB cannot be measured without new `/proc/<pid>/smaps` telemetry, which is prohibited here.)*
7. **Is there an obvious memory saturation point?** **Yes — `~5.80–5.94 GiB` (while `PPMD` remains shrunk at `64 MiB`),** because total lazy capacity (`5,068.7 MiB` non-arena + `~270–448 MiB` `mixer_0_` cap) + eager floor (`550.9 MiB`) is strictly bounded.
8. **Could the `10 MB` fixture trigger a different allocation regime?** **Two regime boundaries sit adjacent to `10 MB`:**
   - **`HUGEPAGE_TICK` (`huge_pages.h:98`, crossed cleanly):** Fires for the first time at `pos >= 1,048,576` stream bytes (`~1.75 MB` raw) and every `1 MiB` up to `8 MiB` (`5×` on `10 MB`), promoting blocks with `>= 87.5%` present pages via `MADV_COLLAPSE` (`<= +12.5%` density fill, still bounded by `~5.94 GiB`).
   - **`ppmd_page` `DYN_HALTE` (`8,388,608` model bytes, NOT expected to cross on `enwik8_10mb.dat`):** Expected `10 MB` `enwik8` post-WRT stream (`~5.8–6.2 MB`, `Inferred` from `0.556x` @ 100KB and `0.600x` @ 1MB) remains `< 8.39 MB`, so `PPMD` stays at `64 MiB`. However, any input/fixture exceeding `8.39 MB` post-WRT (or running `-e` with `hilfs=0`) enters `PPMD` regrowth toward `9.75 GiB`.

---

## 9. 10MB Memory Scenarios

### 9.1 Per-Component Synthesis (`Fixed` vs `Input-Dependent` vs `10 MB` Behavior)

| Component | Fixed Memory | Input-Dependent Memory | Expected `10 MB` Behavior | Confidence |
|---|---:|---|---|---|
| **`PPMD` (`ppmd_page`, `-c`/`-d` `hilfs=1`)** | `1,024 MiB` init peak $\rightarrow$ `64 MiB` shrunk + `~1.7 MiB` meta (`~65.7 MiB` steady) | `0 B` below `8.39 MB` model bytes; `64..4096 MiB` step growth above `8.39 MB` | **Remains at `64 MiB`** if `enwik8_10mb` post-WRT `< 8.39 MB` (`~6.0 MB` inferred); **cliff to `1–3+ GiB` above `8.39 MB`** | **High** (source-exact; WRT ratio inferred) |
| **`FXCM` `cmC2` / `dcsm` / `cmcr*` / `cmNum*`** | `~54 MiB` eager (`APM`, `smA`, `scmA`, `dictW`) | Up to `4,311 MiB` lazy commit (`~95–99%` populated by `1MB`) | Saturates remaining `~1–5%` (`+50–150 MiB` over `1MB`) | **High** |
| **`FXCM` `mxA` / `mxA2` / `maps1+2` / `mhashtable` / `.bss`** | `~0 MiB` eager | Up to `769 MiB` lazy (`mxA[8,9,10]`, `mxA2[2,3]`, `maps`, `buffer[16 MiB]`) | Continues filling toward near-saturation (`+150–260 MiB` over `1MB`; `buffer` reaches `~6/16 MiB`) | **Medium–High** |
| **`ContextManager` + `Match` + `SSE` + `Direct`** | `336.8 MiB` eager (`history_`, `shared_map_`, `Match`, `SSE`) | Up to `40.0 MiB` lazy (`Direct`) | `Direct` saturates toward `40 MiB` (`+10–20 MiB`) | **High** |
| **`word_label`** | `~20.1 MiB` eager (`e1`) | Up to `48.5 MiB` lazy (`nd`, `nb`) | Trie nodes fill (`+15–30 MiB` over `1MB`) | **Medium–High** |
| **`Predictor` `mixer_0_` (`arena::Bump` + `emhash6`)** | `< 1 MiB` | `~270–320 MiB` realistic cap (`448 + ~15 MiB` hard theoretical cap) | High-cardinality mixers (`~11/20`) saturate `limit=10,000` rows (`+50–150 MiB`) | **Medium–High** |
| **`TF1` + `FastWeights`** | **`~59.3 MiB`** (`OptModel` + `spool` incl. `3 MiB` `fw_dW`) | **`0 B`** (`ATTN_WIN=2048`, `FWR=64`) | Strictly constant (`~59.3 MiB`) | **High** (`Measured` + `Source`) |
| **WRT `Dictionary` + `ip_pack`** | `~11.5 MiB` transient | `~12–13 MiB` transient (`~2× temp_bytes`) | Runs strictly before `Predictor` (`-c`) or after `FreeFxcm*` (`-d`); **`0 B` at Peak RSS** | **High** |
| **`HUGEPAGE_TICK` (`MADV_COLLAPSE`)** | `0 B` | Fills `<= 12.5%` gaps in blocks already `>= 87.5%` present | Fires `5×` (`1–5 MiB`); bounded inside `100%` table cap (`~+0–40 MiB` incremental) | **Medium** (untested `>1MB`) |

### 9.2 Three `10 MB` Peak RSS Scenarios (Evidence Labelled Explicitly)

Baseline anchor: Measured `1MB` `R2` max = `5,535,660 KiB` (`5.279 GiB`). Limit: `8.00 GiB` process RSS on `9,943 MiB` (`9.71 GiB`) physical RAM.

1. **Conservative Scenario (`~5.57 GiB` / `~5,706 MiB`) — `[Source-Derived + Inferred]`:**
   - *Assumptions:* `PPMD` stays `64 MiB` (`hilfs=1`, post-WRT `< 8.39 MB`); `FXCM`/`word_label`/`mixer_0_` add `~+300 MiB` above `1MB` as `mxA[8,9]`, `cmNum`, `buffer`, and bounded mixers plateau.
   - *Margins:* `+2.43 GiB` below `8 GiB` cap; `+4.14 GiB` below total RAM (`~3.4 GiB` free headroom); **`0` swap risk**.
2. **Expected Scenario (`~5.68–5.85 GiB` / `~5,818–5,990 MiB`) — `[Source-Derived + Inferred]`:**
   - *Assumptions:* Post-WRT stream `~5.8–6.2 MB` (`< 8.39 MB`, `PPMD = 64 MiB`); lazy tables reach `~97–99%` (`~4,950–5,020 MiB`); `mixer_0_` reaches realistic cap (`~280–310 MiB`); `5×` `HUGEPAGE_TICK` `MADV_COLLAPSE` fills `~20–50 MiB` on dense `2 MiB` blocks; eager floor `551 MiB`.
   - *Margins:* **`+2.15 to +2.32 GiB` below `8 GiB` cap**; `+3.86–4.03 GiB` below total RAM (`~3.1–3.3 GiB` free headroom); **`0` swap risk**.
3. **Upper-Bound / Adverse Scenarios — `[Source-Derived Boundary]`:**
   - **3a. Hard Non-`PPMD`-Regrowth Ceiling (`~5.94 GiB` / `6,085 MiB`):** Assumes `100.0%` of every lazy page (`5,068.7 MiB`) + full `20`-mixer theoretical arena (`448 MiB` + `18 MiB` `emhash6`) + `550.9 MiB` eager (`PPMD = 64 MiB`). **Still `+2.06 GiB` below `8.00 GiB` cap!**
   - **3b. Adverse `PPMD`-Regrowth Regime (`~6.73–8.47+ GiB`, up to `9.75 GiB`):** Occurs **only** if `hilfs = 0` (`-e`, keeps `1024 MiB`) OR stream bytes reach `>= 8,388,608` (`DYN_HALTE`), allowing `ppmd_page` to grow toward `min(4096 MiB, ber_kib, 9.75 GiB - fremd_kib)`. **Breaches `8.00 GiB` cap and triggers swap on WSL2.**

---

## 10. Runtime Variability Assessment

### 10.1 Recorded Evidence (`TASK012C1` & `TASK012C2`)

| Run | Stream B | Variant | `wall_s` | `user_s` | `sys_s` | `cpu%` | `invol_ctx` | `majflt` / `swaps` | `fs_in` / `fs_out` | `avail_mb_before` |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `012C1` `r2_clean_comp1/2` | `55,608` | clean | `77.47 / 83.45` (mean `80.46`) | `62.15 / 66.73` | `14.89 / 16.61` | `99%` | — | `0–1` / `0` | — | `~9,260` |
| `012C2` `smoke_r2_enc` | `599,778` | diag | **`689.10`** | **`661.55`** | `28.00` | `100%` | **`2,173`** | `0` / `0` | `0` / `42,224` | `9,228` |
| `012C2` `smoke_r2_dec` | `599,778` | diag | `473.20` | `443.50` | `29.57` | `99%` | `1,455` | `0` / `0` | `0` / `42,768` | `~9,230` |
| `012C2` `r2_clean_comp1` | `599,778` | clean | `431.33` | `416.66` | `14.92` | `100%` | `1,603` | `0` / `0` | `0` / `4,816` | `9,335` |
| `012C2` `r2_diag_comp` | `599,778` | diag | `450.17` | `433.01` | `17.27` | `100%` | `1,630` | `0` / `0` | `0` / `42,224` | `9,324` |
| `012C2` `r2_diag_dec` | `599,778` | diag | `521.66` | `499.25` | `22.93` | `100%` | `1,796` | `0` / `0` | `0` / `42,768` | `9,322` |
| `012C2` `r2_clean_comp2` | `599,778` | clean | `450.88` | `427.39` | `21.78` | `99%` | `1,496` | `0` / `0` | `0` / `4,816` | `9,311` |
| `012C2` `r2_clean_dec` | `599,778` | clean | `445.97` | `422.71` | `23.20` | `99%` | `1,598` | `0` / `0` | `0` / `5,360` | `9,312` |
| `012C2` `r1_clean_comp1/2` | `599,778` | clean | `345.18 / 392.10` (mean `368.64`) | `328.06 / 375.72` | `17.31 / 15.50` | `100/99%` | `1,077 / 1,418` | `0` / `0` | `0` / `4,816` | `9,191 / 9,338` |

### 10.2 Diagnostic Determination of Variance

- **What existing evidence rules out (`Measured`):**
  1. **Diagnostic Instrumentation:** `r2_diag_comp` ran the identical `cmix_neural_r2_diag` binary (`42,224` `fs_outputs`, identical `step_tot=599,607`, `col_apply=67,432,645`, and output SHA-256 `614931de...`) in `450.17 s` (matching `r2_clean_comp2` at `450.88 s`).
  2. **Paging / Swap / Disk Input Stalls:** `smoke_r2_enc` had `majflt = 0`, `swaps = 0`, `fs_inputs = 0`, `cpu_pct = 100%`, and `avail_mb_before = 9,228 MiB`.
  3. **Algorithmic Work Difference:** Output SHA-256 and all `DIAG_*` counters were bit-identical between `smoke_r2_enc` and `r2_diag_comp`.
- **What existing evidence shows (`Measured`) vs what remains unattributed:**
  - `smoke_r2_enc` spent **`+228.54 s` (`+52.8%`) more `user_s`** (`661.55 s` vs `433.01 s`) and logged `+33.3%` more `invol_ctx` (`2,173` vs `1,630`) while pegged at `100%` CPU. Likewise, `r1_clean_comp1/2` varied by `13.6%` (`345.18 s` vs `392.10 s`) and `r2_diag_dec` vs `clean_dec` by `17.0%`.
  - **Strict Assessment:** Existing Task 012C2 logs do **not** record host CPU clock frequency, thermal sensors, power state, or external Windows host load; therefore, **the physical root cause of the `user_s` variance in `smoke_r2_enc` cannot be confirmed from available evidence.** For operational planning, single-run `R2` wall-time must be modeled with a **`1.0x–1.56x` observed variance factor**.

### 10.3 `10 MB` Runtime Planning Range

Marginal stream-byte slopes (`(1MB_clean_mean - 100KB_clean_mean) / (599,778 - 55,608)`):
- `R1`: `(368.64 - 62.90) / 544,170 = 0.5618 ms / stream byte` (`O(1)` per byte verified via saturated `ATTN_WIN=2048` and flat `col_step_fn/step`).
- `R2`: `(441.11 - 80.46) / 544,170 = 0.6628 ms / stream byte` (`+0.101 ms / byte` = `+18.0%` over `R1`).

| Run Scope (`10 MB`, `~6.0M` inferred stream B) | Nominal Planning Range | Worst Observed-Factor Range (`1.56x`) | Notes |
|---|---|---|---|
| **Single `R1` `-c` (or `-d`), clean** | **`50–65 min`** (`~57 min` central) | `~78–100 min` | `~1.1 MB` archive |
| **Single `R2` `-c` (or `-d`), clean** | **`58–75 min`** (`~67 min` central) | **`~90–115 min`** | `~1.1 MB` archive; **`~185 MB` `.p32` if `diag`** |
| **Minimal Paired (`1× R1 -c/-d`, `1× R2 -c/-d`)** | **`~3.8–4.7 hours`** (`4` runs) | `~5.8–7.2 hours` | Recommended `10 MB` minimum |
| **Full `012C2` 10-Run Matrix** | **`~9.5–12 hours`** (`10` runs) | **`~14–18 hours`** | `~750 MB` diag traces; excessive time before lean verification |

---

## 11. 10MB Feasibility Verdict

**Verdict: `CONDITIONAL GO`**

A `10 MB` `R1`-vs-`R2` comparison on `/root/benchmark/enwik8_10mb.dat` **fits safely inside the `8.00 GiB` process RSS ceiling and `9,943 MiB` WSL2 physical RAM (`~5.68–5.94 GiB` bounded ceiling, `0` swap)** *if and only if* `ppmd_page` remains in its `hilfs=1` `64 MiB`-clamped state (`temp_bytes < 8,388,608`) and execution is serialized under clean pre-flight gates. An unconditional 10-run `10 MB` campaign or scaling to $\ge 14\text{ MB}$ without modifying `DYN_KLEMME_KIB` is **`NO GO`**.

---

## 12. Recommended Next Fixture Size & Execution Sequence

Rather than launching a 10-run `10 MB` matrix (`~10–18 h`) blind to `HUGEPAGE_TICK` (`1 MiB` trigger, never crossed at `1MB`), use a two-step progression preserving the **exact 208-vocab, TF1+FastWeights-only configuration (`BITLSTM=0`, `SEMCACHE=0`)**:

1. **Step 1 (Recommended Fast Check): Intermediate `2 MB` (`~1.2M` stream B) OR `4 MB` (`~2.4M` stream B) Single `R2` Run (`1` `-c` clean, `~14–28 min`):**
   - *Technical Justification (not convenience):* Crosses `HUGEPAGE_TICK(pos >= 1ULL << 20)` (`1 MiB` / `2 MiB`) for the first time, verifies post-WRT compression factor and `MADV_COLLAPSE` Peak RSS empirically (`expected ~5.5–5.85 GiB`) in under 30 minutes before committing `4+` hours to `10 MB`.
   - *Spec:* `cmix_neural_r2 -c`, `208` vocab, `TF1 ON, FW ON, BITLSTM OFF, SEMCACHE OFF`, production binary (`1` compression run, optional `1` `-d` check if verifying roundtrip = `1`–`2` runs total).
2. **Step 2 (Target Experiment): Lean `10 MB` Paired `R1` vs `R2` Comparison (`4` clean runs first, `~4.1 h`):**
   - *Spec:* `/root/benchmark/enwik8_10mb.dat`, `cmix_neural_r1` (`1× -c`, `1× -d`) and `cmix_neural_r2` (`1× -c`, `1× -d`), production clean binaries first (`208` vocab, `TF1+FW`, `BITLSTM=0`, `SEMCACHE=0`). Run `1× r2_diag_comp` only if `4`-run clean RSS and roundtrip pass cleanly and FastWeights internal counters are desired (`~+1.1 h`).
3. **Hard Stop Beyond `10 MB`:** Do **not** run `> 10 MB` (`>= 14 MB` raw) until `DYN_KLEMME_KIB` in `ppmd_page.h` is lowered below `8 GiB` (or regrowth capped in validation builds).

---

## 13. Experimental Safety Protocol

- **Pre-Run Memory Gate (Mandatory before every run):**
  - Verify `MemAvailable >= 7,500 MiB` (`>= 7.32 GiB`) and `SwapUsed == 0` via `/proc/meminfo` / `free -m`.
  - Verify `hilfs=1` invocation (`-c` or `-d` only; **never `-e`**).
  - Verify `0` concurrent builds, `0` concurrent compression processes, strictly serialized 1-process execution under `/usr/bin/time -v`.
- **In-Run / Post-Run Hard Stop Conditions (Abort Remaining Queue Immediately If Any Trigger):**
  1. Process Peak RSS (`max_rss_kb`) **$> 7,340,032\text{ KiB}$ (`7.00 GiB`)** on `2/4/10 MB` (or live `VmRSS > 7.25 GiB`), or **$> 8.00\text{ GiB}$** absolute ceiling.
  2. Any swap usage (`SwapUsed > 0` or `time -v` `swaps > 0`), or `majflt > 5` indicating disk paging pressure.
  3. Post-WRT intermediate stream length **`>= 8,000,000` bytes** (approaching `DYN_HALTE = 8,388,608`).
  4. Any non-zero exit status or `cmp -s` / SHA-256 roundtrip mismatch.

---

## 14. Unresolved Questions (Requiring Future Measurement)

1. Exact post-WRT byte count of `/root/benchmark/enwik8_10mb.dat` (prohibited from running WRT in this audit; inferred `~5.8–6.2 MB`, `DYN_HALTE` margin `~2.2–2.6 MB`).
2. Exact physical Peak RSS delta (`<= +12.5%` on dense blocks) from `HUGEPAGE_TICK` (`MADV_COLLAPSE`) once `pos >= 1,048,576` stream bytes.
3. Exact per-subsystem resident breakdown (`FXCM` `cmC2` vs `dcsm` vs `mxA` vs `mixer_0_`) via `/proc/<pid>/smaps_rollup` / `/proc/<pid>/smaps` (not collected in `012C1`/`012C2`).
4. Physical cause of the `smoke_r2_enc` `+52.8%` `user_s` slowdown (uncollected host CPU frequency/scheduler telemetry during `012C2`).

---

## 15. Explicit Recommendation

**Approve `CONDITIONAL GO`** for the following authorized sequence once execution authorization is granted:
1. Run a **single `2 MB` or `4 MB` `R2` clean `-c` RSS verification** (`~14–28 min`, `<= 6.0 GiB` expected) to confirm `HUGEPAGE_TICK` stability and post-WRT ratio; then
2. Execute a **minimal clean `10 MB` paired `R1` (`-c`/`-d`) vs `R2` (`-c`/`-d`) comparison (`4` runs, `~4.1 h`)** under Section 13's `7.5 GiB` available-RAM gate and `7.0 GiB` early-stop / `8.0 GiB` hard ceiling — deferring repeat runs and `~185 MB`-trace diagnostic passes until the `4`-run clean comparison passes bit-exact roundtrip and RSS safety gates.
