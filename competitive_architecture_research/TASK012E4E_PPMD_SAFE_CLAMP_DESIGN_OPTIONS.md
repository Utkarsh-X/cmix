# TASK012E4E — PPMd SAFE-CLAMP DESIGN OPTIONS & EVALUATION

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task Order:** `TASK012E4E` (Work Package A)  
**Companion Audit:** [`TASK012E4E_PPMD_DYN_HALTE_BOUNDARY_AUDIT.md`](file:///e:/compress/competitive_architecture_research/TASK012E4E_PPMD_DYN_HALTE_BOUNDARY_AUDIT.md)  
**Execution Mode:** Read-only design evaluation (zero source files edited, zero builds)

---

## 1. Design Constraints & Target Environment

Derived from [`TASK012E4E_PPMD_DYN_HALTE_BOUNDARY_AUDIT.md`](file:///e:/compress/competitive_architecture_research/TASK012E4E_PPMD_DYN_HALTE_BOUNDARY_AUDIT.md) (`SOURCE FACT` & `INDEPENDENTLY VERIFIED`):
- **WSL2 Host Memory**: `MemTotal = 10,182,296 KiB` (`9.711 GiB`), `SwapTotal = 3,145,728 KiB` (`3.000 GiB`).
- **Project Safety Limits**: Process `VmRSS` hard ceiling **`8.00 GiB` (`8,388,608 KiB`)**, live abort guard **`7.00 GiB` (`7,340,032 KiB`)**, `0` swaps target.
- **Measured Non-PPMd Steady Footprint (`R4` `10 MB`)**: `~5,610,464 KiB` (`5.351 GiB` `RssAnon + RssFile`), theoretically bounded near `~5.80–5.94 GiB` (`TASK012D0` saturation estimate including remaining lazy `FXCMv1` / `mixer_0_` pages and `2 MiB` THP collapse padding).
- **Zero-Entropy-Change Property (`SOURCE FACT`, `ppmd.cpp:10-11`, `ppmd_page.cpp:157-159`)**: Modifying `ppmd_page` pool sizing constants (`DYN_KLEMME_KIB`, `max_kib`, `DYN_MIN_MIB`, startup `puf`) **never alters any `ppmd_Model` state, `TF1`/`BITLSTM` input, or archive bit** — only resident cache RAM vs `"ppm.page"` disk I/O latency.
- **Isolation Requirement**: Any modification must guard behind `-DNEURAL_HARNESS=1` (or an explicit `-DPPMD_*` harness macro) so upstream release builds (`cmix` / `comp9` with `NEURAL_HARNESS=0`) remain behaviorally untouched if ever built in another workspace, while `/root/cmix-neif-2.0-src/` (`35d1957...`) stays strictly unmodified.

---

## 2. Candidate Safe-Clamp Options

### Option 0 — Unmodified Baseline *(Reference Only — Unsafe `> 8M` model bytes)*
- Constants: `DYN_KLEMME_KIB = 10,485,760 KiB` (`10 GiB`), `DYN_ABSTAND_KIB = 262,144 KiB` (`256 MiB`), `max_kib = 4,194,304 KiB` (`4,096 MiB`), `DYN_HALTE = 8,388,608`, `DYN_MIN_MIB = 64 MiB`, `puf = 1,024 MiB`.
- Behavior: Above `M_arm + 8,388,608` model bytes, jumps in `64 MiB` multiples toward `4,096 MiB`, reaching `~9.4+ GiB` RSS -> OOM / swap.

### Option 1 — Host-Matched `DYN_KLEMME_KIB` Clamp Only
- Change (`ppmd_page.h:21-22`): Guard `DYN_KLEMME_KIB` with `#ifndef NEURAL_PPMD_KLEMME_KIB`: set **`6,815,744 KiB` (`6.50 GiB`)** (giving `deckel = 6.25 GiB`) or **`6,553,600 KiB` (`6.25 GiB`)** (`deckel = 6.00 GiB`) under `R4`/harness builds.
- Behavior: Pool shrinks to `64 MiB` at byte `256`. After `DYN_HALTE`, pool is allowed to grow up to `deckel - fremd_kib` (e.g., `~512–896 MiB` at `5.35 GiB` `fremd_kib`, automatically shrinking back in `64 MiB` steps if `FXCM` later claims lazy pages toward `5.8 GiB`).
- Weakness: Still executes initial `1,024 MiB` `memset` (`ppmd.cpp:167-169`, `ppmd_page.cpp:137`) before byte `256` AND performs `dyn_setze()` resize cycles (`memset` bursts) when crossing `DYN_HALTE`. Also relies on `/proc/self/statm` (`dyn_aus` fallback: if `statm` ever fails, pool freezes at whatever `V.rahmen` currently is).

### Option 2 — Fixed `64 MiB` Hard Pool (`PPMD_MAX_MIB = 64` + `puf = 64 MiB`)
- Change (`ppmd_page.cpp:261`, `ppmd.cpp:167-169`): Parameterize `max_kib` via `NEURAL_PPMD_MAX_MIB` (set to `64 MiB`) and initial `puf` via `NEURAL_PPMD_START_MIB` (`64 MiB`) under `#if NEURAL_HARNESS`.
- Behavior: Allocates `64 MiB` (`65,544 KiB` `RssShmem`) from byte `0` (`StartSubAllocator`), equals `n_min = 64 MiB` (`V.rahmen == obergrenze == n_min`), so **`dyn_setze()` NEVER executes (`dyn_wechsel = 0`)** for the entire compression/decompression run regardless of length (`100 KB` through `1 GB`)! Even if `/proc/self/statm` failed, RSS cannot grow by a single frame.
- Tradeoff: `PPMd` stays permanently at `64 MiB` cache (`95.1 MB` disk spill already observed at `10 MB`; larger `20–100 MB` runs incur maximum `pwrite`/`pread` syscall overhead vs a `256–512 MiB` cache).

### Option 3 — Dual Host-Safe Clamp + Bounded Startup (`DYN_KLEMME_KIB = 6.50 GiB`, `MAX = 256 MiB`, `puf = 64 MiB`) *(Recommended)*
- Change (`ppmd_page.h:21`, `ppmd_page.cpp:261`, `ppmd.cpp:167-169`): Under `#if NEURAL_HARNESS`, allow compile-time overrides:
  1. `NEURAL_PPMD_START_MIB = 64` (`puf = 64 MiB` — eliminates transient `1,024 MiB` spike at startup, protecting future `SEMCACHE` experiments!),
  2. `NEURAL_PPMD_MAX_MIB = 256` (`max_kib = 262,144 KiB` — absolute `ppmd_page` cap of `256 MiB` + `8 KiB` mirror, even in edge cases),
  3. `NEURAL_PPMD_KLEMME_KIB = 6,815,744` (`6.50 GiB`, so `deckel = 6.25 GiB` — if `fremd_kib` later reaches `6.19 GiB` e.g. with `SEMCACHE` scaled up, `ppmd_page` automatically shrinks back to `64 MiB`!).
- Behavior: Keeps `100 KB–10 MB` identical after byte `256` (`64 MiB`, drops `t=0..3s` `1 GiB` startup blip), then on `>= 15 MB` runs allows `ppmd_page` to expand conservatively up to `256 MiB` (`4x` larger hot working set than Option 2, substantially cutting `ppm.page` thrashing!), while strictly capping total Peak RSS at **`min(fremd_kib + 256 MiB, 6.25 GiB) <= ~6.25 GiB`** (`> 0.75 GiB` below `7.00 GiB` abort, `> 1.75 GiB` below `8.00 GiB` ceiling).

### Option 4 — Suppress Regrowth via `DYN_HALTE = ~0ULL` Only
- Change (`ppmd_page.h:14`): Set `DYN_HALTE = (~0ULL) / 2` under harness flag.
- Behavior: Shrinks from `1,024 MiB` to `64 MiB` at byte `256` (`hilfs = 1`) and never grows back (`V.dyn_halt_bytes` can never reach `DYN_HALTE`).
- Weakness: **Does NOT protect `-e` (`hilfs = 0`, starts at `1,024 MiB` and stays at `1,024 MiB`), does NOT eliminate the `1,024 MiB` startup `memset`, and breaks if `start()` fails `statm` open.** Strictly inferior to Option 2.

---

## 3. Comparative Evaluation Against All 9 Mandatory Criteria

| Evaluation Criterion | Option 0 *(Baseline)* | Option 1 *(`KLEMME` only)* | Option 2 *(Fixed `64 MiB`)* | Option 3 *(Dual `6.50 GiB` + `256 MiB` + `64 MiB` start — Recommended)* | Option 4 *(`DYN_HALTE = inf` only)* |
|---|---|---|---|---|---|
| **1. Peak RSS bound under `20MB` / `100MB` / `enwik9`** | `~9.4+ GiB` (**BREACH** past `DYN_HALTE`) | `<= ~6.25 GiB` (after shrink) | **`~5.86–6.00 GiB`** (no `1 GiB` blip, `+0.06 GiB` over `FXCM`) | **`<= ~6.25 GiB`** (`FXCM ~5.8 + 0.25 <= 6.05 GiB`, shrunk if `fremd` rises) | `~5.86–6.00 GiB` *iff `hilfs=1`* (`~6.8+` if `hilfs=0`) |
| **2. Transient startup allocation (`t < 3.2 s`)** | `1,024 MiB` (`memset`) | `1,024 MiB` (`memset`) | **`64 MiB`** (`-960 MiB` saved) | **`64 MiB`** (`-960 MiB` saved) | `1,024 MiB` (`memset`) |
| **3. `ppm.page` disk growth & syscall overhead (`20–100 MB`)** | Lowest once grown, *unusable on 9.7 GiB host* | Moderate (`up to ~900 MiB` pool) | Highest (`64 MiB` cache; `95 MB` spill at `10 MB`) | **Balanced** (`4x` larger cache `256 MiB` past `DYN_HALTE` cuts thrashing) | Highest (`64 MiB` cache) |
| **4. Bit-for-bit archive / model invariance (`R4` `100KB–10MB` & larger)** | Reference | **Bit-exact** (`100%` invariant) | **Bit-exact** (`100%` invariant) | **Bit-exact** (`100%` invariant) | **Bit-exact** (`100%` invariant) |
| **5. Determinism (`-c` repeat 1 vs 2) & `-d` roundtrip** | Exact while under OOM; **crashes OOM above `~14 MB`** | Exact (`statm` timing jitter affects `N_ziel` only, never output) | **Strongest** (`V.rahmen` invariant, `0` resizes, zero `/proc/self/statm` sensitivity) | **Exact** (`statm`-independent past `256 MiB` ceiling) | Exact while `hilfs=1` & `statm` OK |
| **6. Compatibility with future `SEMCACHE` / `Z3` / `Prompt`** | **Fails** (`hilfs=1` + `1 GiB` startup blocks `SEMCACHE` `2.2 GiB`) | Partial (`1 GiB` startup spike remains dangerous) | **High** (`64 MiB` start frees `960 MiB` for `SEMCACHE`) | **Highest** (`64 MiB` start + `256 MiB` cap + `6.25 GiB` auto-shrink under `SEMCACHE`) | **Poor** (`1 GiB` startup spike remains) |
| **7. Protection against `/proc/self/statm` failure or `-e` mode (`hilfs=0`)** | None (`-e` keeps `1,024 -> 4,096 MiB`) | Fails if `statm` unreadable (`-e` freezes at `1,024 MiB`!) | **Complete** (bound holds even with `hilfs=0` & `dyn_aus=1`) | **Complete** (`<= 256 MiB` even if `hilfs=0` & `dyn_aus=1`; `64 MiB` start) | Fails on `-e` (`hilfs=0`) & `statm` error |
| **8. Patch footprint & upstream `PGO` / surgical cleanliness** | `0` lines | ~4 lines (`ppmd_page.h`) | ~8 lines (`ppmd_page.cpp`, `ppmd.cpp`) — **zero `dyn_setze` cold paths run** | ~12 lines (`ppmd_page.h`, `ppmd_page.cpp`, `ppmd.cpp`), additive `#ifndef` macros | ~3 lines (`ppmd_page.h`) |
| **9. Reversibility & upstream build neutrality (`NEURAL_HARNESS=0`)** | N/A | **100%** (compile-time `#if` macro only) | **100%** (compile-time `#if` macro only) | **100%** (`NEURAL_HARNESS=0` keeps exact upstream constants) | **100%** (macro-guarded) |

---

## 4. Recommended Path Forward (Work Package A Final Engineering Decision)

- **Recommended Design**: **Option 3 (Dual Clamp + `64 MiB` Startup)** for general `15 MB–100 MB+` research (or **Option 2 (`Fixed 64 MiB`)** when strict zero-resize reproducibility / maximum RSS margin under a scaled `SEMCACHE` test is desired). Note that both Option 2 and Option 3 preserve **bit-for-bit identical output** to existing `R4` (`100 KB`, `1 MB`, `4 MB`, `10 MB`) — verifying that an Option 3 or Option 2 rebuild reproduces exact `1,199,838 B` (`SHA-256 = a0f5486a...32c453`) on `enwik8_10mb.dat` serves as an immediate zero-ambiguity neutrality gate before scaling to `20 MB+`.
- **Expected Ceiling Under Option 3 on WSL2**: Even at `100 MB`+ (`FXCM` lazy saturation `<= ~5.94 GiB` + `ppmd_page <= 256 MiB`), Peak RSS remains bounded below **`6.20–6.25 GiB`** (`> 0.75 GiB` below `7.00 GiB` abort guard, `> 1.75 GiB` below `8.00 GiB` limit, `0` swaps).
- **Mandatory Pre-Execution Checks (Not Executed Here)**: When authorized to implement Option 3 in a new cloned workspace, verify: (1) free disk >= `2×` expected `ppm.page` spill (`<= 14 GiB`), (2) `cmp -s` / SHA-256 identity against `R4` `10 MB` (`a0f5486a...`), and (3) `RssShmem <= 262,152 KiB` on a `>= 15 MB` prefix crossing `DYN_HALTE`.
