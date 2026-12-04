# TASK013B — R5a Pre-Implementation Adversarial Review

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK013B`  
**Objective:** Establish whether isolated `CoderZ3` (`R5a`) integration is technically valid, causally correct, measurable, and safe.  
**Mode:** Read-only source investigation and bounded diagnostic validation (`Implementation authorization: Not granted`).  

> **Epistemic Tagging Legend:**
> - `[Source-verified fact]` — Directly observed in source files, patches, workflows, or repository state inspected in this session.
> - `[Experimentally verified result]` — Directly observed in committed experimental reports from completed runs.
> - `[Observed diagnostic result]` — Measured directly from our bounded `/tmp/z3_diag` read-only diagnostic on `enwik8_100kb.dat` and `enwik8_1mb.dat`.
> - `[Inference]` — Logical consequence derived directly from source-verified facts or observed diagnostic results.
> - `[Hypothesis]` — Plausible expectation requiring experimental verification.
> - `[Unknown]` — Not determinable from available source or experimental evidence.

---

## 1. Preserved Research Baseline

- **Research worktree:** `E:\compress-neif2-task012-history`, branch `research/neif2-task012-history`, HEAD `f7b070fe269b85084d2ce221e2c7044a2a4c76b0` (all tracked files clean; untracked `TASK013_GATE_Z3_ARCHITECTURE_ASSESSMENT.md` from prior read-only assessment). `[Source-verified fact]`
- **Official upstream source:** `/root/cmix-neif-2.0-src/` (`Ubuntu-24.04` WSL), commit `35d1957a5074db802fc134126afc77b76d931761` (clean working tree). `[Source-verified fact]`
- **Fixtures inspected:**
  - `/root/benchmark/enwik8_100kb.dat` (`100,000 B`, SHA-256 `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072`). `[Source-verified fact]`
  - `/root/benchmark/enwik8_1mb.dat` (`1,000,000 B`, SHA-256 `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad`). `[Source-verified fact]`

---

## 2. Resolution of the `PageEnd` Discrepancy

### 2.1 Verified Call Graph (`Tf1Engine::Step()` → `CoderZ3`)

```
Tf1Engine::Tf1Engine() [tf1_engine.cpp:394-397]
  └─ impl_->z3 = new tf_z3::CoderZ3(zp)   // unconditionally constructed in ALL builds
                                          // in R4 (NEURAL_TF1_ONLY=1): file_=nullptr, no-op ctor

Tf1Engine::Step(ppmd, byte) [tf1_engine.cpp:422-720]
  ├─ [493-498] ta_tok = metablock::mk.ImTextanfang() (false in R4); rule_view / redirect_table / alias_table (OFF in R4)
  ├─ [515-517] shift s.window[8], append token, ++s.article_tokens
  ├─ [519-520] at_separator = (memcmp(s.window, SeparatorIndices(), 8) == 0)
  ├─ [521-529] redir_merge = (at_separator && s.prompt && s.prompt->InRedirect()); doc_break = at_separator && !redir_merge
  ├─ [539-553] UPSTREAM ONLY (#if !NEURAL_TF1_ONLY):
  │             if (!ta_tok) -> rule_view::Frei(&fr) / redirect_table::tab.Alt(&alt)
  │                             -> s.z3->Observe(byte_to_index[b], k+1==n && doc_break)
  │                                  ├─ Append(token) -> wbuf_[wused_++]=token; ++pos_ [tf1_z3.cpp:334-338]
  │                                  ├─ index_.Add(KeyHash(...), pos_-6, t[5]) if t[0]==0x31 && !OhneTitel() [481-491]
  │                                  ├─ if (piece_end): article_start_=pos_; in_title_=true; return; [493-497]
  │                                  └─ if (in_title_ && TitleEnd() && 3<=voll<=64): BuildPrefixNow(title_len) [500-512]
  │                                       ├─ WaehleK() -> Quelle(a) [708]
  │                                       ├─ q_seite_[k] = Quelle(taken_a[k]) [442]
  │                                       └─ QuelleTitel(q_seite_[k]) [447] -> have_prefix_=true [454]
  ├─ [554]     UPSTREAM ONLY (#if !NEURAL_TF1_ONLY):
  │             if (at_separator) s.z3->PageEnd(s.prompt->InRedirect())
  │               └─ pushes (s_lauf_ab_, tl | (redirect ? 0x80 : 0), s_lauf_zi_) to s_ab_, s_tl_, s_zi_
  │                  resets s_lauf_ab_ = pos_, s_lauf_tl_ = -1, s_lauf_zi_ = -1 [tf1_z3.cpp:517-529]
  ├─ [557-565] gate->Observe(token); prompt->Observe(token, doc_break)
  └─ [631-695] if (!last_of_piece && !s.prompt->PriorNext() && s.z3->TakePrefix(&ptoks, &pn))
                -> s.Feed(ptoks[i], pz, /*inserted=*/true, ...) [682-689]
```
*(All line numbers and call relationships above are `[Source-verified fact]`.)*

### 2.2 Answers to the Six `PageEnd` Questions

1. **Compile-time and runtime conditions for `tf1_engine.cpp:554`:**  
   At compile time, `tf1_engine.cpp:554` (`if (at_separator) s.z3->PageEnd(s.prompt->InRedirect());`) is guarded by `#if !defined(NEURAL_TF1_ONLY) || !NEURAL_TF1_ONLY` (`neural_tf1_only.patch:350-358`), so it is **compiled out in R4**. At runtime in upstream builds, it executes on every `Step()` call that reaches line `554` (i.e., not `timestamp_skip::Laeuft()` or `alias_prompt::Laeuft()`) whenever the 8-token sliding `s.window` matches `SeparatorIndices()`. `[Source-verified fact]`
2. **Is `CoderZ3` constructed and active in R4?**  
   `impl_->z3 = new tf_z3::CoderZ3(zp)` **is** unconditionally constructed in `Tf1Engine::Tf1Engine()` (`tf1_engine.cpp:395-397`), and `Step()` still calls `s.z3->HasPrefix()` and `s.z3->TakePrefix()`. However, `CoderZ3` is **inert** in R4 because `neural_tf1_only.patch` stubs `CoderZ3::CoderZ3()`, `Observe()`, `PageEnd()`, and `TakePrefix()` to no-ops and compiles out the `Observe`/`PageEnd` call sites in `tf1_engine.cpp`. `[Source-verified fact]`
3. **Does the existing call already provide the required page boundaries?**  
   **Yes.** In upstream, `if (at_separator) s.z3->PageEnd(...)` at `tf1_engine.cpp:554` *is* the exact page-boundary hook. `[Source-verified fact]`
4. **Would `PageEnd(false)` duplicate an existing call or alter state?**  
   Adding a *second* `PageEnd(false)` alongside line `554` **would** duplicate it and corrupt `s_ab_` (pushing two page records per separator). Re-enabling the **single** `if (at_separator) s.z3->PageEnd(false)` at line `554` under `NEURAL_Z3=1` does **not** duplicate any call. `[Inference]`
5. **Does the `redirect` argument influence indexing, retrieval, or encoder/decoder symmetry?**  
   `redirect` sets bit `0x80` on `s_tl_` (`tf1_z3.cpp:524`). Bit `0x80` is read in `TitelKosten()` (`549`, returns `0`), `QuelleTitel()` (`558`, skips emitting `"<title>: "`), `NachbarnK()` (`638`, masked out via `& 0x7f`), and `WaehleK()` (`720`, skips chunks matching `RedirZeile()`). It does **not** affect `MentionIndex::Add()`. Because `CoderPrompt` is disabled in `R5a` (`InRedirect()` is `false`), passing `false` is deterministic and identical on encoder and decoder. `[Source-verified fact]` / `[Inference]`
6. **Exact ordering of `PageEnd()` relative to `Observe()` and `pos_` updates:**  
   - `Observe(token, doc_break)` executes **first**, calling `Append(token)` which increments `pos_` (`tf1_z3.cpp:337`) so `pos_` points to the **first token after the separator**. When `piece_end` (`doc_break`) is `true`, `Observe()` sets `article_start_ = pos_; in_title_ = true; return;` (`493-496`). `[Source-verified fact]`
   - `PageEnd()` executes **second** (`tf1_engine.cpp:554`), pushing `s_lauf_ab_` (start of the finished page) and setting `s_lauf_ab_ = pos_` (exact same offset as `article_start_`) and `s_lauf_tl_ = -1` (`tf1_z3.cpp:523-528`). `[Source-verified fact]`
   - **Crucial R4/R5a Adaptation:** Upstream `tf1_engine.cpp:540-553` does **not** pass `token` directly to `z3->Observe()`; it reads from `rule_view::Frei(&fr)` or `redirect_table::tab.Alt(&alt)`, both of which are **disabled** in `R4`. Therefore, `R5a` must call `s.z3->Observe((unsigned char)token, doc_break)` directly under `NEURAL_Z3=1` (just as `gate->Observe((unsigned char)token)` and `prompt->Observe((unsigned char)token, doc_break)` do). `[Source-verified fact]` / `[Inference]`

---

## 3. Raw `enwik8` Event Semantics Validation (`100 KB` & `1 MB`)

Using a standalone diagnostic in `/tmp/z3_diag/` compiling upstream `preprocessor::Encode`, `metablock_form::Pack`, `ip_pack::Pack`, `text_start::Pack(p, false, false)`, `transformer::g_b2i`, and instrumented `tf1_z3.cpp` (without modifying any production source tree): `[Observed diagnostic result]`

| Fixture & Dictionary Mode | Raw Bytes | Stream Tokens | `<page>` / `<title>` Tags | `SeparatorIndices()` Matches | Overlaps | `kLinkOpen` Total (`OhneTitel` 0 / 1 / 2 / 3) | `TitleEnd()` (`valid` / `short` / `long`) | `BuildPrefixNow()` (`ment_empty` / `ment_nonempty`) | `TakePrefix()` Hits |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|
| `enwik8_100kb.dat` + `english.dic` | `100,000` | `55,608` | `19` / `19` | **`18`** (`1160, 1475, 1794, 2050, 2331...`) | `0` | `1,430` (`660 / 684 / 58 / 28`) | `18` (`18 / 0 / 0`) | `18` (`18 / 0`) | **`0`** |
| `enwik8_100kb.dat` + `NONE` | `100,000` | `100,007` | `19` / `19` | **`0`** | `0` | `1,468` (`—`) | `0` (`0 / 0 / 0`) | `0` (`0 / 0`) | **`0`** |
| `enwik8_1mb.dat` + `english.dic` | `1,000,000` | `599,778` | `172` / `172` | **`171`** (`1160, 1475, 1794, 2050, 2331...`) | `0` | `18,514` (`8,224 / 9,028 / 471 / 791`) | `171` (`171 / 0 / 0`) | `171` (`171 / 0`) | **`0`** |
| `enwik8_1mb.dat` + `NONE` | `1,000,000` | `999,913` | `172` / `172` | **`0`** | `0` | `18,902` (`—`) | `0` (`0 / 0 / 0`) | `0` (`0 / 0`) | **`0`** |

*(All values above are `[Observed diagnostic result]`.)*

### Critical Findings from `100 KB` & `1 MB` Diagnostics

1. **`dictionary/english.dic` is mandatory for `SeparatorIndices()`:** Without `english.dic` (`dict=NONE`, as currently invoked in `.github/workflows/neif2-benchmark.yml:81`), `<page>\n    <title>` is not WRT-encoded into `{ 0x0b, 0x0b, 0x28, 0x1a, 0xaf, 0x68, 0x2a, 0x08 }`, yielding **`0` separator matches** and **0% Z3 activation**. `[Observed diagnostic result]` / `[Inference]`
2. **Zero accidental or overlapping separator matches:** With `english.dic`, `SeparatorIndices()` matches `18` times on `100 KB` (`19` `<page>` tags minus the initial/boundary page) and `171` times on `1 MB` (`172` `<page>` tags minus `1`), with `0` overlaps and `100%` valid title lengths (`18/18` and `171/171`). `[Observed diagnostic result]`
3. **`100 KB` and `1 MB` `enwik8` prefixes have `0` prefix retrievals (`ment_empty == 100%`):** Because `enwik8` is in dump/alphabetical order (`"A..."` articles first), none of the `8,224` indexed `[[links]]` in the first `1 MB` match a later article title within those first `171` articles. Consequently, **`100 KB` and `1 MB` `enwik8` runs provide `0%` execution coverage of `WaehleK()`, `Quelle()`, `QuelleTitel()`, and `TakePrefix()`**. Synthetic multi-article unit/integration tests are therefore **mandatory** before `10 MB`. `[Observed diagnostic result]` / `[Inference]`

---

## 4. Safe Empty-Index & Boundary Semantics (`Quelle()`)

### 4.1 All Callers of `Quelle()`

`CoderZ3::Quelle(long long a)` (`tf1_z3.cpp:533-545`) has **exactly 3 callers** in `src/`, all inside `src/tf1/tf1_z3.cpp`: `[Source-verified fact]`
1. `CoderZ3::WaehleK()` (`tf1_z3.cpp:708`): `const long long s = Quelle(a); if (s == 0) continue;`
2. `CoderZ3::BuildPrefixNow()` (`tf1_z3.cpp:442`): `q_seite_[(size_t)k] = Quelle(taken_a[k]);` (where `taken_a[k]` was just accepted by `WaehleK()`).
3. `CoderZ3::QuelleZaehlen()` (`tf1_z3.cpp:596`): `const long long s = Quelle(a[k]);` (`QuelleZaehlen` has no callers in `src/`).

### 4.2 Defined Safe Behavior (No Arbitrary Placeholder in `TF1` Context)

Change `CoderZ3::Quelle(long long a)` from `__builtin_unreachable()` (`tf1_z3.cpp:535, 543`) to return **`-1`** on any out-of-domain input: `[Inference]`
- **`s_ab_` is empty** → `Quelle(a)` returns `-1`. In `WaehleK()`, `if (s <= 0) continue;` skips the chunk cleanly (no prefix emitted, no placeholder injected into `TF1`).
- **`a < s_ab_[0]`** → `lo == 0` → `Quelle(a)` returns `-1` → `WaehleK()` skips via `if (s <= 0) continue;`.
- **`a >= s_lauf_ab_` (exceeds final indexed page, i.e. inside running page)** → `Quelle(a)` returns `-1` → `WaehleK()` skips via `if (s <= 0) continue;`.
- **Page has no valid title (`tl == 0`)** → `QuelleTitel(s)` (`tf1_z3.cpp:560`) already returns early (`if (!tl) return;`) without appending anything to `prefix_`; the chunk itself is still valid without a `"<title>: "` header. `[Source-verified fact]`
- **Title too short (`voll < 3`) or too long (`voll > 64`)** → `Observe()` (`tf1_z3.cpp:508, 514`) already skips `BuildPrefixNow()` and clears `in_title_ = false` (`have_prefix_` remains `false`). `[Source-verified fact]`
- **Defensive guard in `BuildPrefixNow()` (`442`) and `QuelleZaehlen()` (`596`):** If `q_seite_[k] < 0`, skip `QuelleTitel()` (never index `s_tl_[-1]` or emit a placeholder token into `prefix_`). `[Inference]`
- **Note on `s == 0` in raw `enwik8`:** Upstream `WaehleK()` skips `s == 0` (`"the head of the stream, no page"`). In raw `enwik8` (`-c` mode without `Text Start`), `s == 0` is the first article. Keeping `if (s <= 0) continue;` in `R5a` is strictly safe and preserves upstream `WaehleK()` semantics. `[Source-verified fact]` / `[Inference]`

### 4.3 Required Unit & Adversarial Test Cases

1. **Empty-index boundary:** Feed `[[Target]]` in page 0 (`s_ab_` empty), call `WaehleK` / `Quelle(0)` directly → must return `-1` / `n_taken == 0` with `0` crashes/UB.
2. **Pre-first-page & running-page bounds:** `Quelle(-1)`, `Quelle(0)` when `s_ab_[0] == 10`, and `Quelle(s_lauf_ab_)` → all return `-1`.
3. **Title length boundaries:** Titles of length `0, 1, 2` (too short → no `BuildPrefixNow`), `3` (valid min), `64` (valid max), `65` (too long → `in_title_` cleared).
4. **Missing source title (`tl == 0`):** Page 1 has `>64`-token title (`tl == 0`) and contains `[[Target]]`; Page 2 has title `Target` → chunk is retrieved without `"<title>: "` and without crashing.
5. **Cross-article retrieval roundtrip (synthetic 2-page fixture):** Page 1 contains `[[AlphaBeta]]` context; Page 2 has title `AlphaBeta` → `TakePrefix()` returns non-empty prefix ending with `kEndeZeile`, and `cmix` `-c`/`-d` roundtrips identically.
6. **Causality / self-reference guard:** Anchor inside current page (`m1 > article_start_`) must never be selected (`WaehleK` causality guard).

---

## 5. True `R5a` Isolation Specification

- **Compile-time flag design:** Introduce `-DNEURAL_Z3=0/1` (default `0`). Require `#if NEURAL_Z3 && (!NEURAL_HARNESS || !NEURAL_TF1_ONLY || !NEURAL_FASTWEIGHTS || !NEURAL_BITLSTM || !NEURAL_BITLSTM_ALPHA_HALF)` `#error`. `[Inference]`
- **When `NEURAL_Z3=0`:** Zero code changes are active relative to `R4`; `CoderZ3` remains stubbed to no-ops and `tf1_engine.cpp` skips `Observe`/`PageEnd`, preserving bit-exact `R4` behavior (`TASK012E9`: `2,266,554 B`, SHA-256 `721b75e9...`). `[Source-verified fact]` / `[Experimentally verified result]`
- **When `NEURAL_Z3=1` (`R5a`):**
  - **Retained from `R4`:** `TF1` (`NEURAL_TF1_ONLY=1`), `FastWeights` (`NEURAL_FASTWEIGHTS=1`), `BITLSTM` Slot 1 lock (`NEURAL_BITLSTM=1`, `NextSlot()` disabled), `BITLSTM` `alpha = 0.50` (`NEURAL_BITLSTM_ALPHA_HALF=1`), Option 3 `PPMd` (`64 -> 256 MiB`, `DYN_KLEMME_KIB = 6.50 GiB`). `[Source-verified fact]` / `[Inference]`
  - **Remains OFF:** `CoderPrompt` (all `FesteArme()`, `ZwangByte()`, `BlockZeile()`, `PageBoundary()`, `TakePre()`, `TakePost()`, `TakeSeitenVorblock()` stay no-ops), `CoderGate` (stays `kZoneNone`, `gate_masked = false`), `rule_view`, `redirect_table`, `alias_table`, `SEMCACHE`, and `BITLSTM` Slot 0/2 transitions. `[Source-verified fact]` / `[Inference]`
  - **Exact files to touch in future implementation:** `makefile` (`cmix_neural_r5a` target), `src/transformer.h` (`NEURAL_Z3` guard), `src/tf1/tf1_z3.cpp` (`#if !NEURAL_TF1_ONLY || NEURAL_Z3` on `CoderZ3` methods + safe `Quelle()` returning `-1`), `src/tf1/tf1_engine.cpp` (`#if !NEURAL_TF1_ONLY || NEURAL_Z3` calling `s.z3->Observe((unsigned char)token, doc_break)` and `if (at_separator) s.z3->PageEnd(false)`). `[Source-verified fact]` / `[Inference]`
- **`.c5` Training Provenance Caveat:** Whether the `.c5` weights (`weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5`) were trained with a specific combination of `Prompt` and `Z3` features is **`[Unknown]`** from the source files inspected here and is not assumed.

---

## 6. Resource Reassessment (Virtual, Allocated, Resident, Disk, Shared)

- **Allocation mechanisms (`tf1_z3.cpp:71-109, 310-347, 522-525`):**
  - `head_`: `mmap(MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE)` of `16 MiB` (`1 << 22` x `4 B`), **lazily mapped on first `MentionIndex::Add()`**. Only touched 4 KiB pages become resident. `[Source-verified fact]`
  - `entries_`: `mmap(..., MAP_NORESERVE)` starting at `512 KiB` (`1 << 16` x `8 B`) on first `Add()`, doubling via `mremap(..., MREMAP_MAYMOVE)` (moves virtual pages without side-by-side copy). `[Source-verified fact]`
  - `s_ab_` / `s_tl_`: `std::vector` reserving `1 MiB` + `256 KiB` on first `PageEnd()`. `s_zi_`: unreserved `std::vector<uint32_t>`. `[Source-verified fact]`
  - `wbuf_`: `64 KiB` fixed array in `CoderZ3`. `file_`: anonymous `tmpfile()` on disk (`pwrite`/`pread`). `[Source-verified fact]`

| Scale | `head_` Virt / Est. RSS | `entries_` Virt / Est. RSS | `s_ab_`+`s_tl_`+`s_zi_`+`wbuf_` | `tmpfile()` Disk (`~0.60x` raw) | PPMd `RssShmem` | Total Est. Process RSS (vs `R4` `TASK012E9` ref `5.502 GiB`) |
|---|---|---|---|---|---|---|
| **`1 MB`** | `16 MiB` / `~0.1–1 MiB` | `512 KiB` / `< 0.1 MiB` | `~1.3 MiB` virt (`< 0.1 MiB` RSS) | `~0.6 MB` | `64 MiB` | `~5.42 GiB` (`[Inference]`, `±50 MiB`) |
| **`10 MB`** | `16 MiB` / `~1–4 MiB` | `1–2 MiB` / `~0.8–1.5 MiB` | `~1.3 MiB` virt (`< 0.2 MiB` RSS) | `~6.0 MB` | `64 MiB` | `~5.43–5.45 GiB` (`[Inference]`, `±50 MiB`) |
| **`19 MB`** | `16 MiB` / `~2–6 MiB` | `2–4 MiB` / `~1.5–3 MiB` | `~1.3 MiB` virt (`< 0.3 MiB` RSS) | `~11.4 MB` | `128 MiB` (`TASK012E9` ref) | `~5.51–5.53 GiB` (`[Inference]`, `±50 MiB`; `TASK012E9` `R4` ref = `5.502 GiB`) |
| **`enwik9` (`1 GB`)** | `16 MiB` / `~16 MiB` | `128 MiB` / `~79.2 MiB` | `~2.3 MiB` (`~250k` pages) | `~550 MB` | `1–4 GiB` | `[Unknown]` (`>7 GiB` WSL2 limit; requires `>=16 GiB` host) |

*(Note: All `R5a` memory figures above are `[Inference]` estimates, NOT observed RSS. `TASK012E9` peak `VmRSS = 5,769,296 KiB` = `5.502 GiB` is the `R4` reference.)*

---

## 7. CI Qualification Corrections (`.github/workflows/neif2-benchmark.yml`)

Before using GitHub Actions for `R5a`, the workflow must be corrected to enforce: `[Source-verified fact]` / `[Inference]`
1. **HTTPS corpus acquisition:** Replace `http://mattmahoney.net/dc/enwik8.zip` with HTTPS (or verified HTTPS mirror) and `curl --fail --show-error --retry 3`.
2. **Canonical SHA-256 verification:** Verify `enwik8.zip` and full extracted `enwik8` against canonical SHA-256 before slicing `prefix_bytes`, and record `sha256sum` of the sliced prefix.
3. **Safe dataset extraction:** Enable `set -euo pipefail`; extract `enwik8` fully (or handle `head -c` SIGPIPE cleanly) rather than piping `unzip -p | head -c` without `pipefail`.
4. **Input validation:** Validate `prefix_bytes` (positive integer `<= 100000000`) and `variants` against an explicit allowlist in `prepare`.
5. **Pass `dictionary/english.dic`:** Invoke `-c dictionary/english.dic <input> <output>` (and clean `.dict`/temp state) so WRT tokenization and `SeparatorIndices()` are active.
6. **Actual runner telemetry (no assumptions):** Log `nproc`, `lscpu`, `free -m`, `/proc/meminfo`, `df -h`, and `/sys/fs/cgroup/memory.*` at job start — do not assume `16 GiB` RAM or public-repo runner specs.
7. **Live RSS/swap/paging monitor:** Sample `/proc/<pid>/status` (`VmRSS`, `RssShmem`, `VmSwap`) and `/proc/vmstat` (`pswpin`, `pswpout`) alongside `/usr/bin/time -v`.
8. **Archive & provenance preservation:** Upload `archive.cmix` and a `provenance.json` (git SHA, patch hashes, compiler version, binary SHA-256, input/output SHA-256, peak RSS, exit code).
9. **Independent repeats & comparison:** Support `repeats >= 2` per variant in clean isolated directories (`work_comp_1/`, `work_comp_2/`, `work_dec/`) plus a `summarize` job (`needs: benchmark`) comparing archive hashes.
10. **Separate encode/decode jobs & timeout safety:** For `> 10 MB`, split encode and decode into separate matrix jobs (passing `archive.cmix` via artifact) so every job stays well below the hosted-runner timeout.

---

## 8. `R5a` Implementation Specification (Not Yet Authorized)

1. **Proposed source changes:** `makefile` (`cmix_neural_r5a`), `src/transformer.h` (`NEURAL_Z3`), `src/tf1/tf1_z3.cpp` (`NEURAL_Z3` guard + `Quelle()` returning `-1` + `s < 0` caller guards), `src/tf1/tf1_engine.cpp` (`#if !NEURAL_TF1_ONLY || NEURAL_Z3` calling `s.z3->Observe((unsigned char)token, doc_break)` and `if (at_separator) s.z3->PageEnd(false)`).
2. **Compile-time flags:** `-DNEURAL_HARNESS=1 -DNEURAL_TF1_ONLY=1 -DNEURAL_FASTWEIGHTS=1 -DNEURAL_BITLSTM=1 -DNEURAL_BITLSTM_ALPHA_HALF=1 -DNEURAL_Z3=1`.
3. **Call ordering:** `Step()` updates `s.window` → computes `at_separator` & `doc_break` → `s.z3->Observe((unsigned char)token, doc_break)` → `if (at_separator) s.z3->PageEnd(false)` → `TakePrefix()` + `Feed(inserted=true)` when `!last_of_piece`.
4. **Empty-index behavior:** `Quelle()` returns `-1` when `s_ab_.empty() || a < s_ab_[0] || a >= s_lauf_ab_`; `WaehleK()` skips `s <= 0`; `BuildPrefixNow()`/`QuelleZaehlen()` guard `s < 0`.
5. **Unit-test cases:** All 6 cases in Section 4.3 (empty-index, pre/post bounds, title lengths `0..65`, `tl==0`, synthetic 2-page `[[link]]` roundtrip, causality guard).
6. **Encoder/decoder symmetry:** `Observe`, `PageEnd(false)`, `BuildPrefixNow`, `WaehleK`, `TakePrefix`, and `Feed(inserted=true)` depend exclusively on previously coded/decoded stream tokens (`pos_`, `tail_`, `file_`, `s_ab_`), executing identically on `-c` and `-d`.
7. **Expected overhead:** `~18–25 MiB` RSS (`10–19 MB`), `~6–12 MB` `tmpfile()` disk, and `[Unknown]` runtime overhead from `tmpfile()` I/O + `TF1` `Feed()` prefix tokens.
8. **Failure modes & rollback:** Compile-time `#error` on flag mismatch; runtime rollback is `NEURAL_Z3=0` (or `cmix_neural_r4`), restoring exact `R4` parity.
9. **Minimum pre-10 MB test sequence:** (1) Hardened CI workflow, (2) 6 `CoderZ3` C++ unit tests, (3) `R5a` build + `NEURAL_Z3=0` parity check, (4) synthetic 2-page `[[link]]` `-c`/`-d` roundtrip, (5) `100 KB` & `1 MB` `enwik8` determinism (`Run A == Run B`) & `-d` roundtrip.
10. **Authorization criteria:** All 5 pre-10 MB steps pass with `0` UB/sanitizer errors, `0` swap, and `archive.cmix` SHA-256 repeatability.

---

## 9. Completion Criterion Answer

> **Can `CoderZ3` be activated in `R4` without duplicating or corrupting page-boundary state, and can it construct semantically valid causal prefixes from raw `enwik8` tokens?**

- **Page-boundary state:** **Yes (`[Inference]` from `[Source-verified fact]`).** Re-enabling the single `if (at_separator) s.z3->PageEnd(false)` at `tf1_engine.cpp:554` immediately after `s.z3->Observe((unsigned char)token, doc_break)` does not duplicate any call and keeps `pos_`, `article_start_`, and `s_lauf_ab_` synchronized, provided `Quelle()` is hardened to return `-1` instead of `__builtin_unreachable()`.
- **Semantically valid causal prefixes from raw `enwik8` tokens:** **Conditionally yes when `dictionary/english.dic` is used, but unverified for actual prefix retrieval (`[Observed diagnostic result]` / `[Unknown]`).** On `enwik8_100kb.dat` and `enwik8_1mb.dat` with `english.dic`, `SeparatorIndices()` cleanly detects `18/18` and `171/171` real article boundaries (`0` overlaps, `0` false positives) and `CoderZ3` indexes `660` / `8,224` `[[links]]`. However, because `100 KB` and `1 MB` `enwik8` prefixes had `ment_empty == 100%` (`0` cross-article prefix hits) and `dict=NONE` yields `0` separator matches, actual end-to-end `WaehleK()` / `Quelle()` / `TakePrefix()` behavior and compression delta on `enwik8` remain **`[Unknown]`** until tested on a synthetic 2-page fixture and `10 MB` (with `english.dic`) in hardened CI.
