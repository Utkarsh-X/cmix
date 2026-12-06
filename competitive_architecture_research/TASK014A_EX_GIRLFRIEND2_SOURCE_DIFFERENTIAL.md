# TASK014A — Ex-Girlfriend 2.0 Source Differential (`rlanday/ex-girlfriend` vs `cmix-neif 2.0` & `R4`)

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK014A` (Read-only source reconstruction)  
**Research Baseline:** `Utkarsh-X/cmix` branch `research/neif2-task012-history` @ `3515f8e2970a3abbbeb99834f8ce3a7c81807ad0`  
**Pinned Official Upstream:** `cmix-neif 2.0` (`/root/cmix-neif-2.0-src/`, commit `35d1957a5074db802fc134126afc77b76d931761`)  
**Acquired Ex-Girlfriend 2.0:** `https://github.com/rlanday/ex-girlfriend` (`/root/ex-girlfriend-2.0-src/`, `main` @ `37485763c299f4c376a5a1cf332faf1ea0f5a407`, `tag: v2.0`)  

---

## 1. Baseline & Configuration Comparison (`R4` vs `cmix-neif 2.0` vs `Ex-Girlfriend 2.0`)

Our established `R4` configuration (`TF1 + FastWeights + BITLSTM Slot 1 alpha=0.50 + Option 3 PPMd`) differs substantially from complete official `cmix-neif 2.0` and `Ex-Girlfriend 2.0`:

| Subsystem | `R4` (`research/neif2-task012-history`) | Official `cmix-neif 2.0` (`35d1957a`) | `Ex-Girlfriend 2.0` (`3748576`) |
|---|---|---|---|
| **Mode / Preprocessing** | `AUX_BUILD=1` `-c`/`-d` (`WRT + IP` only; `MetablockInert() == true`) | `-e` full pipeline (`reorder()`, `Text Start`, `census_block`, `phda9_prepr`, `comp9`/`archive9`) | Same `-e` pipeline as `cmix-neif 2.0` |
| **TF1 Backbone & Weights** | `ON` (`weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5`, `729694cb...`) | `ON` (identical `.c5` weights) | `ON` (identical `.c5` weights) |
| **Gate / Prompt / Z3** | `OFF` (`NEURAL_TF1_ONLY=1`) | `ON` | `ON` |
| **FastWeights** | `ON` (blocks `12..15`, `FWK=4`, `3.0 MiB`) | `ON` (blocks `12..15`, `FWK=4`, `3.0 MiB`) | **Expanded:** blocks `4..15` (`FWK=12`, `9.0 MiB`) |
| **BITLSTM** | Frozen `Slot 1` (`32` cells), `alpha=0.50`, `seq=1024` | `Slot 0->1->2`, `alpha=1.0`, `1,024`-bit reset | **Persistent state:** `BITL_SEQ=0` (reset only on `NextSlot()`) |
| **SEMCACHE** | `OFF` (`0 B`) | `1` cache (`kM=15, kFlip=3, 2^24/2^25, kPre=128`, `2.047 GiB`) | **3 caches** (`kM=63, kFlip=15, 2^25/2^26, kPre=512`, `18.475 GiB`) |
| **PPMd Paging** | Option 3 (`64 -> 256 MiB` bounded `RssShmem`) | `1 GiB -> <= 4 GiB` `RssShmem` | Same as `cmix-neif 2.0` |
| **PGO / Build** | `clang++-18 -flto`, no PGO (`cmix_neural_r4`) | `-fprofile-use=pgo_data -flto` | `-fprofile-use` **removed** from `prof_use`/`cmix_aux`, `-flto` kept |

- **Established `TASK012`–`TASK013E` milestones preserved:** `R2` (`TF1+FW`), `R3` (`+BITLSTM`), `R4` (`alpha=0.50`), Option 2 (`64 MiB`), Option 3 (`TASK012E7–E9`: live `64->128 MiB` resize & archive parity at `19 MB`), `TASK013B–D` (Z3 raw-XML causal title-extraction design & ASan/UBSan prototype), and `TASK013E-R1/R2` (remote GitHub Actions qualification at `100 KB` & `1 MB`).

---

## 2. Repository & Commit Provenance (`rlanday/ex-girlfriend`)

- **Default branch:** `main` (`refs/remotes/origin/main`)
- **HEAD:** `37485763c299f4c376a5a1cf332faf1ea0f5a407` (`tag: v2.0`)
- **Full commit log (6 commits):**
  1. `669dcff` — Prepare Ex-Girlfriend 1.0 source and verification for private review
  2. `e923fae` (`tag: v1.0`) — Finalize release wording and lead with build and download instructions
  3. `4e9f892` — Ex-Girlfriend 2.0: certified source, documentation and verification
  4. `c7954d1` — README: link the cited retrieval papers
  5. `ee28aec` — README: explain the fast-weight head and the BITLSTM change in plain terms
  6. `3748576` — README: say whose release and which table, instead of 'published'
- **Equivalence check vs pinned `cmix-neif 2.0` (`/root/cmix-neif-2.0-src/`):** Out of `607` non-`.git` files in `cmix-neif 2.0` (`623` in `Ex-Girlfriend 2.0`), **583 upstream files are byte-identical**, **23 files differ**, and `environment.txt` is replaced by `environment.cmix-neif.txt` (plus `src/port_cfg.h`, `src/cmx_meas.h`, `EX-GIRLFRIEND.md`, `docs/`, `verification/`, `README.cmix-neif.md`). `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5`, `pgo_data/default.profdata`, and the entire `training/` tree are **byte-identical** to `cmix-neif 2.0`.

---

## 3. Complete File-Level & Functional Differential (Classified)

### Category 1 — Predictor Architecture & Category 2 — Retrieval and Caching (`SEMCACHE`)
- **`src/semantic_cache.h:59-120` (New in 2.0; SEMCACHE did not exist in `v1.0` `e923fae`):** Under `PORT_ENTRY=1`, widens `kM` (`15->63`), `kFlip` (`3->15`, `kProbe=16`), `kNLog` (`24->25`), `kWhLog` (`25->26`), `kPre` (`128->512`), `kDedupLog` (`9->10`).
- **`src/tf1/opt/model_opt.cpp:835-844` (New in 2.0):** Captures layer-12 mixer read (`M.ar_q_mix[12]`) into `cmx_meas::g_sk_key[12]` during `zb_layers()`.
- **`src/predictor.{h,cpp}` (New in 2.0):** Adds `cmx_sk_[0..1]` (`R` = `LastKey()` with seed `^ 1*phi`, `12` = layer-12 with seed `^ 2*phi`), `CmxSem2Init/ByteStart/PredBit/SetInput/SetStage1/Correct/Learn`. `EntryApply()` sets `g_nsk=2`, `g_sk2_use=3` (layer-0 + end-mixer + 2 end stages per extra cache).

### Category 3 — Online Adaptation (`FastWeights`)
- **`src/tf1/opt/model_opt.cpp:467-526, 786` (New in 2.0; `v1.0` used `DMLP=768, FWK=4`):** Expands `FWK` from `4` (blocks `12..15`) to `12` (`NL - g_fw_first`, blocks `4..15`), increasing `fw_dW` in huge-page `spool` from `3.0 MiB` to `9.0 MiB` and scaling `fw_apply()`/`fw_update()` block loops `3x`.

### Category 4 — Recurrent-State Management (`BITLSTM`)
- **`src/bit_head.cpp:32-35, 973-994` (New in 2.0; `bit_head.h` & `bit_head_weights.h` unchanged):** `EntryApply()` sets `g_bitl_seq = 0`, disabling the periodic 1,024-bit `s.h`/`s.c` zeroing while preserving resets on `s.NextSlot()` (`Slot 0->1` and `Slot 1->2`).

### Category 5 & 6 — Classical Context Modelling & Preprocessing / Metadata
- **`src/models/ppmd.cpp`, `src/models/match.h`, `src/models/fxcmv1.{h,cpp}`, `src/census_block.h`, `src/readalike_prepr/censblock_{seite,zahl}.h`, `src/word_label.{h,cpp}`:** All diffs are strictly `#if PORT_CMX_MEAS` research observers/knobs (`CMXK_*`, `MatchConf()`, `zahl::g_var`, `PerceiveG`), **all inactive** under `EntryApply()` (`PORT_ENTRY=1, PORT_ENTRY_TEST=0`). No algorithmic change to classical models or preprocessing in the shipped Ex-Girlfriend 2.0 recipe.

### Category 7 & 8 — Build, Optimization & Executable Construction
- **`src/port_cfg.h` (New):** Sets `#define PORT_ENTRY 1`, `#define PORT_ENTRY_TEST 0`, `#define PORT_CMX_MEAS 1`.
- **`makefile:80-89, 180-183`:** Removes `-fprofile-use=$(ROOT_DIR)/pgo_data` from `prof_use` and `cmix_aux` while retaining `-flto` (author notes PGO profile was stale for the modified code; `pgo_data/default.profdata` is kept byte-identical so `build_and_construct_comp.sh` skips profiling).
- **`tools_src/packer/cut_dpath.py:27-41, 201-233, 480-496, 533`:** Adds **Rule 4a** (only treat `mov`/`lea`/`push` immediates inside `.text` as addresses if a linker-map symbol sits at that exact address, preventing false `.encoder_only` positives) and fixes `fehlt` → `missing` `NameError`.

### Category 9 — Verification & Measurement Infrastructure
- **`src/cmx_meas.h`, `src/runner.cpp`, `src/mixer/mixer.{h,cpp}`, `src/coder/{encoder,decoder}.{h,cpp}`:** Adds `CMX_STOP_AT`, `-n` coder-stream bed mode, `-r` census recoder, `CMX_LOG_EVERY`, `CMX_BYTECOST`, and `EntryApply()`.
- **`verification/`:** Adds `build.log`, `source_identity.json`, `upstream_diff.patch`, `port_history.txt`, `encode.log`, `encode_receipt.json`, `decode_receipt.json`, `result.json`.
