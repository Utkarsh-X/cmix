# TASK012E4E — PPMd `DYN_HALTE` MEMORY-SAFETY BOUNDARY AUDIT

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task Order:** `TASK012E4E` (Work Package A)  
**Target Baseline:** `cmix-neif 2.0` pinned upstream commit `35d1957a5074db802fc134126afc77b76d931761` & Stage 3 `R4` (`cmix_neural_r4`, `alpha = 0.50`)  
**Execution Mode:** Strictly read-only source audit and existing-artifact analysis (zero builds, zero runs, zero source edits)  
**Audit Verdict:** **CONDITIONAL GO (NO-GO on unmodified `ppmd_page.h` above `8,000,000` model-byte gate / `~13.4 MB` raw `enwik8`; GO once safe-clamp Option 3 or Option 2 is applied)**

---

## 1. Evidence Provenance Legend

Every substantive claim in this audit is tagged with one of the following labels:
- **`SOURCE FACT`**: Observed verbatim in source files (`ppmd_page.h`, `ppmd_page.cpp`, `ppmd.cpp`, `runner.cpp`, `censblock_seite.h`, `fxcmv1.cpp`, etc.) in this session.
- **`INDEPENDENTLY VERIFIED`**: Confirmed by hashes, command outputs, `/proc` telemetry, or recorded outputs inside validated Stage 2/3 result artifacts (`TASK012E4B/4C/4D`, `mem_timeline.csv`, `run_summary.json`).
- **`PUBLISHED CLAIM`**: Reported in upstream `README.md` or `training/README.md` without independent local end-to-end execution.
- **`INFERENCE`**: Logical or mathematical derivation from `SOURCE FACT` and `INDEPENDENTLY VERIFIED` observations.
- **`HYPOTHESIS`**: Unverified projection or empirical hypothesis requiring an authorized experiment to confirm.

---

## 2. Executive Summary

Unmodified `cmix-neif 2.0` (`ppmd_page.h`, `ppmd_page.cpp`, `ppmd.cpp`) contains an explicit, structural memory-safety boundary past `10 MB` when executed on our WSL2 environment (`MemTotal = 10,182,296 KiB = 9.711 GiB`, project hard limit `8.00 GiB = 8,388,608 KiB`, `7.00 GiB` abort gate):

1. **`DYN_HALTE = 8,388,608` (`8ULL << 20`) counts continuous `dyn_tick()` model-byte calls (`SOURCE FACT`, `ppmd_page.h:14-15`, `ppmd_page.cpp:296-302`)**, NOT raw `enwik8` bytes and NOT wall-clock seconds. In Stage 3 `R4` (`AUX_BUILD=1`, `NEURAL_HARNESS=1`, `MetablockInert() == true`), `dyn_tick()` executes strictly **1:1 with `PPMD::ByteUpdate()` (`post_ts` transformed stream bytes)**.
2. **Immediate shrink holds ONLY until miss-gating and `DYN_HALTE` clear (`SOURCE FACT`, `ppmd_page.cpp:256-305`)**: Under `AUX_BUILD=1` `-c`/`-d` (`ppmd_page::hilfs = 1`, `runner.cpp:926-929`), `ppmd_page::start()` still eagerly `memset`s **`1,024 MiB` (`1,048,584 KiB` with `SPIEGEL=2`)** at startup (`ppmd.cpp:167-169`, `ppmd_page.cpp:137`), then shrinks at poll #1 (model byte `256`) to **`DYN_MIN_MIB = 64 MiB` (`65,544 KiB`)** because `ber_kib = 4 * V.fehlgriff KiB < 1,048,584 KiB`. However, once cache misses reach `V.fehlgriff >= 40,962` (`~160 MiB` of misses) and headroom under `deckel` allows `zw >= 32,768` frames (`128 MiB + 32 MiB` reserve), `V.dyn_halt_bytes` increments by `256` every `256` model bytes toward `8,388,608`.
3. **Why unmodified `DYN_KLEMME_KIB` fails on our WSL2 host (`SOURCE FACT` + `INFERENCE`)**: Upstream sets `DYN_KLEMME_KIB = 10,485,760 KiB` (`10.00 GiB`) and `DYN_ABSTAND_KIB = 262,144 KiB` (`256 MiB`), yielding `deckel = 10,223,616 KiB` (**`9.750 GiB`**) (`ppmd_page.h:21-27`, `ppmd_page.cpp:241`). Because `R4` non-PPMd RSS plateaus near `~5.35 GiB` (`fremd_kib ~ 5,610,464 KiB` at `10 MB`), upstream's `deckel` falsely computes **`~4.40 GiB` of "free headroom"** — exceeding BOTH our `8.00 GiB` safety cap AND our `9.711 GiB` physical WSL2 RAM! After `DYN_HALTE` fires, `N_ziel` jumps in `64 MiB` multiples toward `min(4096 MiB, ber_kib, deckel - fremd_kib)`, pushing total RSS toward **`~9.4+ GiB`** (`OOM / swap failure`).
4. **Why `10 MB` was safe while `>= ~13.44 MB` raw `enwik8` enters the hazard (`INDEPENDENTLY VERIFIED` + `INFERENCE`)**: At `10,000,000 B` raw `enwik8`, `post_ts = 6,240,586 B` (`74.39%` of `8,388,608 B`, `2,148,022 B` below `DYN_HALTE`), so `V.dyn_halt_bytes >= DYN_HALTE` is mathematically unreachable. At the observed `0.6241x` WRT/IP ratio, **`8,388,608` model bytes corresponds to `~13.44 MB` raw `enwik8`** (worst case if `M_arm` miss-gating already passed early, or **`~14–19 MB`** in practice depending on when `V.fehlgriff >= 40,962` occurs).
5. **Safe clamping is bit-exact invariant (`SOURCE FACT`)**: `ppmd_page` is strictly a write-back cache over `(V.fd, V.dat, V.heap)`. Changing `V.rahmen`, `DYN_KLEMME_KIB`, `max_kib`, or startup `puf` changes **zero** `ppmd_Model` outputs, zero neural inputs, and zero coder bits.

---

## 3. Detailed Answers to Q1–Q10

### Q1. Exact variable, unit, and all call sites updating `V.dyn_halt_bytes` vs `DYN_HALTE`

- **Constants (`SOURCE FACT`, `src/models/ppmd_page.h:12-33`)**:
  - `DYN_HALTE = (0) ? (0) : (8ULL << 20);` = **`8,388,608`**
  - `DYN_TAKT = (0) ? (0) : 256ULL;` = **`256`**
  - `DYN_STUFE_MIB = (0) ? (0) : 64ULL;` = **`64 MiB`** (`stage = 16,384` 4 KiB frames)
  - `DYN_RESERVE_MIB = 32ULL;` = **`32 MiB`** (`reserve = 8,192` frames)
  - `DYN_MIN_MIB = (0) ? (0) : 64ULL;` = **`64 MiB`** (`n_min = 16,384` frames)
  - `DYN_KLEMME_KIB = (0) ? (0) : 10485760ULL;` = **`10 GiB`**
  - `DYN_ABSTAND_KIB = (262144) ? (262144) : 196608ULL;` = **`256 MiB`**
- **Variable & Unit (`SOURCE FACT`, `src/models/ppmd_page.h:75, 80-81`, `src/models/ppmd_page.cpp:109, 280, 296-305, 321-326`)**:
  - `Vorrat::dyn_rest` starts at `DYN_TAKT = 256`. Every call to `ppmd_page::dyn_tick()` executes `if (V.dyn_aus) return; if (--V.dyn_rest) return; V.dyn_rest = DYN_TAKT; dyn_pruefe();`.
  - Inside `dyn_pruefe()`, `V.dyn_uhr += DYN_TAKT;` advances the poll clock, and ONLY inside `else if (zw >= V.rahmen + stage)` (`ppmd_page.cpp:296-302`) does `V.dyn_halt_bytes += DYN_TAKT;` execute.
  - Therefore, **`V.dyn_halt_bytes` is denominated in `dyn_tick()` call counts (model-byte ticks, in quanta of `256`)**, NOT raw input bytes and NOT physical time.
- **Complete inventory of `dyn_tick()` call sites (`SOURCE FACT`, verified via codebase search)**:
  1. `ppmd_Model::ppmd_PrepareByte()` (`src/models/ppmd.cpp:1553-1554`): called once per `PPMD::ByteUpdate()` (`ppmd.cpp:1681`) AND inside the prewarm loop `DictcodeFutter()` (`ppmd.cpp:212`, invoked only from `MetaSchnitt()`, `ZeileSchnitt()`, or `PPMD::Waermen()`).
  2. `census_block::LiesSaetze()` (`src/readalike_prepr/censblock_seite.h:2366`): 1 tick per census record when reading the census line.
  3. `census_block::WerteAusZeile()` (`src/readalike_prepr/censblock_seite.h:2462`): 1 tick per census record when populating the value table.
  4. `ppmd_page::raum(bytes)` (`src/models/ppmd_page.cpp:340-347`): forces 1 poll (`V.dyn_rest = 1; dyn_tick();`) ONLY when `!V.dyn_aus && !hilfs && V.puffer` (used in `-e` right before `SEMCACHE` allocates its tables; **returns `0` immediately under `hilfs = 1`**).
- **Exact behavior in Stage 3 `R4` (`SOURCE FACT`, `src/runner.cpp:207-211, 230, 453, 926-929`)**:
  - `R4` compiles with `-DAUX_BUILD=1 -DNEURAL_HARNESS=1` and runs `-c` / `-d`, setting `ppmd_page::hilfs = 1` and `MetablockInert() == true`. Hence `PpmdWaermen()`, `CensusBlockByte()`, `MetaSchnitt` (`block_fertig == false`), and `ZeileSchnitt` (`zeile_fertig == false`) are all inactive, and `raum()` is a no-op. Consequently, in `R4`, `dyn_tick()` executes **exact 1:1 with `PPMD::ByteUpdate()` = transformed post-WRT/IP stream bytes (`post_ts`)**.

### Q2. Does `DYN_HALTE` measure total time, total model bytes, or continuous model bytes while `zw >= V.rahmen + stage`?

- **Continuous model-byte ticks while `zw >= V.rahmen + stage` holds (`SOURCE FACT`, `src/models/ppmd_page.cpp:293-305`)**:
  - If `eigen_kib > frei_kib || V.rahmen > obergrenze` (line `293`): immediate shrink `N_ziel = z; V.dyn_halt_bytes = 0; V.dyn_halt_min = ~0ULL;`.
  - Else if `zw >= V.rahmen + stage` (line `296`): `if (zw < V.dyn_halt_min) V.dyn_halt_min = zw; V.dyn_halt_bytes += DYN_TAKT;`; once `V.dyn_halt_bytes >= DYN_HALTE` (`line 299`), sets `N_ziel = V.dyn_halt_min;` and resets both `dyn_halt_bytes = 0` and `dyn_halt_min = ~0ULL`.
  - Else (`line 303-305`): **resets `V.dyn_halt_bytes = 0; V.dyn_halt_min = ~0ULL;` immediately** if free headroom dips below `V.rahmen + stage + reserve`.

### Q3. Under `AUX_BUILD=1` (`hilfs = 1`), when does `zw >= V.rahmen + stage` first become true, and how do `ber_kib` (`V.fehlgriff`) and `deckel - fremd_kib` interact?

- **Exact formulas (`SOURCE FACT`, `src/models/ppmd_page.cpp:234-263, 281-297`)**:
  - `rss_kib = res * 4ULL` (from `/proc/self/statm` field 2 resident pages).
  - `eigen_kib = ((V.rahmen + SPIEGEL) * SEITE) >> 10` (`4 * (V.rahmen + 2) KiB`).
  - `fremd_kib = (rss_kib > eigen_kib ? rss_kib - eigen_kib : 0) + V.dyn_vorab_kib`.
  - `deckel = DYN_KLEMME_KIB - DYN_ABSTAND_KIB = 10,485,760 - 262,144 = 10,223,616 KiB` (`9.750 GiB`).
  - `frei_kib = deckel > fremd_kib ? deckel - fremd_kib : 0`.
  - Under `hilfs = 1` (`lines 256-260`): `ber_kib = (V.fehlgriff * SEITE) >> 10 = 4 * V.fehlgriff KiB`; `if (frei_kib > ber_kib) frei_kib = ber_kib;`. Thus `effective frei_kib = min(max(0, 9.75 GiB - fremd_kib), 4 KiB * V.fehlgriff)`.
  - Converting to frame headroom (`SPIEGEL = 2`, `stage = 16,384` frames, `reserve = 8,192` frames, `obergrenze = 1,048,576` frames = `4,096 MiB`):
    - `n_raum = max(0, (frei_kib >> 2) - 2)`
    - `zw = floor(min(1,048,576, max(0, n_raum - 8,192)) / 16,384) * 16,384`
- **Startup & First Eligibility (`SOURCE FACT` + `INFERENCE`)**:
  - At startup, `V.rahmen = 262,144` frames (`1,024 MiB`), `eigen_kib = 1,048,584 KiB`. At **poll #1 (`dyn_tick` #256)**, `V.fehlgriff` is small (`<< 262,146`), so `ber_kib < eigen_kib` triggers `dyn_setze(16,384)` (`DYN_MIN_MIB = 64 MiB`, `RssShmem = 65,544 KiB`), setting `V.dyn_halt_bytes = 0`.
  - While `V.rahmen = 16,384` (`64 MiB`), `zw >= V.rahmen + stage` (`zw >= 32,768` frames = `128 MiB`) requires `n_raum >= 32,768 + 8,192 = 40,960` frames -> `(frei_kib >> 2) >= 40,962` -> **`frei_kib >= 163,848 KiB` (`160.008 MiB`)**.
  - On our WSL2 host running `R4`, `fremd_kib <= ~5,612 MiB` leaves `deckel - fremd_kib >= ~4,370 MiB >> 160 MiB`. Therefore **regrowth gating is strictly determined by `ber_kib`**: `V.dyn_halt_bytes` stays `0` until **`V.fehlgriff >= 40,962` page-in misses** (`nachladen()` at `ppmd_page.cpp:376`), let that model-byte offset be `M_arm`.
  - Notice `V.fehlgriff` counts *every* frame miss (hole zero-fills `einlesen()` + backing-file `pread`s, both dirty evictions and clean evictions). In `10 MB` `r4_10mb_comp1`, `ppm_page_disk_B` reached `95,055,872 B` (`23,207` unique dirty 4 KiB pages evicted to disk, `4.21 MiB -> 90.65 MiB` between `4 MB` and `10 MB`). Once `V.fehlgriff` crosses `40,962` at `M_arm`, `zw >= 32,768` becomes true and `V.dyn_halt_bytes` begins climbing by `+256` per `256` model bytes.

### Q4. Once `V.dyn_halt_bytes >= DYN_HALTE` fires, what is `N_ziel` / `V.dyn_halt_min`, and how fast does RSS climb?

- **Exact Regrowth Jump Semantics (`SOURCE FACT`, `ppmd_page.cpp:274-302`)**:
  - `N_ziel` is NOT limited to `+64 MiB` (`+stage`) per `DYN_HALTE`! Instead, `V.dyn_halt_min` tracks the **smallest `zw`** observed across the entire `8,388,608`-byte wait (`line 297`: `if (zw < V.dyn_halt_min) V.dyn_halt_min = zw;`), and upon `V.dyn_halt_bytes >= DYN_HALTE` sets `N_ziel = V.dyn_halt_min;` (`line 300`).
  - **Cycle 1 (`M_arm + 8,388,608` model bytes)**: Because `V.fehlgriff` is monotonically non-decreasing while `fremd_kib` only changes slowly (`~5.35 GiB`), `zw` at `M_arm` (when `V.fehlgriff` just crossed `40,962`) is typically `32,768` frames (`128 MiB`, `+64 MiB`), so Cycle 1 jumps `64 MiB -> 128 MiB` (`+64 MiB` RSS) — unless `ber_kib` jumped past a higher `64 MiB` step while `fremd_kib` had temporarily narrowed headroom.
  - **Cycle 2+ (or whenever `V.fehlgriff` has accumulated `>= ~1.06M` misses by wait start)**: Once `ber_kib >= deckel - fremd_kib`, `V.dyn_halt_min` at the start of the wait equals `floor((min(4096 MiB, deckel - fremd_kib - 32 MiB - 8 KiB)) / 64 MiB) * 64 MiB`. On `R4` (`fremd_kib ~5.35 GiB`), **`deckel - fremd_kib - 32 MiB ~ 4.37 GiB` exceeds `max_kib = 4,096 MiB`**, so **`N_ziel` can jump in a SINGLE `dyn_setze()` call straight up to `4,096 MiB` (`4.00 GiB`)**, immediately driving total `VmRSS` to **`~5.35 + 4.00 = ~9.35 GiB` (`memset(b, 0, neu_bytes)` at `ppmd_page.cpp:199` commits 100% of the new pool upfront!)**!

### Q5. Why does `DYN_KLEMME_KIB` (`10,485,760 KiB`) fail to protect our WSL2 host?

- **`SOURCE FACT` vs `INDEPENDENTLY VERIFIED` Host Constants**:
  - Upstream judge clamp (`ppmd_page.h:21-27`, `ppmd_page.cpp:241`): `DYN_KLEMME_KIB = 10,485,760 KiB` (`10.000 GiB`), `DYN_ABSTAND_KIB = 262,144 KiB` (`256 MiB`), `deckel = 10,223,616 KiB` (`9.750 GiB`). Built for a `16 GiB` judging VM (`c2d-highcpu-8`, `README.md:174`) under a `10 GiB` process-tree rule.
  - Our WSL2 host (`run_summary.json` `/proc/meminfo` & project safety bounds): `MemTotal = 10,182,296 KiB` (`9.711 GiB`, `9,943 MiB`), `SwapTotal = 3,145,728 KiB` (`3.000 GiB`), project hard process-RSS ceiling = **`8.000 GiB` (`8,388,608 KiB`)**, live abort guard = **`7.000 GiB` (`7,340,032 KiB`)**.
  - **Failure arithmetic**: `deckel (9.750 GiB) > WSL2 MemTotal (9.711 GiB)` and `deckel (9.750 GiB) = project_cap (8.000 GiB) + 1.750 GiB`. `dyn_pruefe()` treats up to `4.00 GiB` of `ppmd_page` regrowth as "safe," guaranteeing breach of the `7.00 GiB` abort gate, breach of the `8.00 GiB` ceiling, and kernel swap thrashing / Linux OOM killer termination on the `9.711 GiB` VM.

### Q6. What happens during `dyn_setze()`, and can pool resizing ever change model output or break encoder/decoder parity?

- **`SOURCE FACT` (`src/models/ppmd_page.cpp:157-208, 436-628`; `src/models/ppmd.cpp:10-11, 1553-1554`)**:
  - `dyn_setze(N_neu)` is invoked solely from `dyn_pruefe()` inside `ppmd_PrepareByte()` **strictly between model bytes**, when zero frame pointers (`xl_a`, `xl_w`, `V.letzter`, `V.letzter_w`) are live.
  - Execution steps (`ppmd_page.cpp:160-208`):
    1. Iterates `0..V.rahmen-1`; for every non-empty (`V.marke[i] != LEER`) dirty (`V.schmutz[i] != 0`) frame, calls `pwrite(V.fd, ...)` to `ppm.page`, sets bit in hole map `dat_setze(m)`, increments `V.rueckschreibung` and `V.dyn_umzug_bytes`.
    2. `munmap(V.puffer, alt_gesamt)`, resizes `V.mf` (`ftruncate(V.mf, N_neu * 4096)`), maps fresh `PROT_NONE` region + `MAP_FIXED` shared views for `[0..N_neu)` and `[N_neu..N_neu+2)` ring mirror.
    3. `realloc`s `V.marke` (all `LEER`) and `V.schmutz` (all `0`), eagerly zero-commits `memset(b, 0, N_neu * 4096)`, resets `V.letzte`/`V.letzte_w`, calls `zonen_rechne()` (recomputing Barrett `rez_setze` + exhaustive check across all heap pages in `rez_setze` `446-460`, calling `abort()` on any arithmetic mismatch).
  - **Mathematical Invariance**: Every access from `ppmd_Model` goes through canonical address `V.heap` translated via `xl_kern` into `(page_index -> frame)` over the exact backing state in `(V.fd, V.dat)`. Whether `V.rahmen` is `64 MiB`, `256 MiB`, or `4,096 MiB`, **`ppmd_Model::sqp[256]`, `trF[256]`, `trT[256]`, `TF1` priors, `BITLSTM` features, and encoder/decoder bitstreams are bit-for-bit identical** (`SOURCE FACT`, `ppmd_page.cpp:157-159, 552-553`). Encoder (`-c`) and decoder (`-d`) can even have completely different `V.rahmen` curves and still decode losslessly byte-for-byte.

### Q7. Startup `1 GiB` transient `puf` allocation (`ppmd.cpp:167-169`) and future `SEMCACHE` interaction

- **`SOURCE FACT` (`src/models/ppmd.cpp:167-169`, `src/models/ppmd_page.cpp:87-137`) + `INDEPENDENTLY VERIFIED` (`mem_timeline.csv`)**:
  - `StartSubAllocator()` passes a hardcoded `puf = 1024 * 1024 * 1024ULL` (`1,024 MiB`) to `ppmd_page::start()`, which `ftruncate`s `memfd("ppmd_page")` to `1 GiB` and executes `memset(V.puffer, 0, 1024 MiB)` (`ppmd_page.cpp:137`) BEFORE byte `0`!
  - In `r4_10mb_comp1/mem_timeline.csv`, `RssShmem_kB` rises cleanly to `1,048,584 KiB` (`1,024.008 MiB`) at `t = 2.11s` (`VmRSS = 1,497,016 KiB`, `RssAnon = 444,360 KiB`), then drops at `t = 3.20s` (byte 256 poll) to `0 -> 65,544 KiB`.
  - **Hazard for `R4` vs future `SEMCACHE` (`SOURCE FACT`)**: While `SEMCACHE=OFF`, startup `RssAnon` is only `~444 MiB` (`1.44 GiB` transient total `<< 5.41 GiB` final Peak RSS). However, if `SEMCACHE` (`~2.2 GiB`) is enabled while `hilfs=1`, `ppmd_page::raum()` (`ppmd_page.cpp:341`) returns `0` immediately (`if (V.dyn_aus || hilfs || !V.puffer) return 0;`), meaning `SEMCACHE` + `FXCM` startup touching + unshrunk `1 GiB` `puf` could transiently spike `RssAnon + RssShmem` by `+960 MiB` before byte 256! Clamping startup `puf` resolves this cleanly.

### Q8. `ppm.page` disk growth (`4 KiB -> 12 KiB -> 4.41 MB -> 95.1 MB`), page-cache & I/O pressure

- **`INDEPENDENTLY VERIFIED` Observed Scaling (`TASK012E4B`, `4C`, `4D`, `mem_timeline.csv`)**:
  - Sparse logical size `ppm_page_size_B` is always `14,680,064,000 B` (`14,000 MiB = 13.67 GiB`).
  - Actual allocated disk bytes (`ppm_page_disk_B`):
    - `100 KB` (`55,608` stream B): **`12,288 B`** (`0.01 MiB`)
    - `1 MB` (`599,778` stream B): **`12,288 B`** (`0.01 MiB`)
    - `4 MB` (`2,449,847` stream B): **`4,411,392 B`** (`4.21 MiB`)
    - `10 MB` (`6,240,586` stream B): **`95,055,872–95,096,832 B`** (`90.65–90.69 MiB`)
  - **`21.5x` disk jump for `2.55x` stream growth (`4 MB -> 10 MB`) (`INFERENCE`)**: At `1 MB`, PPMd's active heap easily fits in the `64 MiB` (`16,384`-frame) pool; between `4 MB` and `10 MB`, active allocated PPMd heap pages exceed `64 MiB`, causing continuous dirty evictions via `pwrite()` (`ppmd_page.cpp:358`) and `pread()` re-reads (`einlesen()`, `48`).
  - **Kernel Page Cache & Disk Limits (`SOURCE FACT` + `INFERENCE`)**: `open(..., O_RDWR|O_CREAT|O_TRUNC|O_NOATIME, 0600)` (`ppmd_page.cpp:79-80`) omits `O_DIRECT`. Evicted pages reside in Linux `buff/cache` (reclaimable under memory pressure, so not in process `VmRSS`, though dirty writeback and `pread`/`pwrite` syscall overhead scale strongly under heavy thrashing at `64 MiB`). Up to `13.67 GiB` free disk is required if PPMd fills its `14,000 MiB` virtual heap on `enwik9`.

### Q9. Quantitative relationship: raw input vs transformed stream vs model bytes vs `DYN_HALTE`

| Raw `enwik8` Prefix (B) | Post-WRT (`post_wrt` B) | Post-IP/TS (`post_ts` B = `PPMd` Model Bytes in `R4`) | Stream Ratio (`post_ts / raw`) | `% of DYN_HALTE (8,388,608)` | Margin Below `DYN_HALTE` (B) | Observed `R4` Peak RSS (`KiB` / `GiB`) | Observed `R4` `ppm.page` Disk (B) | Provenance |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `100,000` | `55,608` | `55,608` | `0.5561x` | `0.66%` | `8,332,998` | `4,384,332–4,388,720` (`4.18–4.19 GiB`) | `12,288` | `INDEPENDENTLY VERIFIED` (`012D1`, `012E4B`) |
| `1,000,000` | `599,778` | `599,778` | `0.5998x` | `7.15%` | `7,788,830` | `5,532,992–5,535,308` (`5.28 GiB`) | `12,288` | `INDEPENDENTLY VERIFIED` (`012D1`, `012E4B`) |
| `4,000,000` | `2,450,482` | `2,449,847` | `0.6125x` | `29.20%` | `5,938,761` | `5,624,784–5,626,104` (`5.365 GiB`) | `4,411,392` | `INDEPENDENTLY VERIFIED` (`012D1`, `012E4C`) |
| `10,000,000` | `6,242,255` | `6,240,586` | `0.6241x` | `74.39%` | `2,148,022` | `5,676,008–5,677,332` (`5.414 GiB`) | `95,055,872–95,096,832` | `INDEPENDENTLY VERIFIED` (`012D1`, `012E4D`) |
| `~13,442,020` *(projected)* | — | **`8,388,608`** (`DYN_HALTE`) | `~0.6241x` *(assumed)* | **`100.00%`** | **`0`** | *Regrowth starts if `M_arm=0`; safe limit `<8.0M`* | *Projected `>150 MiB`* | **`INFERENCE`** *(conservative lower bound)* |
| `1,000,000,000` (`enwik9`, `2.0` release `-e`) | — | `501,062,281` | `0.5011x` *(full `2.0` transforms incl. census)* | `59.73x` | N/A (`-59.7x`) | `9.77 GiB` *(full process tree on `16 GiB` host)* | Up to `14,000 MiB` | `PUBLISHED CLAIM` (`cmix-neif-2.0/README.md:56, 121`) |

- **Why `TASK012D1` used `< 8,000,000 B` transformed stream hard gate (`INFERENCE`)**: Since `M_arm` (exact byte where `V.fehlgriff >= 40,962`) is non-trivial to predict ahead of execution (`>= 0`), requiring `post_ts < 8,000,000 B` guarantees `V.dyn_halt_bytes < 8,388,608` with `> 388 KB` margin even in the worst theoretical case (`M_arm = 0`).
- **Why `>= ~14 MB` raw `enwik8` enters the hazard (`INFERENCE`)**: Above `~12.8–13.44 MB` raw (`~8.0–8.39 MB` post-WRT/IP without census), total stream length exceeds `DYN_HALTE`, so as soon as `M_arm + 8,388,608` is reached (empirically estimated `~14–20 MB` raw `enwik8`, **`HYPOTHESIS`** pending `V.fehlgriff` curve), unmodified `R4` will trigger `dyn_setze()` upward growth toward `4,096 MiB`.

### Q10. Other dynamic memory pools or input-scaling allocations in `R4` (`>= 10 MB`)

Audited across all active Stage 3 `R4` subsystems (`SOURCE FACT` via `TASK012D0` + `bit_head.cpp` + `tf1_z3.cpp`):
1. **`FXCMv1` (`~5,069 MiB` virtual lazy + `~54 MiB` eager + `137.78 MiB` `.bss`, `TASK012D0:88-92`)**: Fixed virtual arrays; lazy 4 KiB page commit grows asymptotically toward the fixed `~5.80–5.94 GiB` plateau (`+41 MiB` total observed from `4 MB` to `10 MB`). **`buffer` (`16 MiB` `.bss`)** wraps via `pos & 0xffffff` at `16 MiB` (`< +12 MiB` max leftover). **`HUGEPAGE_TICK`** (`huge_pages.h:98`) promotes `>= 87.5%`-dense 2 MiB blocks via `MADV_COLLAPSE` at powers of 2 up to `8 MiB` and every `16 MiB` (`<= +12.5%` pad on already near-full blocks).
2. **`Predictor` Mixers `arena::Bump` (`mixer_0_`, `TASK012D0:96`)**: Capped at `limit = 10,000` contexts per mixer (`<= ~448 MiB` ceiling, already mostly populated by `10 MB` where Peak RSS is `5,676 MiB` vs `5,624 MiB` at `4 MB`).
3. **`TF1` + `FastWeights` (`~56–60 MiB`, `TASK012D0:97-98`)**: Strictly `O(1)` (`ATTN_WIN = 2048` cyclic KV ring, `KdaState`, `fw_dW = 3.00 MiB`).
4. **`BITLSTM` (`bit_head.cpp`, `bit_head_weights.h`)**: `kBlobW = 49,158 B` static `.rodata` + 32-cell vectors/rings (`< 100 KiB`), strictly `O(1)` (`Peak RSS R4 5.414 GiB` vs `R2 5.413 GiB`).
5. **`IP` Pack/Unpack (`ip_pack.h`)**: `~2 * temp_bytes` (`~12.5 MiB` at `10 MB`, `~125 MiB` at `100 MB`), **strictly disjoint lifetime** (freed before `Predictor` construction in `-c`, and after `Predictor` destruction in `-d`).
6. **Inert / Compiled-Out Pools in `R4`**: `SEMCACHE` (`~2.2 GiB`), `tf_z3::MentionIndex` (`mremap`, `~16 MiB`), `alias_prompt`, `tf_gate` (`kZoneNone`), and `metablock`/`census_block` are **all disabled in `R4`** (`0 B` RSS).

**Conclusion on Q10**: **`ppmd_page` (`DYN_HALTE` regrowth toward `DYN_KLEMME_KIB = 10 GiB`) is the ONLY unbounded memory hazard separating `R4` at `10 MB` (`5.41 GiB`) from safe `15 MB–100 MB` execution on our WSL2 host.**

---

## 4. Work Package A Verdict

**Verdict: `B — CONDITIONAL GO`**
- **Unmodified `cmix-neif 2.0` / `R4` above `8,000,000` transformed stream bytes (`~12.8–13.4+ MB` raw `enwik8`)**: **`NO-GO`** (unsafe `DYN_HALTE` regrowth toward `9.75 GiB` `deckel`, guaranteed breach of `7.00`/`8.00 GiB` ceilings and OOM risk on `9.711 GiB` WSL2).
- **With a safe-clamp patch (Option 3 or Option 2 in [`TASK012E4E_PPMD_SAFE_CLAMP_DESIGN_OPTIONS.md`](file:///e:/compress/competitive_architecture_research/TASK012E4E_PPMD_SAFE_CLAMP_DESIGN_OPTIONS.md))**: **`GO`** for bounded-memory execution up to `20–100 MB`+ (respecting free disk space for `ppm.page` up to `14,000 MiB` sparse maximum and runtime budget).
