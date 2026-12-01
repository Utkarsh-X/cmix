# TASK012E4A — SEMCACHE FEATURE-ONLY FEASIBILITY ANALYSIS

**Scope:** Structural, behavioral, and memory feasibility of populating BITLSTM's four SEMCACHE input columns (`x[33..36]` via `SemAppend()`) while suppressing all direct SEMCACHE predictor/coder corrections.  
**Authorization Status:** Strictly read-only inspection (`SEMCACHE` NOT activated).

---

## 1. Relevant Source Functions and State

| File | Function / Struct | Line Range | Role in Full SEMCACHE |
|---|---|---|---|
| `src/semantic_cache.h` | `semantic_cache::State` | 106–215 | Stores `SemTable` pointers (`key`, `val`, `slot`, `epos`, `hist`), projections (`proj`, `hyp`, `skp`), running key mean (`kmu`, `kmuf`), candidate buffers, follower arrays, `nn/nbyte/nw/wsum/cls/agr/rok/rx/rc/b_smax/b_x0`, end-stage tables (`u4w/u4g`, `u5w/u5g`, `u6w/u6g`, `ufw/ufg`), and `ux/ufresh/uact`. |
| `src/semantic_cache.h` | `cache_hit::State` (`treff_`) | 236–255 | Top-1 path state (`a1`, `mbyte`, `mlen`, `pa`, `fa`, `t1`, `w[16]`, `g2[16]`). |
| `src/predictor.cpp` | `Predictor::SemInit()` | 802–856 | Allocates 5 huge-page mmap tables (`SemTable`), optionally `memset`s via `ppmd_page::raum(sum)`, generates `proj`/`hyp`/`skp` via `SemRng(0x5EC0CAC4E2ULL)`, initializes `u4w/u5w/u6w/ufw` and `l10`. |
| `src/predictor.cpp` | `Predictor::SemByteStart(int strom_pb)` | 858–1234 | Calls `TreffByteStart`, lazy-inits `SemInit()`, commits pending previous-byte key (`s.pend`), updates `spos` & `hist`, checks `manager_.tf1_gate_ctx1 == 0 && tf1_slot_->KtxLive()`, computes LSH + cosine re-rank (`kPre=128 -> kK=32`), updates followers (`kG=4`), sets `s.b_smax`, `s.agr`, and calls `SemUtByte(topb)`. |
| `src/predictor.cpp` | `Predictor::SemUtByte(int topb)` | 1239–1296 | Builds grouped byte weights `s.gb`, `s.gix`, `s.gm[0..6]` and end-stage age/match features. |
| `src/predictor.cpp` | `Predictor::SemPredBit()` | 1416–1462 | Runs at top of `Predictor::Predict()` (`line 459`): sums groups matching bit prefix `ctx` to compute `s.rok`, `s.rx`, `s.rc`, sets `s.ux = s.rx` when `s.uact` is active, prefetches end-stage rows. |
| `src/predictor.cpp` | `Predictor::SemSetInput()` / `SemSetStage1()` | 1466–1473 | **Feeds `s.ux` into `layers_[0]` (all `mixer_0_`) and `layers_[1]` (`mixer_1_[0]`). Currently UNGUARDED by `#if NEURAL_HARNESS`!** |
| `src/predictor.cpp` | `Predictor::SemAppend()` | 1608–1626 (upst.) | Copies `35`-col row and appends `4` SEMCACHE features (`s.rok ? {rx, rc, b_smax, agr?1:-1} : {0,0,0,0}`). Currently unguarded (`SemSetStage1` unaffected, outputs `0.0f` when `s.rok==0`). |
| `src/predictor.cpp` | `SemCorrect()`, `SemLearn()`, `SemUtCorrect()`, `SemUtLearn()`, `TreffCorrect()`, `TreffLearn()` | 1308–1409, 1556–1604 | Direct probability correction behind `floor_stage::Stage::P32`. Gated off in Stage 2/3 by `#if NEURAL_HARNESS`. |
| `src/runner.cpp` | `Compress` / `Decompress` `SemByteStart(sem_pb)` | 617, 692 (Stage 3) | Drives SEMCACHE byte-level updates identically on compression and decompression. |
| `src/tf1/opt/model_opt.cpp` & `tf1_engine.cpp` | `sc_l2_stage`, `sc_key`, `LastKey()` | `model_opt.cpp:436, 831, 1196`; `tf1_engine.cpp:763` | Stages last MLP residual (`192` floats) as `SemByteStart` key input (`tf1_engine_->LastKey()`). Always active in `R2`/`R3`. |

---

## 2. Feature-Generation vs Prediction-Correction Dependencies

- **What generates the 4 `SemAppend` features (`x[33..36]`):**
  - `s.rx`, `s.rc`, `s.rok` are computed per coded bit inside `Predictor::SemPredBit()` from `s.nn`, `s.ngr`, `s.gb`, `s.gm[i][0]`, and `s.wsum`.
  - `s.b_smax` and `s.agr` are computed per stream byte inside `Predictor::SemByteStart()`, which also populates `s.nn`, `s.wsum`, `s.nbyte`, `s.nw` and calls `TreffByteStart()` (`t1 = treff_.a1`) + `SemUtByte()` (which populates `s.gb`, `s.gix`, `s.gm`).
- **Critical Leakage Coupling Discovered (`SemSetInput` / `SemSetStage1`):**
  - `SemPredBit()` (`predictor.cpp:1449`) assigns `s.ux = s.rx;` when `s.uact` is set!
  - `Predictor::Predict()` (`lines 587, 619` in Stage 2/3) calls **`SemSetInput()` and `SemSetStage1()` WITHOUT `#if NEURAL_HARNESS` guards**!
  - Consequently, simply removing `#if NEURAL_HARNESS` from `SemByteStart()` and `SemPredBit()` while keeping `SemCorrect()`/`SemLearn()` disabled would **STILL leak `s.ux` into `layers_[0]` (`20` Layer-0 mixers) and `layers_[1]` (`mixer_1_[0]`), mutating `R2` `base_p` predictions and invalidating any isolated `BITLSTM`-only ablation!**

---

## 3. Minimal Safe Feature-Only Activation Boundary (If Ever Authorized)

To populate `x[33..36]` cleanly without affecting `base_p` (`R2`) or coder correction (`SemCorrect`):
1. Keep `SemCorrect()` and `SemLearn()` disabled (early return / no-op).
2. Gate `SemSetInput()` (force neutral `0.0f` input instead of `(float)sem_.ux`, and `SemSetStage1()` receives neutral stretched `0.0f`, or leave `s.ux = 0.0` forced inside `SemPredBit()`).
3. Enable `SemByteStart()` (`SemInit()`, `TreffByteStart()`, LSH search/insert, `SemUtByte()`) and `SemPredBit()` (skipping `s.ux = s.rx` assignment so `layers_[0]`/`layers_[1]` still receive `0.0f`).
4. Preserve `runner.cpp`'s `p->SemByteStart(sem_pb)` calls (`lines 617, 692`) and `LastKey()` (`tf1_engine.cpp:763`) unchanged.
5. Article-boundary note: `SemByteStart()` / `begin_article()` has no cross-article reset in upstream SEMCACHE (`kGap = 1024` bytes prevents stale self-matches across `<1KB` gaps while allowing cross-article semantic retrieval).

---

## 4. Exact Memory Allocation Breakdown & RSS Safety Assessment

From `src/semantic_cache.h:51-58, 76, 83-86, 106-215` and `src/predictor.cpp:802-828`:

| Allocation Component | Formula / Exact Source Expression | Exact Size (B) | MiB / GiB |
|---|---|---:|---|
| `s.key` (`mmap` huge-page aligned) | `kN (2^24) * kKB (64)` | `1,073,741,824` | `1,024.00 MiB` (`1.000 GiB`) |
| `s.slot` (`mmap` + `PAGE_REGISTRY_ADD`) | `(16 << 18) * 15 * sizeof(Slot=16)` | `1,006,632,960` | `960.00 MiB` (`0.9375 GiB`) |
| `s.epos` (`mmap`) | `kN (2^24) * 4` | `67,108,864` | `64.00 MiB` |
| `s.hist` (`mmap`) | `kHist (2^25) * 1` | `33,554,432` | `32.00 MiB` |
| `s.val` (`mmap`) | `kN (2^24) * 1` | `16,777,216` | `16.00 MiB` |
| **Subtotal `SemTable` (`mmap`)** | Sum of 5 `mmap` allocations | **`2,197,815,296`** | **`2,096.00 MiB` (`2.047 GiB`)** |
| `semantic_cache::State` end-stage tables (`u4/5/6w+g`) | `2 * (384 + 2048 + 4096) * 20 * 8` B | `2,088,960` | `2.00 MiB` (inline in `Predictor`) |
| `State` projections, candidate & hash arrays | `proj + hyp + skp + gm + cand + nh` + misc | `~140,000` | `~0.14 MiB` (inline in `Predictor`) |
| **Total SEMCACHE Source Allocation** | **`SemTable` + inline `State`** | **`~2,200,044,000`** | **`~2,098.1 MiB` (`~2.05 GiB`)** |

### Host RSS Safety Assessment
- **Peak `1MB`/`10MB` Baseline (`R2`/`R3`):** `5,532,976 KiB` (`5.277 GiB` on `1MB`) and `5,677,052 KiB` (`5.414 GiB` on `10MB`), on a WSL2 host with `10,182,308 KiB` (`9.711 GiB`) total RAM and an operational **`7.00 GiB` stop limit / `8.00 GiB` ceiling**.
- **Initialization Behavior under `AUX_BUILD=1` (`cmix_neural_*`):** `runner.cpp:974` sets `ppmd_page::hilfs = 1`, so `ppmd_page::raum(sum)` returns `0` (`ppmd_page.cpp:341`), skipping the immediate eager `memset` in `SemInit()`. Instead, `SemTable` pages fault lazily on touch; however, `SemByteStart()` probes `16 * 4 = 64` pseudo-random buckets per query across `960 MiB` `s.slot`, touching most `4 KiB` pages of `s.slot` quickly (plus `s.key`/`s.epos`/`s.hist` growing linearly with entries up to `1.11 GiB`).
- **Estimated Total RSS if Activated:** **`~6.4–6.8 GiB`** on `1MB`/`10MB` and **`~7.46 GiB`** at steady-state table fill (`5.41 + 2.05 GiB`), encroaching on or exceeding the `7.00 GiB` operational limit.

---

## 5. Verdict on Feature-Only Feasibility & Unresolved Dependencies

- **Structural Feasibility:** **YES** — with an explicit guard suppressing `s.ux` inside `SemPredBit()` / `SemSetInput()` / `SemSetStage1()`.
- **Runtime / Budget Justification:** **LOW PRIORITY / DEFER** — introduces `~2.05 GiB` allocation complexity, non-trivial lookup compute overhead, and severe RSS risk relative to the `7.00 GiB` budget, **whereas `alpha = 0.50` logit calibration achieves `-235.5` to `-242.0` B (`1MB`) cleanly at `0` B memory cost.**
- **Unresolved Dependencies:** (1) Whether `x[33..36]` sparsity on short `100KB`/`1MB` runs yields meaningful BITLSTM gain without `SemCorrect`; (2) exact WSL2 RSS curve of partial `SemTable` faulting at `10MB` under `hugepage::Collapse()` (`present >= 448`).
