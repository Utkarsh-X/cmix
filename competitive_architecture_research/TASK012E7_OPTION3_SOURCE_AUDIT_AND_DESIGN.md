# TASK012E7 — Option 3 PPMd Bounded-Growth Source Audit and Design

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK012E7` (Phase B)  
**Worktree / Branch:** `E:\compress-neif2-task012-history` (`research/neif2-task012-history`)  
**Pinned Upstream Base:** `/root/cmix-neif-2.0-src/` (`35d1957a5074db802fc134126afc77b76d931761`)  

---

## 1. Proposed Option 3 Configuration (Under `#if defined(NEURAL_HARNESS) && NEURAL_HARNESS`)

| Parameter | Upstream (`35d1957a`) | Option 2 (`ppmd_fixed64.patch`) | Proposed Option 3 | Source Location |
|---|---:|---:|---:|---|
| Initial PPMd pool (`puf`) | `1,024 MiB` (`1 GiB`) | `64 MiB` | **`64 MiB`** | `src/models/ppmd.cpp:167-170` |
| Maximum PPMd pool (`max_kib`) | `4,096 MiB` (`4 GiB`) | `64 MiB` | **`256 MiB`** (`262,144 KiB`) | `src/models/ppmd_page.cpp:261` |
| `DYN_KLEMME_KIB` | `10,485,760 KiB` (`10 GiB`) | `10,485,760 KiB` | **`6,815,744 KiB`** (`6.50 GiB`) | `src/models/ppmd_page.h:21-22` |
| `DYN_ABSTAND_KIB` | `262,144 KiB` (`256 MiB`) | `262,144 KiB` | **`262,144 KiB`** (`256 MiB`) | `src/models/ppmd_page.h:26-27` |
| Nominal `deckel` (`KLEMME - ABSTAND`) | `9.75 GiB` | `9.75 GiB` | **`6.25 GiB`** (`6,553,600 KiB`) | `src/models/ppmd_page.cpp:241` |
| `DYN_MIN_MIB` / `DYN_STUFE_MIB` | `64 MiB` / `64 MiB` | `64 MiB` / `64 MiB` | `64 MiB` / `64 MiB` | `src/models/ppmd_page.h:12-13,32-33` |
| `DYN_RESERVE_MIB` / `DYN_HALTE` | `32 MiB` / `8 MiB` (`8,388,608` B) | `32 MiB` / `8 MiB` | `32 MiB` / `8 MiB` | `src/models/ppmd_page.h:14-15,19` |

All values outside `NEURAL_HARNESS` remain **100% unchanged** from upstream `35d1957a`.

---

## 2. Source-Level Control Flow & Eligibility Conditions

1. **Initialization (`src/models/ppmd.cpp:163-177`, `src/models/ppmd_page.cpp:50-155`):**
   - `StartSubAllocator(SASize)` calls `ppmd_page::start(t, puf, "ppm.page")` with canonical heap `t = 14,000 MiB` (`14,680,064,000` B) and initial shared-memory `memfd` pool `puf = 64 MiB` (`16,384` 4 KiB frames + `2` mirror frames = `65,544 KiB` `RssShmem`).
   - `InitSubAllocator()` (`ppmd.cpp:180-188`) invokes `ppmd_page::zonen_setze(...)` to partition text and unit ring zones.
   - `runner.cpp:929` sets `ppmd_page::hilfs = 1` in `-c`/`-d` helper mode.

2. **Polling (`dyn_tick()` -> `dyn_pruefe()`, `ppmd_page.cpp:225-326`):**
   - `dyn_tick()` is called once per model byte; every `DYN_TAKT = 256` model bytes it calls `dyn_pruefe()`.
   - `dyn_pruefe()` reads `/proc/self/statm` (`res * 4` KiB = `rss_kib`), computes `eigen_kib = ((V.rahmen + SPIEGEL) * SEITE) >> 10`, and derives `fremd_kib = (rss_kib > eigen_kib ? rss_kib - eigen_kib : 0) + V.dyn_vorab_kib`.
   - `frei_kib = deckel > fremd_kib ? deckel - fremd_kib : 0`.

3. **Helper Cap (`hilfs == 1`, `ppmd_page.cpp:256-260`):**
   - Because `hilfs == 1` in `-c`/`-d` mode, `frei_kib` is clamped by `ber_kib = (V.fehlgriff * SEITE) >> 10`.
   - Therefore, growth from `64 MiB` (`16,384` frames) to `128 MiB` (`32,768` frames) requires **both**:
     1. **Memory headroom:** `frei_kib` allows `zw >= V.rahmen + stage` (`32,768` frames) plus `reserve` (`8,192` frames = `32 MiB`) -> `n_raum >= 40,960` frames (`160 MiB` + `2` mirror frames = `160 MiB + 8 KiB`), meaning `fremd_kib <= 6.25 GiB - 160 MiB ≈ 6.09 GiB`; **and**
     2. **Miss-count eligibility:** `V.fehlgriff >= 40,962` cumulative page misses (`ber_kib >= 163,848 KiB`); **and**
     3. **Hold-time stability (`lines 296-302`):** Conditions (1) and (2) must hold continuously for `DYN_HALTE = 8,388,608` model bytes (`V.dyn_halt_bytes >= DYN_HALTE`), without any intervening shrink or eligibility dip.
   - Note that crossing `8,388,608` model bytes alone does **not** guarantee an immediate resize if `V.fehlgriff < 40,962` early in the stream — `V.dyn_halt_bytes` only begins accumulating *after* `zw >= V.rahmen + stage` (i.e., after `V.fehlgriff >= 40,962`).

---

## 3. Ceiling Calculations & Overshoot Edge Case

- Nominal effective ceiling: `deckel = DYN_KLEMME_KIB - DYN_ABSTAND_KIB = 6,815,744 - 262,144 = 6,553,600 KiB` (`6.25 GiB`).
- **Known Overshoot Edge Case (`ppmd_page.cpp:288-295`):**
  - `z = n_max / stage * stage; if (z < n_min) z = n_min;` where `n_min = 64 MiB` (`16,384` frames).
  - If external memory `fremd_kib` rises above `deckel - 64 MiB` (`6,488,064 KiB = 6.1875 GiB`), `n_max` drops below `64 MiB`, and `z` floors at `n_min = 64 MiB`. Total process RSS (`fremd_kib + 65,544 KiB`) will therefore exceed the nominal `6.25 GiB` `deckel` target.
  - **Safety Margin:** In `R4`, `fremd_kib` at 10 MB is `~5.35 GiB` (`5,611,840 KiB`), leaving `~876 MiB` below `6.1875 GiB` and `~1.59 GiB` below the hard `7.00 GiB` (`7,340,032 KiB`) monitor abort threshold. The `7.00 GiB` monitor abort gate remains the authoritative safety boundary.

---

## 4. Resizing, Dirty-Frame Writeback, Paging & Archive Invariance

- `dyn_setze(N_neu)` (`ppmd_page.cpp:160-208`):
  1. Iterates `i = 0 .. V.rahmen - 1`: skips `V.marke[i] == LEER` and clean frames (`V.schmutz[i] == 0`, incrementing `V.gespart`), and writes back every dirty frame via `pwrite(V.fd, V.puffer + (i << 12), 4096, m << 12)`, setting `dat_setze(m)` in the hole map.
  2. `munmap`s old `V.puffer`, `ftruncate(V.mf, N_neu * 4096)`, `mmap`s new `V.puffer` (`N_neu * 4096 + 2 * 4096` mirror), `realloc`s `V.marke` (all `LEER`) and `V.schmutz` (all `0`), `memset`s `V.puffer` to `0` (up-front RSS population), calls `zonen_rechne()` (recomputing `rez_setze(N_neu)` reciprocal division for arbitrary `64 MiB`-stepped sizes `64, 128, 192, 256 MiB`), and invalidates `V.letzte` / `V.letzte_w`.
- **Archive Invariance:** All canonical `14,000 MiB` heap bytes live in `V.fd` (`ppm.page`) + `V.dat` hole map; `V.puffer` is strictly a write-back cache. `ppmd_Model` arithmetic, state transitions, and coded probabilities do not depend on `V.rahmen`.
- **Interaction with Other Models (`raum()`):** In `src/predictor.cpp:826`, `ppmd_page::raum(sum)` is called for `SEMCACHE`; under `hilfs == 1` (`ppmd_page.cpp:341`), `raum()` returns `0` immediately (and `SEMCACHE` is OFF in `R4`).

---

## 5. Isolated Instrumentation Design (Phase C)

To observe every `dyn_setze()` transition without altering coder-facing output or `NEURAL_HARNESS=0` behavior:
- Gate optional stderr telemetry behind `#if defined(NEURAL_HARNESS) && NEURAL_HARNESS` and an environment variable `CMIX_PPMD_PAGE_TRACE=1` (default `0` = silent, zero overhead/output).
- When enabled, log at `start()`, each `dyn_setze()` (`dyn_uhr`, `fehlgriff`, `vorher_frames`, `neu_frames`, `fremd_kib`, `eigen_kib`, `rueckschreibung`), and `schluss()` (`dyn_wechsel`, `dyn_wachs`, `dyn_schrumpf`, `dyn_pendel`, `dyn_max_rahmen`, `dyn_min_rahmen`).
- Note: `launch_012e5c_10mb.py` already captures `stderr.txt` and `RssShmem` in `telemetry.csv` at ~0.5 s cadence.

---

## 6. Unresolved Questions to Verify in Phases D & E

1. **Phase D (Unit/Harness Test):** Does real `dyn_setze()` preserve exact 4 KiB page contents, dirty-frame writebacks, mirror-wrap accesses, and `ppmd_Model` state across `64 -> 128 -> 192 -> 256 MiB` transitions and the overshoot floor (`n_min = 64 MiB`)?
2. **Phase E1 (10 MB Compatibility):** Does `cmix_neural_r4` (Option 3) produce the exact `1,199,838 B` archive (`a0f5486a...`) at 10 MB?
3. **Phase E2 (16 MB Boundary):** At `16,000,000` raw bytes (`~10.0 MB` WRT+IP model bytes), does `V.fehlgriff >= 40,962` occur early enough for `V.dyn_halt_bytes >= 8,388,608` to trigger `dyn_setze(32768)` (`64 -> 128 MiB`) before EOF?
