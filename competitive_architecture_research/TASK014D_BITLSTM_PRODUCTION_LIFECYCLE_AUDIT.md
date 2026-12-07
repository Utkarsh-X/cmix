# TASK014D — Full Production BITLSTM Lifecycle & Compatibility Audit (Phase 2)

**Branch:** `exp/task014d-full-e-pipeline`  
**Base Commit:** `e8b2b3cd29d2e8ed123c518dbba67433e9011a62`  

---

## 1. BITLSTM Object & Stream Lifecycle in Full `-e` Production (`AUX_BUILD=0`)

1. **Self-extraction child processes (`comp9 -D`):**
   - `selfextract_comp()` (`src/readalike_prepr/self_extract.h:167, 176`) spawns `comp9 -D` twice in separate processes to decompress `.new_article_order.comp` and `.hints.comp`.
   - `ReadHeaderVocfix()` reads bit `0x40` (`vocab_frozen::g_aux = true`), and `-D` sets `transformer::SetBlobForm()`. Consequently, `bit_head::AuxOff()` returns `true`, so `bit_head::Init()`, `Adjust()`, and `Observe()` are **not** executed during self-extraction.
2. **Preprocessing stages:**
   - `dict_derive::BuildDictFromInput`, `census_file_enc`, `split4Comp`, `cmtidx_inplace_enc`, `reorder`, `comment_form::Kodiere`, `census_block::Zerlege`, `phda9_prepr`, `cat(".ready4cmix")`, `isbn_check::Pack`, and `RunCompression` pre-packers (`metablock_form`, `ip_pack`, `dict_article`, `rule_stages`, `text_start`) execute **before** `Predictor` construction. None instantiate `bit_head`.
3. **Single `Predictor` / `Encoder` / `Decoder` lifetime:**
   - `RunCompression` (`src/runner.cpp:820-824`) constructs one `Predictor p(vocab)` and calls `Compress(...)`, which constructs one `Encoder e(os, p)` (`src/coder/encoder.cpp:11-14`) -> calls `bit_head::Init()` and `Head::Build()` **exactly once**.
   - `RunDecompression` (`src/runner.cpp:852-859`) constructs one `Predictor p(vocab)` and calls `Decompress(...)`, which constructs one `Decoder d(is, p)` (`src/coder/decoder.cpp:7-10`) -> calls `bit_head::Init()` and `Head::Build()` **exactly once**.
   - `Compress` and `Decompress` process one continuous byte stream (`temp_path`), with identical `bit_head::Adjust()` / `Observe()` calls on non-forced bits (`encoder.cpp:40-66`, `decoder.cpp:39-67`).

---

## 2. Critical Semantic Divergence: Upstream `comp9` (`AUX_BUILD=0`) vs R4 (`cmix_neural_r4`)

| Lifecycle Property | Upstream `comp9` (`AUX_BUILD=0`, `NEURAL_BITLSTM=0`) | Reduced R4 (`cmix_neural_r4`, `NEURAL_BITLSTM=1`) | Ex-Girlfriend 2.0 (`AUX_BUILD=0`, `BITL_SEQ=0`) |
|---|---|---|---|
| Initial `s.slot` (`Init()`) | `0` (`Slot 0` metadata/header blob) | `1` (`Slot 1` Text 1 locked) | `0` |
| `Head::NextSlot()` | **Active:** `0 -> 1` after `HDRBLOCK` (`zone==3u`), `1 -> 2` at `pages >= 143227` (`bit_head.cpp:959-970`) | **Compiled out** (`#if !NEURAL_BITLSTM`) | **Active:** `0 -> 1 -> 2` |
| State on `NextSlot()` | `LoadBlob()` only; **`s.h`/`s.c` NOT zeroed** (`bit_head.cpp:645-652`) | N/A (never switches) | **`cmx_switch = true` zeroes `s.h`/`s.c`** when `BITL_SEQ=0` (`ex-gf2 bit_head.cpp:976-983`) |
| Periodic 1,024-bit reset | Active (`s.nbuf == 0`) | Active in control; **disabled** in `NEURAL_BITLSTM_PERSIST_STATE=1` | **Disabled** when `BITL_SEQ=0` |
| `alpha` calibration | `1.0` | `0.50` (`NEURAL_BITLSTM_ALPHA_HALF=1`) | `1.0` |

### Compatibility Findings
1. **R4's `NEURAL_BITLSTM_PERSIST_STATE=1` cannot compile into upstream `comp9` (`AUX_BUILD=0`):**
   - `src/bit_head.h` and `src/transformer.h` enforce `#if NEURAL_BITLSTM_PERSIST_STATE && !NEURAL_BITLSTM -> #error`.
   - `NEURAL_BITLSTM=1` in turn requires `NEURAL_HARNESS=1`, `NEURAL_TF1_ONLY=1`, and `NEURAL_FASTWEIGHTS=1`, which strip SEMCACHE, Gate, Prompt, Z3, Slot 0, Slot 2, and `alpha=1.0` from `comp9`.
2. **State-drift & diagnostics note:**
   - TASK014C verified lossless compression and `+315 B` savings through 19 MB (`152M` bits) in R4, but did not record `h`/`c` min/max/saturation histograms.
   - Any future diagnostic instrumentation for `h`/`c` distributions must be gated behind a disabled-by-default compile-time macro and verified bit-identical to uninstrumented output.

---

## 3. Phase 2 Conclusion

- Encoder/decoder symmetry holds in both `AUX_BUILD=0` and `AUX_BUILD=1`.
- However, R4's persistent-state configuration (`Slot 1` + `alpha=0.50` + `NEURAL_TF1_ONLY=1`) is **not** directly equivalent to Ex-Girlfriend 2.0's `BITL_SEQ=0` on full `comp9` (`Slot 0->1->2` with `cmx_switch` reset + `alpha=1.0` + full TF1/SEMCACHE/Gate/Prompt/Z3).
- Before integrating into `comp9`, the project must explicitly choose whether `comp9` targets the R4 reduced-neural architecture or upstream `comp9` + `BITL_SEQ=0`-style decoupled persistence.
