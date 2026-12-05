# TASK013D — Causal Raw XML Title Extraction: Architecture & Prototype Validation

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK013D` (`R5a` design revision)  
**Research Branch:** `research/neif2-task012-history` (base commit `a07b5420979c79756e84507f5e962a5bb072b320`, preceded by `f7b070f`)  
**Official Upstream Source:** `/root/cmix-neif-2.0-src/` (`35d1957a5074db802fc134126afc77b76d931761`, clean)  
**Verdict:** **`PASS — CAUSAL RAW-XML TITLE EXTRACTION & CMIX PREFIX INJECTION VERIFIED`**  
**Implementation Authorization:** Production implementation remains **NOT GRANTED** pending explicit authorization (and CI workflow hardening).

---

## 1. Source Reconstruction & Baseline State

- **Git state verified:** `E:\compress-neif2-task012-history` on `research/neif2-task012-history` at `a07b5420979c79756e84507f5e962a5bb072b320` (clean working tree); `/root/cmix-neif-2.0-src/` at `35d1957a5074db802fc134126afc77b76d931761` (clean).
- **Upstream `CoderZ3::Observe()` (`tf1_z3.cpp:458-515`) & `QuelleTitel()` (`tf1_z3.cpp:556-578`):** Upstream assumes `-e` `phda9_prepr()` stream framing where `Title\n` (`TitleEnd() = {0x08}`) immediately follows `SeparatorIndices()` (`kSep`), and `QuelleTitel()` reads the source title from `s_ab_[s]`. In `-c` raw `enwik8` mode, `kSep` matches `  </page>\n`, followed by `  <page>\n    <title>TITLE</title>\n`.

---

## 2. Actual Token-Sequence Evidence (`preprocessor::Encode` + `english.dic` → `g_b2i`)

Captured via [inspect_xml_tokens.py](file:///E:/compress-neif2-task012-history/competitive_architecture_research/task013d_raw_xml_title_validation/inspect_xml_tokens.py) on **both** `synthetic_3page.xml` (`805 B`, `528` tokens) and `/root/benchmark/enwik8_100kb.dat` (`100,000 B`, `55,608` tokens):

| XML Element | Exact `208`-Vocab Token Sequence (Hex) | Length (Tokens) | Notes |
|---|---|---:|---|
| `  </page>\n` (`SeparatorIndices()`) | `0b 0b 28 1a af 68 2a 08` | `8` | `0b`=`' '`, `28`=`'<'`, `1a`=`'/'`, `af 68`=`"page"`, `2a`=`'>'`, `08`=`'\n'` |
| `<page>\n` (raw tag + newline) | `28 af 68 2a 08` (preceded by `0b 0b`) | `5` (`7` w/ indent) | Also appears at `pos=89..95` for first `<page>` (no preceding `</page>\n`) |
| `    <title>` | `0b 0b 0b 0b 28 af 6b 2a` | `8` (`<title>` = `4`) | `af 6b` = `"title"` |
| `</title>\n` | `28 1a af 6b 2a 08` (`</title>` = `5`) | `5` + `08` | Immediately closes title span |
| `synthetic_3page.xml` `AlphaBeta` | `25 cf 74 25 cf 75` | `6` | Identical to `[[AlphaBeta]]` (`31 31 25 cf 74 25 cf 75 33 33`) |
| `enwik8_100kb.dat` `AlgeriA` (`SEP #0`) | `25 36 41 3c 3a 47 3e 25 94` | `9` | Same `0b 0b 28 af 68 2a 08 0b 0b 0b 0b 28 af 6b 2a` framing across all 4 transitions |

---

## 3. Causal Raw-XML Title-Extraction State Machine Design

Bounded 4-state automaton inside `CoderZ3` (`xml_state_ ∈ {0,1,2,3}`, `xml_wait_`, `s_lauf_titel_ab_`, `std::vector<uint32_t> s_titel_ab_`), reusing `tail_[16]` (zero extra ring buffer):

1. **`kXmlOutside (0)`:** Initial state (XML preamble). Matches `kXmlPageOpen` (`28 af 68 2a 08`, `<page>\n`) on `tail_` to detect the **first `<page>`** (no preceding `</page>\n`) → `kXmlAwaitTitleOpen (1)`.
2. **`kXmlAwaitTitleOpen (1)`:** Entered on `piece_end` (`  </page>\n`) or `kXmlPageOpen`. Increments `xml_wait_` (capped at `64` tokens; if exceeded, resets to `kXmlOutside` with `s_lauf_tl_ = 0`). Matches `kXmlTitleOpen` (`28 af 6b 2a`, `<title>`) → sets `article_start_ = pos_`, `s_lauf_titel_ab_ = pos_`, `in_title_ = true`, `xml_state_ = kXmlInTitle (2)`.
3. **`kXmlInTitle (2)`:** Accumulates title tokens (`len_here = pos_ - article_start_`).
   - On `kXmlTitleClose` (`28 1a af 6b 2a`, `</title>`, len `5`): `title_len = len_here - 5`, sets `xml_state_ = kXmlTitleDone (3)`, `in_title_ = false`, `s_lauf_tl_ = (1 <= title_len <= 64) ? title_len : 0`, and invokes `BuildPrefixNow(title_len)` iff `3 <= voll <= 64`.
   - On `len_here > kMaxTitleTokens + 5` (`> 69`) or unescaped newline `token == 0x08`: fails safely (`xml_state_ = 3`, `in_title_ = false`, `s_lauf_tl_ = 0`).
4. **`kXmlTitleDone (3)`:** Ignores article body tokens until next `piece_end` (`  </page>\n`).
5. **`PageEnd(false)` & `QuelleTitel(s)`:** `PageEnd` pushes `s_ab_` (page start for `Quelle(a)`), `s_tl_`, `s_zi_`, and `s_titel_ab_` (`s_lauf_titel_ab_` — exact title start so `QuelleTitel(s)` reads `"SourceArticleOne"` instead of `"  <page>"`).

---

## 4. Causality Argument

- `BuildPrefixNow(title_len)` is reachable **only** inside `kXmlInTitle` after `kXmlTitleClose` (`</title>`) has been appended at `pos_`.
- `WaehleK()` requires `ment_[i] + open_len + title_len - kurz_[i] <= article_start_` and `b <= article_start_`; `Quelle()` maps `taken_a[k]` to finished pages `s < s_ab_.size()` (`s <= 0` skipped, excluding preamble and Page 0).
- `s_ab_[s]` and `pos_` remain synchronized (`PageEnd(false)` runs immediately after `Observe()` at `at_separator`).
- `Quelle()` returns `-1` on empty `s_ab_`, `a < 0`, `a < s_ab_[0]`, or `a >= s_lauf_ab_`.

---

## 5. Title Normalization & Matching Semantics

- `english.dic` WRT + `g_b2i` encodes `<title>...</title>` and `[[...]]` content identically for ASCII, mixed case (`kKapMarke = 0x25` / `0x40`), XML entities (`&amp;` in `AT&amp;T`), and multi-word titles (`SourceArticleOne`).
- Upstream `CoderZ3` performs exact token matching plus 1st-token case folding (`n_form = 2` when `title_[0] == kKapMarke`). Spaces vs underscores (`Space Under` vs `[[Space_Under]]`) do **not** match without underscore-to-space normalization; keeping exact upstream matching avoids false positives.
- Note on tiny synthetic files: `preprocessor::Encode` bypassed WRT when raw UTF-8 `0xc3 0xa9` (`Café`) appeared in a `1.7 KB` synthetic file (binary heuristic); in `enwik8` text streams WRT stays active.

---

## 6–7. Isolated Prototype & ASan/UBSan Results (`Tests A–E`)

Script: [run_task013d_prototype.py](file:///E:/compress-neif2-task012-history/competitive_architecture_research/task013d_raw_xml_title_validation/run_task013d_prototype.py)  
Overlay hashes: `tf1_z3_rawxml_overlay.h` (`1e5f0797c904277f09fdb84adc304dce75e71f0592185ba5c2339f50c1cdedbe`), `tf1_z3_rawxml_overlay.cpp` (`6c0dbf3f49c19a2e9e36f4be5cf6e86d5507906c4ab7fe8dff5a6be446532319`).  
Compiled with `clang++-18 -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer` (`COMPILE_RC: 0`, `RUN_RC: 0`, `0` sanitizer errors, `28,948 KiB` max RSS, `0.04 s`, `0` swaps):

- **Test A (`synthetic_3page.xml`, SHA-256 `39405d3b...`):** `tokens=528 seps=3 hits=1 pages=3`; `page[0]` (`FillerZero`, `start=0, title_start=104, tl=10`), `page[1]` (`SourceArticleOne`, `start=218, title_start=233, tl=8`), `page[2]` (`AlphaBeta`, `start=379, title_start=394, tl=6`); **`hit[0]` at `pos=404`, `len=75`**, decoding to `SourceArticleOne: ... [[AlphaBeta]] ... <SENT_213>` (`8` tokens shorter than `TASK013C` ASCII test because WRT encodes `SourceArticleOne` in `8` tokens vs `16`).
- **Test B (5-article transitions):** `tokens=527 seps=5 hits=3 pages=5` (`TargetTwo`, `TargetThree`, `TargetFour` all retrieved from exact prior pages).
- **Test C (Edge cases):** `tokens=1230 seps=11 hits=3 pages=11`: empty (`tl=0`), `1`-char (`tl=1`), `2`-char (`tl=2`), `3`-token `"x,y"` (`tl=3`, **hit**), `64`-token (`tl=64`, **hit**), `65`-token (`tl=0`, skipped), `AT&amp;T` (`tl=8`, **hit**), `Space Under` vs `Space_Under` (`0` false hits), `MalformedNoClose\n` (`tl=0`, safe reset).
- **Test D (Retrieval correctness):** `tokens=633 seps=6 hits=2 pages=6` (`SameName`→`SameName` and `CurrOnly` hit; preamble `[[PreambleOnly]]` and `s==0` `[[PageZeroOnly]]` excluded).
- **Test E (Boundary `Quelle() == -1`):** `Quelle(0)==-1`, `Quelle(-1)==-1`, `Quelle(100)==-1` on empty `s_ab_` all pass under ASan+UBSan.

---

## 8–9. Isolated CMIX `R5a` Roundtrip & Encoder/Decoder Symmetry

Script: [run_task013d_cmix_roundtrip.py](file:///E:/compress-neif2-task012-history/competitive_architecture_research/task013d_raw_xml_title_validation/run_task013d_cmix_roundtrip.py) (`NEURAL_HARNESS=1`, `NEURAL_TF1_ONLY=1`, `NEURAL_FASTWEIGHTS=1`, `NEURAL_BITLSTM=1`, `NEURAL_BITLSTM_ALPHA_HALF=1`, `NEURAL_Z3=1`, Option 3 PPMd, `CoderGate`/`CoderPrompt`/`SEMCACHE` OFF):

| Run | Mode | Exit | Output Bytes | Output SHA-256 | `[Z3_TRACE]` Events | Max RSS (KiB) | Wall (s) |
|---|---|---:|---:|---|---|---:|---:|
| `COMP_1` | `-c` | `0` | `174` | `1da017cc208ce7a8ce5f660d9ddabccfd80ec88674c6097e3c3d2abae2a32921` | `PageEnd(218)`, `PageEnd(161)`, **`TF1_PREFIX_FED pn=75 article_tokens=26`**, `PageEnd(142)` | `730,720` | `1.82` |
| `COMP_2` | `-c` | `0` | `174` | `1da017cc208ce7a8ce5f660d9ddabccfd80ec88674c6097e3c3d2abae2a32921` | Identical (`TF1_PREFIX_FED pn=75 article_tokens=26`) | `730,864` | `1.38` |
| `DEC_1` | `-d` | `0` | `805` | `39405d3bcead5eb208e30451f81904878f412890083b0ff4fa58834a85f6a704` | Identical (`TF1_PREFIX_FED pn=75 article_tokens=26`) | `741,780` | `1.85` |

- **Verified:** Byte-identical archives (`COMP_1 == COMP_2`), lossless decompression (`DEC_1 == synthetic_3page.xml`), real `75`-token prefix injection into `TF1` on both `-c` and `-d`, `0` swaps, and `-2 B` archive reduction (`174 B` vs `176 B` in `TASK013C` `R4` baseline on the same `805 B` fixture).

---

## 10. Resource & Complexity Assessment

- **Parser RAM overhead:** `8` bytes (`xml_state_`, `xml_wait_`) + `8` bytes (`s_lauf_titel_ab_`) + `4 B/page` (`s_titel_ab_`, `~1 MiB` at `250k` pages; `~0.1 KiB` on synthetic). Zero extra ring buffer (`tail_[16]` reused).
- **Per-token cost:** `O(1)` `memcmp` (4–5 bytes) against `tail_` depending on `xml_state_`.
- **Failure handling:** `xml_wait_ > 64` or `len_here > 69` or unescaped `0x08` resets safely to `s_lauf_tl_ = 0`.
- **Measured CMIX `R5a` synthetic RSS:** `730,720–741,780 KiB` (`1.38–1.85 s`, `0` swaps). Not extrapolated to `enwik9`.

---

## 11. Unresolved Edge Cases

1. **Underscore-vs-space normalization** (`[[Space_Under]]` vs `<title>Space Under</title>`): currently unmatched (safe, zero false positives).
2. **`10–19 MB` `enwik8` hit rate, byte delta, and `TF1` runtime overhead**: unmeasured (requires CI workflow hardening and authorized `10 MB` run).

---

## 12. Recommendation on `R5a` Implementation Authorization

**Recommend authorizing `R5a` implementation (`NEURAL_Z3=1` with the causal raw-XML `<title>...</title>` state machine + `s_titel_ab_` + `Quelle() == -1`) in an isolated branch/patch**, gated on:
1. Hardening `.github/workflows/neif2-benchmark.yml` first (input validation, HTTPS/SHA-256 `enwik8`, `set -euo pipefail`, live RSS/swap telemetry, repeat determinism, `archive.cmix` SHA-256 comparison).
2. Running `100 KB` → `1 MB` → `10 MB` `R5a` vs `R4` ablation on GitHub Actions to measure actual `enwik8` prefix hit rate, compression delta, and runtime.
