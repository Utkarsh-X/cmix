# TASK014D — Full Official `-e` Pipeline Entry-Point Audit

**Branch:** `exp/task014d-full-e-pipeline`  
**Base Commit:** `e8b2b3cd29d2e8ed123c518dbba67433e9011a62` (`research/neif2-task012-history`)  
**Upstream Source:** `/root/cmix-neif-2.0-src` (`35d1957a5074db802fc134126afc77b76d931761`)

---

## 1. Build & Packaging Pipeline (`build.sh` -> `comp9`)

1. **`build.sh:17-62`:** Copies source to `.build/`, invokes `env -i ... /bin/bash ./build_and_construct_comp.sh`, copies `.build/run/cmix` to `./comp9`.
2. **`build_and_construct_comp.sh:29-128`:**
   - Builds `prof_gen` (`make CC=clang++-18 CFLAGS_DEFINES="-DSEED=923 -DUPDATE_LIMIT=3000" prof_gen`), profiles on `./prof_input/input`, builds `prof_use` (`-fprofile-use=... -flto`, `AUX_BUILD=0`).
   - Strips & packs `cmix` via `tools_src/packer/build_packer.sh` (`cmstub`, cutting encoder-only sections at `decomp_prefix_len` offset `120` in `self_extract.h:84-104`).
3. **`build_and_construct_comp.sh:135-251`:**
   - Builds helper `cmix_aux` (`-DAUX_BUILD=1`) if `comp_hints` or `comp_order` are missing, and compresses `dictionary/english.hints` -> `comp_hints` and `src/readalike_prepr/data/new_article_order` -> `comp_order` (`AUX_BUILD=1`, `0x40` header flag).
   - Concatenates `cmix_orig` + `comp_hints` + `comp_order` + `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` + 12-byte `header.dat` (`HeaderInfo`) -> `run/cmix` (`comp9`).

---

## 2. Full `-e` Compression Call Graph (`comp9` -> `archive9`)

| Stage | Source File & Lines | Inputs -> Outputs | Transforms / Splits Stream? | Model / BITLSTM State |
|---|---|---|---|---|
| 1. Arg dispatch | `src/runner.cpp:917-922`, `src/no_args.h:24-40` | `argc==1` + `IsCompressor()` -> `-e enwik9 archive9` | No | None |
| 2. Self-extract | `src/runner.cpp:1082-1084`, `src/readalike_prepr/self_extract.h:111-185` | `comp9` -> `.decomp_bin`, `.hints.comp`, `.new_article_order.comp`, `weights-...c5`; spawns `comp9 -D` twice -> `.new_article_order`, `.hints` | Unpacks embedded blocks | `comp9 -D` sets `BlobForm()` (`transformer::Active()=false`) & reads `g_aux=true` (`0x40`), so `bit_head::AuxOff()=true` (BITLSTM inactive) |
| 3. Dict derive | `src/runner.cpp:1087-1097`, `src/preprocess/dict_derive.cpp:818-925` | `enwik9` + `.hints` -> `.dict` | No (counts words, decodes H1/H2) | None (uses `hdcm`, not `Predictor`/`bit_head`) |
| 4. Census enc | `src/runner.cpp:1100-1103`, `src/readalike_prepr/census_transform.h:1237-1244` | `enwik9` -> `.census_prepr` | Yes (census number coding) | None |
| 5. Split4Comp | `src/runner.cpp:1104`, `src/readalike_prepr/misc.h:10-32` | `.census_prepr` -> `.intro` (lines `<29`), `.main` (`<13146932`), `.coda` (`>=13146932`) | Yes (splits into 3 files at `enwik9` line numbers) | None |
| 6. Comment idx | `src/runner.cpp:1106-1109` | `.main` -> `.cmtidx_main` | Yes (inserts comment index marks) | None |
| 7. Reorder | `src/runner.cpp:1112`, `src/readalike_prepr/article_reorder.h:119-182` | `.main` + `.new_article_order` -> `.main_reordered` | Yes (reorders `enwik9` pages) | None |
| 8. Comment & Census block | `src/runner.cpp:1113-1121` | `.main_reordered` -> `.censblock` | Yes (transforms & sets `census_block_active=true`) | None |
| 9. PHDA9 & Concat | `src/runner.cpp:1124-1131` | `.main_reordered` -> `.main_phda9prepr` + `.intro` + `.coda` -> `.ready4cmix`; `isbn_check::Pack()` | Yes (PHDA9 + concatenates parts into 1 stream) | None |
| 10. `RunCompression` pre-pack | `src/runner.cpp:750-799, 1134-1141` | `.ready4cmix` -> `temp_path` (`metablock_form`, `ip_pack`, `dict_article`, `rule_stages`, `text_start`) | Yes (prepends metadata/dict slot) | None |
| 11. `Predictor` + `Compress` | `src/runner.cpp:578-660, 810-829` | `temp_path` -> `output_path` (`archive9` payload) | Encodes 1 continuous bit stream | **Single `Predictor` & `Encoder` (`bit_head::Init()` called once)**. `Adjust()`/`Observe()` called per non-forced bit (`encoder.cpp:40-66`). |
| 12. `archive9` assembly | `src/runner.cpp:1151-1165`, `self_extract.h:79-82` | `.decomp_bin` + `weights-...c5` + `output_path` + `ArchivKopf` -> `archive9` | Packages self-extracting executable | `Encoder` already destroyed |

---

## 3. Full `archive9` Decompression Call Graph (`archive9` -> `enwik9_uncompressed`)

| Stage | Source File & Lines | Inputs -> Outputs | Model / BITLSTM State |
|---|---|---|---|
| 1. Arg dispatch | `src/runner.cpp:919-922`, `src/no_args.h:38-40` | `argc==1` + `!IsCompressor()` (zeroed `.rodata.no_args`) -> `argc==1` decomp branch | None |
| 2. Self-extract | `src/runner.cpp:1011-1014`, `self_extract.h:192-240` | `archive9` -> `weights-...c5`, `.ready4cmix_decomp` | None |
| 3. `RunDecompression` | `src/runner.cpp:832-866, 1017-1027` | `.ready4cmix_decomp` -> `temp_path` via `Predictor` + `Decoder` + `Decompress()` (`src/runner.cpp:662-730`) | **Single `Predictor` & `Decoder` (`bit_head::Init()` called once)**. `Adjust()`/`Observe()` mirror `Encoder` bit-for-bit (`decoder.cpp:39-67`). |
| 4. Unpack & Postprocess | `src/runner.cpp:868-913, 1029-1063` | `temp_path` -> `text_start::Unpack`, `dict_article`, `rule_stages`, `ip_pack`, `metablock_form`, `census_block`, `preprocessor::Decode` -> `.input_decomp` -> `split4Decomp` (`13146906+sh`, `13146935+sh`) -> `phda9_resto` -> `census_block::Setze` -> `comment_form::Dekodiere` -> `sort` -> `cmtidx_inplace<0>` -> `census_file_dec` -> `enwik9_uncompressed` | `Decoder` already destroyed |

---

## 4. Reduced R4 `-c/-d` Harness Comparison (`cmix_neural_r4`)

In `cmix_neural_r4` (`AUX_BUILD=1`), `main()` (`src/runner.cpp:1069-1077, 1170-1180`) enters `-c` or `-d` directly:
- Skips `selfextract_comp`, `dict_derive`, `census_file_enc`, `split4Comp`, `cmtidx_inplace_enc`, `reorder`, `comment_form`, `census_block`, `phda9_prepr`, and `archive9` packaging.
- Calls `RunCompression` / `RunDecompression` directly on the raw input file (`enwik8` prefix) with an explicit external `dictionary/english.dic` and `CMIX_NEURAL_VOCAB=208`.
- **Crucial build difference:** All `NEURAL_*` macros (`NEURAL_HARNESS=1`, `NEURAL_TF1_ONLY=1`, `NEURAL_FASTWEIGHTS=1`, `NEURAL_BITLSTM=1`, `NEURAL_BITLSTM_ALPHA_HALF=1`, `NEURAL_BITLSTM_PERSIST_STATE=0/1`) are **only** defined on `cmix_neural_r*` (`AUX_BUILD=1`) targets in `makefile`; they default to `0` on `cmix` / `prof_gen` / `prof_use` (`AUX_BUILD=0`, `comp9`).
