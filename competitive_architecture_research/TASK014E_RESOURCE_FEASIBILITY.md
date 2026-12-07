# TASK014E — Build and Resource Feasibility Assessment (Phase 6)

**Branch:** `exp/task014e-production-bitlstm-design`  

---

## 1. Separated Resource Estimates (`comp9 -e enwik9 archive9` + `./archive9`)

| Phase | Estimated RAM (`VmRSS`) | Storage / Disk | Estimated Wall Time | Evidence Basis |
|---|---|---|---|---|
| 1. Build (`build.sh` PGO + `cmstub` + `cmix_aux`) | `~2–4 GiB` (`-j` parallel `clang++-18 -flto`) | `~1–2 GiB` (`.build/`, `.o`, `pgo_data`) | `~2–5 min` | `build_and_construct_comp.sh`, local R4 build observations |
| 2. Preprocessing (`dict_derive`, `census`, `split4Comp`, `reorder`, `phda9_prepr`) | `~2–5 GiB` (`dict_derive` hash tables + `article_reorder` line buffer on 1 GB `enwik9`) | `~4–6 GiB` (`enwik9` 1 GB + `.census_prepr` + `.main` + `.main_reordered` + `.ready4cmix` ~501 MB) | `~5–15 min` | `dict_derive.cpp:842-857`, `article_reorder.h`, `training.txt:7` |
| 3. Compressor Runtime (`RunCompression` `AUX_BUILD=0`) | **Up to `10 GiB` jury clamp** (`DYN_KLEMME_KIB = 10,485,760 KiB`, plus `~1.5 GiB` transient `cmstub` unpacker at startup) | `~1–2 GiB` (`temp_path`, `archive9` ~`89 MB`) | **~6–12+ hours** (full 501 MB stream; 19 MB R4 took ~1.5h) | `ppmd_page.h:21-22`, `build_and_construct_comp.sh:115`, `TASK014C` |
| 4. Decoder Runtime (`./archive9` `RunDecompression` + postprocess) | **Up to `10 GiB` jury clamp** (`~1.5 GiB` `cmstub` startup + `Predictor` + `sort()`) | `~4–6 GiB` (`.ready4cmix_decomp`, `.input_decomp`, `enwik9_uncompressed` 1 GB) | **~6–12+ hours** | `runner.cpp:1008-1066`, `TASK014C` |
| 5. Early-Stop Screen (`CMX_STOP_AT=50MB` on `enwik9`) | `~6–10 GiB` | `~6 GiB` | **~1–2 hours** | `TASK014C` (19 MB ~1.5h) + `ex-gf2` 50 MB screen |

**Important:** R4's `5.51 GiB` peak `VmRSS` at 19 MB (`TASK014C`) is **not** an upper bound for full `comp9` on `enwik9`, because `AUX_BUILD=0` enables SEMCACHE, Gate, Prompt, Z3, `10 GiB` PPMd clamp, and `~1.5 GiB` `cmstub` startup overhead.

---

## 2. Runner Requirements & Recommendation

- **Standard GitHub Actions `ubuntu-24.04` hosted runner (~7–16 GiB RAM, 4 vCPU, ~14 GB free disk, `240–360 min` max job timeout):**
  - **Insufficient** for full `enwik9` end-to-end (`Strategy 1`: exceeds 360 min job limit and risks tight RAM/disk headroom).
  - **Marginal/feasible** for `Strategy 2` (`CMX_STOP_AT=50MB` encoder-only screening) if disk is cleaned between steps and a `360 min` job timeout is used.
- **Recommended Remote Environment for Strategy 1 (`enwik9`):**
  - **Self-hosted GitHub Actions runner or dedicated cloud VM** (`>= 16 GiB` RAM, `32 GiB` recommended for headroom; `>= 4` fast Zen2+/x86-64-v3 cores; `>= 40 GiB` SSD; no 6h job timeout).
  - **Cost/benefit:** Screen `P0`–`P2` cheaply via `Strategy 2` (`CMX_STOP_AT`) first (reusing the `enwik9` preprocessed stream), and run expensive `Strategy 1` (`comp9 -e enwik9 archive9` + `./archive9`) only on the winning candidate vs `P0`. GPU is **not** required.
