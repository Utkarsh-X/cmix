# TASK014A — SEMCACHE Architecture & Exact Resource Model

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK014A`  
**Sources Inspected:** `/root/cmix-neif-2.0-src/src/semantic_cache.h`, `/root/ex-girlfriend-2.0-src/src/{semantic_cache.h,port_cfg.h,cmx_meas.h,predictor.cpp,tf1/opt/model_opt.cpp,runner.cpp}`  

---

## 1. Geometry Comparison (`NEIF 2.0` vs `Ex-Girlfriend 2.0`)

`src/port_cfg.h:74` sets `#define PORT_ENTRY 1`, switching the 6 constants in `src/semantic_cache.h:59-120`:

| Constant | `NEIF 2.0` (`PORT_ENTRY=0`) | `Ex-Girlfriend 2.0` (`PORT_ENTRY=1`) | Effect |
|---|---:|---:|---|
| `kM` (entries/bucket) | `15` | `63` | `4.2x` bucket capacity (`16`B/slot) |
| `kFlip` (`kProbe = kFlip + 1`) | `3` (`4` buckets/table) | `15` (`16` buckets/table) | `4x` multi-probe Hamming-1 bit flips |
| `kNLog` / `kN` (key ring) | `24` (`16,777,216`) | `25` (`33,554,432`) | `2x` longer key retention |
| `kWhLog` / `kHist` (history ring) | `25` (`33,554,432`) | `26` (`67,108,864`) | `2x` longer byte-continuation history |
| `kPre` (rerank depth) | `128` | `512` | `4x` exact AVX2 `int4` cosine reranks |
| `kDedupLog` / `kDedup` | `9` (`512`) | `10` (`1,024`) | `2x` open-addressed dedup table |
| Derived `kCandMax = kL*kProbe*kM` | `960` | `16,128` | `16.8x` max candidate scan/byte |

---

## 2. Three-Cache Data Flow (`EntryApply()`: `CMX_SEMKEYS=R,12`, `CMX_SEMKEY2_USE=3`)

1. **Key Extraction (`model_opt.cpp:835-863, 1234, 1303`):**
   - **Base (`sem_`)** & **Extra 0 (`cmx_sk_[0]`, `"R"`):** read `LastKey()` (`M.ar_q_mlp[15]`, 192-dim `float`).
   - **Extra 1 (`cmx_sk_[1]`, `"12"`):** reads `cmx_meas::g_sk_key[12]` (`M.ar_q_mix[12]`, layer-12 mixer read, 192-dim `float`).
   - Each cache uses an independent RNG seed (`0x5EC0CAC4E2ULL`, `^ 1*phi`, `^ 2*phi`) for `proj[128][192]`, `hyp[288][128]`, `skp[128][128]`.
2. **Projection & SimHash (`predictor.cpp:1155-1277, 2196-2300`):** Subtract running mean `kmu` (frozen after `1,048,576` lookups with `p1 < 0.900`) → `int8` scale → `128`-d `int4` key `s.ck` → `16 x 18`-bit SimHash + `15` least-certain bit flips → `256` bucket probes → `96`-bit sketch `(c01, c2)`.
3. **Search, Rerank & Continuation (`predictor.cpp:1285-1492, 2305-2490`):** Scan up to `16,128` slots → counting-sort by Hamming distance → dedup (`1,024`) → exact `vpmaddubsw` cosine rerank on top `512` → top `kK=32` neighbours + `kG=4` follower generations (`<= 24` B).
4. **Mixer & End-Stage (`predictor.cpp:82-85, 248, 261-263, 707, 749, 760, 1931-1960`):**
   - Layer-0 & Layer-1 Mixers receive `3` inputs (`sem_` + `cmx_sk_[0]` + `cmx_sk_[1]`).
   - **BITLSTM** (`SemAppend()`) receives `4` columns from **`sem_` only** (`cmx_sk_[0..1]` do not feed BITLSTM).
   - End-stage (`SemCorrect` / `SemLearn`) cascades serially: `p32 -> sem_ -> cmx_sk_[0] -> cmx_sk_[1] -> TreffCorrect`.

---

## 3. Exact Memory Calculations (`SemTable` + `State`)

Every `SemTable` is `mmap(..., MADV_HUGEPAGE)`'d and **`memset(..., 0, ...)`-touched at stream byte 0** (`SemInit` / `CmxSem2Init` when `ppmd_page::raum(sum) == 1`), so **steady-state residency == peak residency** from byte 0:

| Structure | Formula (`PORT_ENTRY=1`) | `NEIF 2.0` (`PORT_ENTRY=0`) | `Ex-Girlfriend 2.0` per cache | `Ex-Girlfriend 2.0` (3 caches) |
|---|---|---:|---:|---:|
| `key` ring | `2^25 * 64 B` | `1,024 MiB` | `2,048 MiB` (`2.000 GiB`) | `6,144 MiB` (`6.000 GiB`) |
| `val` ring | `2^25 * 1 B` | `16 MiB` | `32 MiB` | `96 MiB` |
| `slot` table | `(16 << 18) * 63 * 16 B` | `960 MiB` | `4,032 MiB` (`3.9375 GiB`) | `12,096 MiB` (`11.8125 GiB`) |
| `epos` ring | `2^25 * 4 B` | `64 MiB` | `128 MiB` | `384 MiB` |
| `hist` ring | `2^26 * 1 B` | `32 MiB` | `64 MiB` | `192 MiB` |
| **Total `SemTable`** | Sum | **`2,096 MiB` (`2.047 GiB`)** | **`6,304 MiB` (`6.156 GiB`)** | **`18,912 MiB` (`18.469 GiB`)** |
| `semantic_cache::State` | `sizeof(State)` | `2.115 MiB` | `2.249 MiB` | `6.747 MiB` |
| **Grand Total** | `SemTable + State` | **`2.049 GiB`** | **`6.158 GiB`** | **`18.475 GiB`** |

*(Note: `19,862,126,592 B` virtual `mmap` reservation across 3 caches due to `2 MiB` alignment padding; `g_sk_key[16][192]` = `12 KiB` BSS; stack workspace ≈ `10.9 KiB`/call. The `~2.2 GiB`, `+6 GiB`, `+6 GiB` figures are **additive**, not overlapping.)*

---

## 4. Resource-Efficient Alternatives for `< 10 GiB` Hutter Bounds

Given `R4 + Option 3` baseline RSS of `~5.41–5.50 GiB` (`10–19 MB`), remaining headroom under `< 10 GiB` is `~4.0–4.3 GiB` (and under our `7.00 GiB` WSL2 gate is `~1.3–1.4 GiB`):
1. **Scaled Single SEMCACHE (`256–512 MiB`):** Reduce `kB` (`18->15/16`) and `kNLog` (`24->21/22`) while testing higher `kFlip` (`3->7/15`) and `kPre` (`128->256/512`) — decoupling **probe/rerank quality** from **ring RAM**!
2. **Layer-12 Key Replacement vs 2nd Cache:** Test keying a *single* `256–512 MiB` cache on layer-12 (`M.ar_q_mix[12]`) vs `LastKey()` (`0` extra RAM) before considering a second table.
3. **Skip 3rd Release-Key Cache:** `-508 B` (50 MB screen) for `+6.16 GiB` is non-viable under any `< 10 GiB` budget.
