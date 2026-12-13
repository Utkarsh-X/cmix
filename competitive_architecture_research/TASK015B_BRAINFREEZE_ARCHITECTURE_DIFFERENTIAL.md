# TASK015B — Brainfreeze v1.0 vs Pinned `cmix-neif-2.0` Architecture Differential

**Base:** `35d1957` (`cmix-neif-2.0`) -> **Target:** `d4a1b800d38d66d0ed4509bd6e55ef8bd1553345` (`cmix-neif-brainfreeze v1.0`)  
**Code Diff Scope (`src/`, `makefile`, `build*.sh`):** `34 files changed, 4025 insertions(+), 3082 deletions(-)`

---

## 1. Verified Source-Level Differences

| Subsystem | `cmix-neif-2.0` (`35d1957`) | `cmix-neif-brainfreeze v1.0` (`d4a1b80`) | Source Files |
|---|---|---|---|
| **Transformer Weights & Codec** | `3,744,629` B (`729694cb...`) | **`3,223,848` B** (`06e64067...`, **`-520,781` B/copy**, `BFSGA002` 2-stream magnitude/sign codec + 7-weight sign predictor + Brainfreeze polish) | `src/tf1/weights_io_compressed.cpp`, `src/tf1/weights_io.h`, `src/transformer.h` |
| **Activation Quantization** | Signed 8-bit `ReLU^2` `[0..127]` | **`FX2_ACT_U8`**: unsigned `[0..254]` via operand-swapped `_mm256_maddubs_epi16` (`0` extra AVX2 instrs) | `src/tf1/opt/qmat_dense.cpp`, `src/tf1/opt/qmat_sparse.cpp` |
| **FastWeights Block Count (`FWK`)** | **`FWK = 4`** (blocks `12..15`) | **`FWK = 4`** (blocks `12..15`; **not expanded to 12**) | `src/tf1/opt/model_opt.cpp:465` |
| **FastWeights Update & Speed** | Standard `fw_update` | Exact prior-gate gradient (`BankFwPriorAdd`), `kap * 0.5x`, `O(nnz)` `fw_ring_bj` pending-update ring, AVX2 `sqrt`/`div`/`mul` | `src/tf1/opt/bank_fw_prior.h`, `src/tf1/opt/glue.{h,cpp}`, `src/tf1/opt/model_opt.cpp` |
| **Semantic Cache (`SEMCACHE`)** | Single cache `sem1` (`kNLog=24`, `kFlip=3`, `kPre=128`) | **Dual cache:** `sem1` (layer-2) + **`sem2`** (layer-12, `kNLog2=24`, `kFlip2=1`, `kPre2=48`), widened `64 MiB` history ring (`kWhLog=26`), `cross_rx` log-odds feature | `src/semantic_cache.h`, `src/predictor.{h,cpp}`, `src/tf1/opt/model_opt.{h,cpp}` |
| **BITLSTM Reset & Weights** | Periodic `1,024`-bit reset | **Carries `(h, c)` across windows, resets only on slot switch** (matches our `P2` policy!) + refitted weights + adaptive 8-slot `SseGate` | `src/bit_head.{h,cpp}`, `src/bit_head_weights.h`, `src/final_mix.{h,cpp}` |
| **Redirect/Article Reset** | No `OnFirstArticle()` reset | `Predictor::OnFirstArticle()` at `Seite() >= 71148` resets `SemKeyReset()`, `fw_reset()`, and recycles saturated `mixer_0_` tables (`>= 8000` rows) | `src/runner.cpp`, `src/predictor.{h,cpp}`, `src/mixer/mixer.{h,cpp}` |
| **PPMd Dynamic Pool** | `4096 MiB` ceiling | `4480 MiB` ceiling, `DYN_KLEMME_KIB = 10,420,000 KiB`, `POSIX_FADV_RANDOM` | `src/models/ppmd_page.{h,cpp}` |
| **Mixer / Link Context / Pruning** | Legacy `cmix` models active | `mixer_0_[0]` limit `65,536`; `tf1_z3` `budget=512`, `max_mentions=16`; pruned unused legacy `cmix`/`fxcmv1` `dcsm*` models | `src/mixer/mixer.{h,cpp}`, `src/tf1/tf1_z3.h`, `src/models/fxcmv1.cpp`, `src/predictor.cpp` |
| **Packer & Build Flags** | Base x86-CM packer | Upgraded x86-CM packer (jump-target/distance/region contexts, BE32 transform), `-falign-functions=1 -falign-loops=1`, `-Os` on non-kernel units (`-10.3 kB/copy`) | `tools_src/packer/*`, `makefile` |

## 2. Author-Reported vs Verified Facts
- **Verified directly from source:** Every code difference in the table above, including `FWK = 4` (`model_opt.cpp:465`), `kNLog=24`, `kNLog2=24`, `kFlip=3`, `kFlip2=1`, `kWhLog=26`, `kPre=128`, and `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` (`3,223,848` B, SHA-256 `06e64067...`).
- **Author-reported (not yet independently re-run by us):** Total score `92,377,889` B (`comp9` `3,511,503` B + `archive9` `88,866,386` B), `51.84 h` encode / `52.28 h` cold-cache decode on GCP `c2d-highcpu-8` (`GB5=1292`), `9.69 GiB` peak RSS, `12.48 GB` peak temp disk, `FX2_ACT_U8` full-487M loss `1.407217 bpt`, and `-10.3 kB/copy` packer saving.
- **High-Value Engineering Insight:** Brainfreeze **did not expand FastWeights beyond `FWK=4`**, while our `TASK015A` proved `FWK=12` saves **`-1,069 B` at `35 MB`** with zero RSS increase on `P2`!
