# TASK014D — End-to-End Test Design & Small-Fixture Feasibility (Phase 3)

**Branch:** `exp/task014d-full-e-pipeline`  
**Base Commit:** `e8b2b3cd29d2e8ed123c518dbba67433e9011a62`  

---

## 1. Input & Preprocessing Invariants of the Official `-e` Route

Source inspection of `/root/cmix-neif-2.0-src/` establishes that the genuine `-e` -> `archive9` pipeline is **not corpus-size agnostic**. Four mandatory stages depend on the exact `1,000,000,000`-byte `enwik9` corpus:

1. **`dict_derive::BuildDictFromInput` (`src/preprocess/dict_derive.cpp:818-925`):**
   - Decodes `comp_hints` (`dictionary/english.hints`), which stores H1 deletion bits and H2 insertion words keyed to `enwik9`'s exact candidate word ranking.
   - If the input differs from `enwik9`, `nk` mismatches the H2 stream and `BuildDictFromInput` returns `false` (`msg_note(178); ENC_FAIL;` at `src/runner.cpp:1091-1093`).
2. **`split4Comp` (`src/readalike_prepr/misc.h:10-32`):**
   - Hardcodes `COMP_INTRO_END_LINE = 29`, `COMP_MAIN_END_LINE = 13146932`, `COMP_CODA_END_LINE = 13147025`.
   - Smaller inputs (`enwik8` or `19 MB`) have `< 13,146,932` lines, leaving `.coda` empty and corrupting the 3-way split assumptions.
3. **`split4Decomp` (`src/readalike_prepr/misc.h:14-16, 34-49`):**
   - Hardcodes `b1 = 13146906 + sh` and `b2 = 13146935 + sh`. Smaller inputs place the entire decompressed stream into `.main_decomp`, breaking `.intro_decomp` and `.coda_decomp`.
4. **`reorder()` & `sort()` (`src/readalike_prepr/article_reorder.h:119-202`):**
   - `reorder()` decodes `comp_order` (`new_article_order`), which encodes `enwik9`'s exact `NUM_OF_ARTICLES` permutation.

---

## 2. Feasibility of Smaller Fixtures

- **100 KB / 1 MB / 10 MB / 19 MB `enwik8` prefixes:** **INVALID** for full `-e`. They fail `dict_derive::BuildDictFromInput` immediately (`ENC_FAIL`), and even if bypassed would violate `split4Comp`, `split4Decomp`, and `reorder()`.
- **Omitting preprocessing to test `-e`:** Prohibited by `TASK014D` (*"Do not label a test 'full-pipeline' when it omits a material preprocessing or decoding stage"*).
- **Full `enwik9` (1,000,000,000 B):** **PROHIBITED** inside `TASK014D` (*"Do not launch full enwik9"*).

---

## 3. Safe Alternative Design for Future Qualification

To test the genuine `-e` production route without modifying `enwik9` preprocessing semantics:
1. **Option 1 (Full `enwik9` Gate, separate authorized task):** Run `comp9 -e enwik9 archive9` and `./archive9` end-to-end on a runner meeting the `enwik9` RAM and wall-time budget.
2. **Option 2 (Non-decodable encoder-side `enwik9` prefix screen, separate task):** Port Ex-Girlfriend 2.0's `CMX_STOP_AT=N` (`src/port_cfg.h:21-23`) so `enwik9` preprocessing (`dict_derive`, `census`, `split4Comp`, `reorder`, `phda9_prepr`) runs in full on `enwik9` and `Compress()` flushes after `N` coder bytes (encoder-only metric; does not test `archive9` decode).

**TASK014D Decision:** Because no valid small-fixture full `-e` roundtrip exists without altering the production pipeline or running `enwik9`, remote `-e` testing is **not** launched in `TASK014D` (**NO-GO**).
