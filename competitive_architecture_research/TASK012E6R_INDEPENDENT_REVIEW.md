# TASK012E6R — Independent Architecture Audit Review

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK012E6R`  
**Reviewer:** Research Agent (strictly read-only)  
**Target Checkpoint:** `E:\compress-neif2-task012-history` (`research/neif2-task012-history` @ `94008c5`)  
**Pinned Upstream Audited:** `/root/cmix-neif-2.0-src/` (`35d1957a5074db802fc134126afc77b76d931761`)

---

## 1. 607/607 Source-File Equivalence & Pinned Upstream Identity
**Verdict:** `ACCEPTED_WITH_QUALIFICATIONS`

- **Verified:**
  - `/root/cmix-neif-2.0-src/` in WSL (`Ubuntu-24.04`) has `HEAD = 35d1957a5074db802fc134126afc77b76d931761`, `HEAD^{tree} = 0084a8876b81e7eac41903337dbb8b4762f0e6c7`, and a clean `git status -s`.
  - Windows mirror `E:\compress\competitive_architecture_research\sources\cmix-neif-2.0` also has `HEAD = 35d1957a5074db802fc134126afc77b76d931761`.
  - `TASK012E6_SOURCE_FILE_MANIFEST.csv` contains `608` rows (`1` header + `607` data rows), all with `4` columns (`rel_path,size_bytes,sha256,subsystem_group`).
  - Direct verification of all `607` non-`.git` files in `/root/cmix-neif-2.0-src/` against `TASK012E6_SOURCE_FILE_MANIFEST.csv` yielded `0` missing, `0` extra, and `0` size/SHA-256 mismatches (`607/607` exact match).
- **Qualification (`NOT_VERIFIED` externally during read-only review):**
  - The external release tarball `cmix-neif-2.0.tar.gz` (`62da32b9...`) and `https://marwoelk.de/cmix-neif-2.0/SHA256SUMS` were not re-downloaded by the Research Agent during this read-only review (note: Main Agent separately acquired and verified `SHA256SUMS`, `entry.env`, `comp9`, and `archive9` in `/root/research/references/cmix-neif-2.0-official/`).

---

## 2. Six R4 Patches, BITLSTM Alpha Calibration, and PPMd Behavior Changes
**Verdict:** `ACCEPTED_WITH_QUALIFICATIONS`

- **Verified:**
  - `neural_tf1_only.patch`, `neural_fastweights.patch`, `neural_bitlstm.patch`, `neural_bitlstm_alpha05.patch`, and `ppmd_fixed64.patch` match their descriptions in `TASK012E6_BASE_IDENTITY_AND_DIFF_REPORT.md` Section 3:
    - `BITLSTM` is initialized directly at `Slot 1` (`32` cells) with `NextSlot()` compiled out (`src/bit_head.cpp:441-443,646-656,924-927,974-983`), and `bit_head::Adjust()` scales `d *= 0.5f` (`src/bit_head.cpp:1079-1081`).
    - `PPMd` is clamped to `puf = 64 MiB` (`src/models/ppmd.cpp:167-170`) and `max_kib = 64 MiB` (`src/models/ppmd_page.cpp:261-263`), locking `V.rahmen == obergrenze == n_min = 64 MiB` so `dyn_setze()` never executes.
- **Minor Qualification:**
  - `TASK012E6_BASE_IDENTITY_AND_DIFF_REPORT.md` states `neural_harness.patch` introduces `(cmix_neural, cmix_neural_r0b)`. In fact, `neural_harness.patch` only introduces `cmix_neural`; `cmix_neural_r0b` is introduced in `neural_tf1_only.patch`.

---

## 3. `TASK012E6_COMPONENT_GAP_MATRIX.csv` Schema, Quoting, and Classifications
**Verdict:** `CORRECTION_REQUIRED`

- **CSV Schema / Quoting / Column Alignment Defect:**
  - The header has `9` columns, but `3` of the `9` data rows contain unquoted commas that break CSV parsing:
    - Row 1 (`Preprocessing & Reordering`): `13` columns (unquoted commas in `Our_Current_R4_Configuration`).
    - Row 3 (`TF1 Transformer Backbone`): `10` columns (unquoted comma in `Measured_Or_Estimated_Cost`).
    - Row 6 (`BITLSTM`): `14` columns (unquoted commas in `Measured_Or_Estimated_Cost`, e.g., `-1,754 B`, `1,199,838 B`, `1,201,592 B`).
- **Component Classifications:**
  - The `R4_Status` assignments (`PRESENT_BUT_DISABLED` vs `PRESENT_AND_ENABLED`) are substantively accurate, with a minor nuance on Row 9 (`Arithmetic Coder & Self-Extracting Packer`): the coder is `PRESENT_AND_ENABLED`, while the 2-stage `comp9`/`archive9` packer is `PRESENT_BUT_DISABLED` in `AUX_BUILD=1` `-c`/`-d` mode.

---

## 4. Distinction Between Published Size Improvements, Source Facts, Measurements, Estimates, and Inferences
**Verdict:** `ACCEPTED_WITH_QUALIFICATIONS`

- **Verified:**
  - `TASK012E6_OFFICIAL_REFERENCE_ACQUISITION_AND_ARCHITECTURE_AUDIT.md` Section 1.3 explicitly tags published `enwik9` claims as `PUBLISHED CLAIM` (`README.md:50-123, 521-594`), and Section 3 lists the provenance taxonomy (`SOURCE_FACT`, `INDEPENDENTLY_VERIFIED`, `PUBLISHED_CLAIM`, `INFERENCE`).
  - `TASK012E6_COMPONENT_GAP_MATRIX.csv` separates `Published_Full_Scale_Evidence`, `Measured_Or_Estimated_Cost`, and `Evidence_Quality_And_Limitations`.
- **Qualifications:**
  - Some estimates in `TASK012E6` (`Expected peak RSS ~5.85–6.25 GiB`) and `COMPONENT_GAP_MATRIX.csv` (`Scaled (256-512 MiB): ~6.1-6.6 GiB total RSS`, `Negligible extra RAM in -e`) lack inline `ESTIMATE`/`INFERENCE` tags.
  - The `~16 MiB RAM for tf1_z3 MentionIndex` note only reflects the fixed `head_` table (`2^22 * 4 B = 16 MiB`, `tf1_z3.h:88,114-115`), omitting `entries_` (`8 B/anchor`), `s_ab_`/`s_tl_`/`s_zi_` vectors, and `tmpfile()` disk backing.

---

## 5. Gate, Prompt, and Z3 Recommendation vs. Actual Data Dependencies on Unordered `-c` Prefixes
**Verdict:** `CORRECTION_REQUIRED`

- Direct inspection of `src/tf1/tf1_{gate,prompt,z3,engine}.{h,cpp}` shows critical unaddressed blockers if `tf1_gate` and `tf1_z3` were enabled directly on unordered `-c` prefixes:
  1. **`tf1_gate` aborts at token 4,097 (`E215`) without `metablock::mk`:** In `src/tf1/tf1_gate.cpp:71-114`, `CoderGate::G1Observe` starts with `mf_raus_ = false` and executes `if (!metablock::mk.Offen() && st_.tokens > 4096) G1Fail("E215 %llu", st_.tokens);` (`lines 109–111`). Because `MetablockInert() == true` in `R4` (`-c`/`-d` mode), `metablock::mk` is never opened, causing a fatal exit at token `4,097`. `tf1_gate` also expects `kAnker` (`{0x0b, 0x0b, 0x28, 0x1a, 0xaf, 0x68, 0x2a, 0x08}`) to delimit pages.
  2. **`tf1_prompt` is hardcoded to `reorder()`ed `enwik9` page indices:** It hardcodes `page_ < 71148` (`ImRedirectBlock()`, `tf1_prompt.h:168-169`), 193 `page_` ranges (`PROMPT_BLOCK_FROM`/`TO`, `tf1_prompt.cpp:566-639`), `ZwangByte()` (`220685..235499`, `tf1_prompt.cpp:641-655`), `g1_preamble_` tab-header completion (`tf1_prompt.cpp:382-408`), `alias_table::tab`, and `census_title::Kontext`.
  3. **`tf1_z3` depends on `tf1_engine.cpp` routing & `SeparatorIndices()`:** In `src/tf1/tf1_engine.cpp:539-554`, `s.z3->Observe(...)` is fed via `rule_view::z3_orig` / `redirect_table::tab.Alt(...)`, and `s.z3->PageEnd(s.prompt->InRedirect())` requires `at_separator` (`SeparatorIndices()`) and `s.prompt->InRedirect()`. If `PageEnd()` never fires before a lookup, `CoderZ3::Quelle()` hits `if (lo == 0) __builtin_unreachable()` (`tf1_z3.cpp:543`).
- **Implication:** `tf1_gate` and `tf1_z3` cannot simply be switched ON in `-c` mode; they require harness-level adaptation (decoupling `mf_raus_` / `metablock::mk`, decoupling `s.prompt->InRedirect()` / `redirect_table`, and verifying `SeparatorIndices()` on the `-c` WRT+IP stream).

---

## 6. Option 3 PPMd Proposal (`TASK012E4E`) Assumptions
**Verdict:** `ACCEPTED_WITH_QUALIFICATIONS`

- **Verified by source:**
  - **Archive invariance (`ACCEPTED`):** `ppmd_page.cpp:157-208` (`dyn_setze()`) writes back dirty frames to `V.fd` (`ppm.page`), remaps `V.puffer`, and clears cache bookkeeping; `ppmd_Model` state and coded bits are strictly independent of pool size.
  - **Non-power-of-2 pool sizes (`ACCEPTED`):** `ppmd_page.cpp:108` calls `rez_setze(N)` (reciprocal division), so intermediate `64 MiB`-stepped sizes do not break power-of-2 assumptions.
- **Qualifications:**
  - **Runtime behavior (`NOT_VERIFIED`):** Option 3 has not been implemented or executed past `DYN_HALTE` (`8,388,608` model bytes, `~13.4 MB` raw), so `dyn_setze()` growth (`64 MiB -> 256 MiB`) and `RssShmem <= 262,152 KiB` remain unverified at runtime.
  - **Deckel overshoot edge case:** If `fremd_kib` rises above `deckel - 64 MiB` (`6.1875 GiB`, e.g., with scaled `512 MiB` `SEMCACHE`), `z` floors at `n_min = 64 MiB`, allowing total RSS (`fremd_kib + 64 MiB`) to slightly exceed `deckel = 6.25 GiB` (still below the `7.00 GiB` abort gate).

---

## 7. Evaluability of Full Preprocessing & Census on Current 10 MB Prefix Fixtures
**Verdict:** `ACCEPTED`

- Confirmed in `src/runner.cpp:1099-1135` and `src/census_block.h:1-17`: `R4` `-c`/`-d` mode runs `WRT + IP` only (`MetablockInert() == true`), and `enwik8_10mb.dat` lacks `enwik9`'s Rambot census article clusters and full-corpus `reorder()`/`Text Start` amortization. Full preprocessing/census evaluation requires `-e` on `enwik9` (`>= 16 GiB` host).

---

## 8. `RESEARCH_HISTORY_MANIFEST.md` Check
**Verdict:** `CORRECTION_REQUIRED`

- Stale title (`TASK012A – TASK012E5C`), stale Section 3 scope (`TASK012A–TASK012E5C`), and stale Row 14 status (`*(pending commit)*` for `TASK012E6`, already committed at `94008c5`).
