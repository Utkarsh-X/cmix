# TASK014E — End-to-End Qualification Strategies (Phase 5)

**Branch:** `exp/task014e-production-bitlstm-design`  

---

## 1. Strategy 1 — Full `enwik9` End-to-End (`comp9 -e enwik9 archive9` + `./archive9`)

- **Mechanism:** Executes the genuine production binary from `enwik9` (`1,000,000,000` B) through `selfextract_comp`, `dict_derive`, `census`, `split4Comp`, `reorder`, `phda9_prepr`, `RunCompression`, `archive9` packaging, and `./archive9` full reconstruction + byte-for-byte `cmp` verification.
- **What it proves:** Exact final `archive9` byte count, `comp9` executable size, complete encoder/decoder symmetry, peak RSS compliance (`<= 10 GiB` jury clamp), and lossless `enwik9` recovery.
- **Limitations:** Expensive (~10–20+ hours total encode+decode wall time depending on CPU; exceeds standard 240-minute GitHub Actions job timeout). Cannot be run on standard `ubuntu-24.04` hosted runners.

---

## 2. Strategy 2 — Full-`enwik9` Preprocessing + Encoder-Side Early Stop (`CMX_STOP_AT=N`)

- **Mechanism (modeled on `ex-girlfriend-2.0-src/src/port_cfg.h:21-23`):**
  1. Reads full canonical `enwik9` (`1,000,000,000` B).
  2. Executes the **entire** genuine preprocessing pipeline (`selfextract_comp`, `dict_derive`, `census_file_enc`, `split4Comp`, `cmtidx_inplace_enc`, `reorder`, `comment_form`, `census_block`, `phda9_prepr`, `cat(".ready4cmix")`, `isbn_check::Pack`, `RunCompression` pre-packers) to produce the exact production coder input stream (`temp_path`, ~`501 MB`).
  3. Starts the production `Encoder` + `Predictor` and flushes/stops after `N` coder bytes (e.g., `N = 50,000,000` or `100,000,000`, capturing `archive_bytes` and exact `code_bits`).
- **Preprocessing Reuse Across Variants:** Because `dict_derive`, `census`, `split4Comp`, `reorder`, `phda9_prepr`, and `RunCompression` pre-packers are deterministic functions of `enwik9` + `comp_hints` + `comp_order` (independent of BITLSTM reset policy), the preprocessed coder stream can be cached/reused across `P0`–`P3` encoder runs without altering semantics—**provided** the exact `enwik9` stream digest is verified.
- **Explicit Limitations (Must Not Be Overclaimed):**
  - **Not** a complete `archive9` package.
  - Does **not** validate `archive9` decompression or postprocessing reconstruction.
  - Does **not** measure Slot 2 (`pages >= 143227`, around bit `1.048B`) if `N` stops before Slot 2! (To cover Slot 1 -> Slot 2 transitions, `N` must extend past Slot 2 entry, or Strategy 1 must be used.)
  - Useful strictly as a **fast candidate-screening stage** (`P0` vs `P1` vs `P2`), never as a replacement for Strategy 1 full `enwik9` qualification.
