# TASK013 — Competitive Architecture Reconstruction: Gate/Z3 Assessment & Research Plan

**Programme:** Hutter Prize — Competitive Architecture Research  
**Assignment:** Gate / Z3 Architecture Reconstruction & Feasibility Assessment  
**Research Branch:** `research/neif2-task012-history`  
**Worktree:** `E:\compress-neif2-task012-history`  
**Mode:** Read-only investigation (no source, patch, or workflow edits; no large benchmark runs)  

> **Epistemic Tagging Legend:** Every major claim in this report is explicitly tagged as one of:
> - `[Source-verified fact]` — Directly observed in source files, patches, workflows, or repository state inspected in this session.
> - `[Experimentally verified result]` — Directly observed in committed experimental reports from completed runs.
> - `[Inference]` — Logical consequence derived directly from source-verified facts.
> - `[Hypothesis]` — Plausible compression, runtime, or architectural expectation requiring experimental verification.
> - `[Unknown]` — Not determinable from available source or experimental evidence.

---

## 1. Executive Findings

1. **Gate (`CoderGate`) and Z3 (`CoderZ3`) are not standalone plug-and-play modules; they are tightly coupled to the full `enwik9` `-e` preprocessing/reordering pipeline.** `[Source-verified fact]`  
   In upstream `cmix-neif 2.0`, `CoderGate`, `CoderPrompt`, and `CoderZ3` assume that `metablock::mk`, `redirect_table::tab`, `alias_table::tab`, `rule_view`, `census_title`, `census_block`, and `enwik9`-specific article/page numbering are active. `[Source-verified fact]`
2. **Naively re-enabling Gate or Z3 in `R4` (`AUX_BUILD=1` `-c`/`-d` prefix mode) causes deterministic aborts or undefined behavior.** `[Inference]`  
   - Enabling `CoderGate` while `MetablockInert() == true` (`src/runner.cpp:207-211, 527`) leaves `metablock::mk.Offen() == false`, which triggers `G1Fail("E215 %llu", st_.tokens)` unconditionally at token `4097` (`src/tf1/tf1_gate.cpp:109-111`). `[Source-verified fact]` / `[Inference]`
   - Enabling `CoderZ3` without `PageEnd()` (`src/tf1/tf1_z3.cpp:517-529`, `src/tf1/tf1_engine.cpp:554`) leaves `s_ab_` empty, causing `CoderZ3::Quelle()` to hit `__builtin_unreachable()` at `src/tf1/tf1_z3.cpp:543`. `[Source-verified fact]` / `[Inference]`
   - Enabling `CoderPrompt` without `NEURAL_TF1_ONLY` stubs activates hardcoded `enwik9` page ranges (`page_ < 71148` in `ImRedirectBlock()`, `kVon..kBis` starting at `71184` in `BlockZeile()`, and 4 forced-byte `ZwangByte()` ranges at `220685..235499`) that misalign or corrupt non-reordered `enwik8` prefixes (`src/tf1/tf1_prompt.h:167-170`, `src/tf1/tf1_prompt.cpp:617-655`). `[Source-verified fact]` / `[Inference]`
3. **Z3 (`MentionIndex` + `CoderZ3`) can be isolated and adapted for `-c`/`-d` prefix mode via a clean Compatibility Layer (Approach B), whereas `enwik9`-specific `CoderPrompt` page tables and `CoderGate` metablock rules should remain disabled or stubbed for `enwik8` prefix runs.** `[Inference]`  
   Specifically, `CoderZ3` only needs: (a) a stream-consistent `PageEnd(false)` trigger at `SeparatorIndices()` (`at_separator`), (b) `Z3` byte-to-token observation (`Observe`), and (c) safe bounds handling in `Quelle()` when `s_ab_` is empty (e.g., before the first separator). `[Inference]`
4. **Memory overhead of Z3 is bounded and safe within both GitHub Actions (`16 GiB` RAM) and our `7.00 GiB` WSL2 abort gate for `10–100 MB` prefixes.** `[Inference]`  
   `MentionIndex::head_` allocates `16 MiB` (`1 << 22` x `4 B`) and `entries_` starts at `512 KiB` (`1 << 16` x `8 B`, doubling via `mremap` up to `128 MiB` virtual / `~79.2 MiB` used at `enwik9` scale). Combined with `TASK012E9` peak `VmRSS` of `5,769,296 KiB` (`5.502 GiB`) under Option 3 (`64 -> 128 MiB` PPMd), adding Z3 leaves `> 1.2 GiB` headroom below `7.00 GiB` on prefix workloads. `[Source-verified fact]` / `[Experimentally verified result]` / `[Inference]`
5. **The existing CI workflow (`.github/workflows/neif2-benchmark.yml`) is a minimal prototype and is NOT yet ready for rigorous Gate/Z3 ablation or determinism auditing.** `[Source-verified fact]`  
   It lacks input validation, HTTPS/checksum verification for `enwik8.zip`, `set -o pipefail` safety, `archive.cmix` SHA-256 comparison across runs/variants, intra-variant repeat runs, per-phase cleanup, and resource/swap telemetry beyond `/usr/bin/time -v`. `[Source-verified fact]`

---

## 2. Repository & Source Provenance

| Artifact / Repository | Verified Location | Verified State / Commit / Hash | Epistemic Tag |
|---|---|---|---|
| Research worktree | `E:\compress-neif2-task012-history` | Branch `research/neif2-task012-history`, HEAD `f7b070fe269b85084d2ce221e2c7044a2a4c76b0` (clean working tree) | `[Source-verified fact]` |
| Official upstream source | `/root/cmix-neif-2.0-src/` (WSL) | Commit `35d1957a5074db802fc134126afc77b76d931761` (clean working tree; `607/607` equivalence to `cmix-neif-2.0.tar.gz`) | `[Source-verified fact]` |
| Upstream tarball SHA-256 | `.github/workflows/neif2-benchmark.yml:40` | `62da32b97f9909ce5f2d4988a84e1b9cfbff4c9947538cbc6659a2915b024874` | `[Source-verified fact]` |
| Current neural baseline (`R4`) | `competitive_architecture_research/neural_*.patch` | `NEURAL_HARNESS=1`, `NEURAL_TF1_ONLY=1`, `NEURAL_FASTWEIGHTS=1`, `NEURAL_BITLSTM=1`, `NEURAL_BITLSTM_ALPHA_HALF=1` | `[Source-verified fact]` |
| Latest end-to-end baseline (`TASK012E9`) | `TASK012E9_ARCHIVE_NEUTRALITY_REPORT.md`, `TASK012E9_LIVE_RESIZE_REPORT.md` | `19,000,000 B` `enwik8` prefix (`04a89cc4...`): `2,266,554 B` output (`721b75e9...`), Option 3 `64 -> 128 MiB` resize at `dyn_uhr=11,470,336`, peak `VmRSS = 5,769,296 KiB` (`5.502 GiB`), `0` swap | `[Experimentally verified result]` |

---

## 3. Architecture Reconstruction

### 3.1 `CoderGate` (`src/tf1/tf1_gate.h`, `src/tf1/tf1_gate.cpp`, `src/transformer_gate_ctx.h`)

`CoderGate` is a deterministic finite-state automaton that classifies every stream token into one of 6 zones (`tf1_gate.h:24-32`) and exports global state via `tf_gate::ctx` (`zone`, `masked`, `pages` in `transformer_gate_ctx.h:6-14`, `tf1_gate.cpp:18`): `[Source-verified fact]`

- **Zones:** `kZoneNone (0)`, `kZoneKopfrest (1)`, `kZoneCmtidx (2)`, `kZoneHdrblock (3, static_assert == 3 for bit_head.cpp)`, `kZoneDict0 (4)`, `kZoneTitelmask (5)`. `[Source-verified fact]`
- **Feeding Predicate (`ZoneFeeds(int z)`):** Returns `true` **only** for `kZoneNone` and `kZoneTitelmask` (`tf1_gate.h:37-39`). All other active zones (`kZoneHdrblock`, etc.) set `gate_masked = true`, which **skips `TF1` `Feed(token)`** (leaving the transformer KV cache and position untouched) and forces `tf1_slot_->SetProbsNeutral()` + `FwSetNeutral()` in `Predictor::Perceive()` (`tf1_engine.cpp:557-560`, `predictor.cpp:1766-1776`). `[Source-verified fact]`
- **Two-Phase State Machine (`G1Observe`, `tf1_gate.cpp:70-205`):**
  1. **Pre-`mf_raus_` Metablock Phase (`71-114`):** Expects `metablock::mk` (`ImTextanfang()`, `TaSchliesstLetzten(0x0B)`, `SchliesstMit(0x0A)`, `Fertig()`, `Offen()`). If `!metablock::mk.Offen() && st_.tokens > 4096`, it **aborts** via `G1Fail("E215 %llu", st_.tokens)` (`tf1_gate.cpp:109-111`). `[Source-verified fact]`
  2. **Post-`mf_raus_` Article Phase (`120-205`):** Scans for the 8-token article separator `kAnker = { 0x0b, 0x0b, 0x28, 0x1a, 0xaf, 0x68, 0x2a, 0x08 }` (`tf1_gate.cpp:21-22`), increments `ctx.pages`, enters `kTitle` (`kZoneTitelmask` until `0x08`), and detects pure-digit metadata lines (`0x1b..0x24`) to enter `kHdr` (`kZoneHdrblock`). `[Source-verified fact]`

### 3.2 `CoderZ3` & `MentionIndex` (`src/tf1/tf1_z3.h`, `src/tf1/tf1_z3.cpp`)

`CoderZ3` implements cross-article link/mention retrieval (`MentionIndex`) to inject prior context prefixes into `TF1` at article title completion: `[Source-verified fact]`

- **Token Stream Storage:** Opens an anonymous `tmpfile()` (`file_`, `tf1_z3.cpp:310-311`) with a `64 KiB` write buffer `wbuf_[1 << 16]` and `pwrite()`/`pread()` access (`tf1_z3.cpp:325-347`) to store the token history on disk rather than RAM. `[Source-verified fact]`
- **Anchor Indexing (`MentionIndex`, `tf1_z3.h:92-125`, `tf1_z3.cpp:66-134`):** Indexes `kLinkOpen` (`0x31`) tokens at `pos_ - 6` (`back = kIndexKeyTokens + 2 = 6`) when `!OhneTitel(t + 1)` (`tf1_z3.cpp:481-491`). Each 64-bit entry packs position (`30` bits), chain link (`24` bits), fifth token (`8` bits), and fold tag (`2` bits). `[Source-verified fact]`
- **Prefix Injection (`BuildPrefixNow`, `tf1_z3.cpp:349-456`):** When `TitleEnd()` (`0x08`) closes `in_title_` (opened by `piece_end`) and total title length is in `[3, 64]`, it queries `index_`, selects chunks via `WaehleK()` (`tf1_z3.cpp:675-741`), looks up source page titles via `Quelle(a)` -> `QuelleTitel()` (`tf1_z3.cpp:533-578`), and sets `have_prefix_ = true`. `Tf1Engine::Step()` (`tf1_engine.cpp:680-696`) feeds `z3->TakePrefix()` into `TF1` when `!PriorNext()`. `[Source-verified fact]`
- **Hard Invariant in `Quelle()` (`tf1_z3.cpp:533-545`):** Binary-searches `s_ab_` (populated only by `PageEnd()`). Executes `__builtin_unreachable()` at line `535` if `a >= s_lauf_ab_` and at line `543` (`if (lo == 0)`) if `s_ab_` is empty or `a < s_ab_[0]`. `[Source-verified fact]`

### 3.3 `CoderPrompt` (`src/tf1/tf1_prompt.h`, `src/tf1/tf1_prompt.cpp`)

`CoderPrompt` injects structural `#` prompts (`TakeSeitenVorblock`, `TakePre`, `TakePost`), tracks `g1_preamble_`, and performs `enwik9`-specific routing: `[Source-verified fact]`

- **Hardcoded `enwik9` Page Tables:** `ImRedirectBlock()` checks `page_ < 71148` (`tf1_prompt.h:167-170`); `BlockZeile()` checks 193 disjoint `page_` ranges starting at `71184` (`tf1_prompt.cpp:617-639`); `ZwangByte()` forces deterministic bytes (bypassing arithmetic coding via `Predictor::Tf1ZwangByte()`, `runner.cpp:600`) for 4 `page_` ranges in `220685..235499` (`tf1_prompt.cpp:641-655`). `[Source-verified fact]`
- **External Table Dependencies:** `ScanRedirectPage()` queries `redirect_table::tab.Seite(page_)` (`tf1_prompt.cpp:338-355`); `BuildPrompt()` queries `alias_table::tab.Kandidaten()`, `rule_view::Titel`, `census_title::zusatz`, and `census_block::K1Text()` (`tf1_prompt.cpp:247-324`). `[Source-verified fact]`

---

## 4. Source-Level Dependency Map

```
runner.cpp (MetablockInert() == true under AUX_BUILD / BlobForm)
  ├── skips metablock::mk.Byte(c) [runner.cpp:527]
  │     ├── CoderGate::G1Observe() -> FAILS E215 at token 4097 [tf1_gate.cpp:109-111]
  │     └── ppmd.cpp MetaSchnitt()/ZeileSchnitt() -> never fires [ppmd.cpp:190-206]
  │
  └── Tf1Engine::Step() [tf1_engine.cpp:422-720]
        ├── rule_view::Byte(), redirect_table::tab.Byte(), alias_table::tab.Byte() [511-515]
        ├── at_separator (memcmp == SeparatorIndices(), len 8) [520-521]
        │     ├── CoderPrompt::InRedirect() -> redir_merge / PageBoundary() [523-528, 564]
        │     ├── CoderZ3::PageEnd(redirect) -> populates s_ab_, s_tl_, s_zi_ [554]
        │     └── CoderPrompt::TakeSeitenVorblock() -> "#rd\n" / BlockZeile() / CensusZeile() [697-717]
        ├── CoderZ3::Observe(token, piece_end) -> indexes kLinkOpen, builds prefix at TitleEnd() [539-553]
        │     └── CoderZ3::Quelle(a) -> REQUIRES s_ab_ non-empty (else __builtin_unreachable at 543)
        ├── CoderGate::Observe(token) -> updates tf_gate::ctx.{zone, masked, pages} [557-560]
        │     ├── ContextManager::UpdateTf1Gate() -> tf1_gate_ctx1 [context-manager.cpp:231-233]
        │     ├── Predictor::AddMixers(1, tf1_gate_ctx1) & KtxSelect() & Lx1TfConf() [predictor.cpp:240,324,330]
        │     ├── Predictor::Perceive() -> GateMasked() => TF1/FW SetProbsNeutral() [predictor.cpp:1766-1776]
        │     └── bit_head::Adjust() -> Slot 0->1 (zone==3u) ->2 (pages>=143227u) [bit_head.cpp:962-969]
        └── CoderPrompt::Observe(token, last_of_piece) -> TakePre() / TakePost() [562-696]
```
*(All symbol relationships above are `[Source-verified fact]`.)*

---

## 5. CMIX Compatibility Analysis (`R4` + Option 3 Baseline)

| Subsystem in `R4` (`AUX_BUILD=1`, `-c`/`-d`) | Interaction with Gate | Interaction with Z3 | Compatibility Verdict |
|---|---|---|---|
| **Tokenizer (`WRT + IP`, `208` vocab)** | Gate expects `0x08` (`\n`), `0x09` (`\t`), `0x1b..0x24` (digits), and `kAnker` (`SeparatorIndices()`). Non-reordered `enwik8` prefixes use the same `208` token vocabulary, but lack `Text Start` and `metablock::mk` headers. `[Source-verified fact]` | `CoderZ3` operates on the `208`-token stream, detects `kLinkOpen` (`0x31`), `TitleEnd()` (`0x08`), and `SeparatorIndices()`. `[Source-verified fact]` | **Z3 compatible** if `PageEnd()` is driven by `at_separator`; **Gate incompatible** in pre-`mf_raus_` phase without `metablock::mk` bypass. `[Inference]` |
| **`TF1` Backbone (`model_opt.cpp`)** | Gate masks `Feed(token)` (`gate_masked = true`) during `kZoneHdrblock`, preventing KV-cache pollution on headers. `[Source-verified fact]` | Z3 injects `TakePrefix()` tokens directly via `Feed()` before article body tokens. `[Source-verified fact]` | **Both architecturally compatible** with `TF1` `Feed()`, provided Encoder and Decoder execute identical `Feed()` sequences. `[Inference]` |
| **`FastWeights` (`fw_update`, `FwRow`)** | When `GateMasked()` is true, `FwSetNeutral()` is called (`predictor.cpp:1774`). `[Source-verified fact]` | Z3 prefix tokens are not coded stream tokens, so `fw_update()` only runs on coded stream tokens (`tf1_engine.cpp:488-490`). `[Source-verified fact]` | **Compatible**, provided `FwSetNeutral()` vs `FwSetOff()` parity is preserved. `[Inference]` |
| **`BITLSTM` (`bit_head.cpp`)** | **Critical coupling:** `R4` forces `s.slot = 1` and `#if !NEURAL_BITLSTM` disables `NextSlot()` (`neural_bitlstm.patch:82,91-99`). If Gate were enabled with `NextSlot()` active, `tf_gate::ctx.zone == 3u` would trigger Slot 0->1, and `pages >= 143227u` would trigger Slot 1->2. `[Source-verified fact]` | No direct dependency on Z3 (Z3 only affects `TF1` hidden state `LastHidden()` and probs). `[Source-verified fact]` | **R4 Slot-1 lock must be preserved** during isolated Z3 testing so `BITLSTM` slot transitions do not confound Z3 attribution. `[Inference]` |
| **`Mixer` / `SSE` (`predictor.cpp`)** | `AddMixer(1, tf1_gate_ctx1)` and `Lx1TfConf()` branch on `tf_gate::ctx.zone`. `[Source-verified fact]` | No direct Mixer context dependency; Mixer sees improved `TF1`/`FW` predictions. `[Source-verified fact]` | **Compatible.** `[Inference]` |
| **`PPMd` (Option 3 `64 -> 256 MiB`)** | `PPMd` `MetaSchnitt()`/`ZeileSchnitt()` depend on `metablock::mk`, which stays inert in `-c`/`-d` (`MetablockInert() == true`). `[Source-verified fact]` | `CoderZ3` uses `tmpfile()` + `mmap` (`16 MiB` `head_` + growing `entries_`), completely disjoint from `PPMd`'s `RssShmem` pool (`64 -> 256 MiB`). `[Source-verified fact]` | **Compatible**; `Z3` anonymous `mmap` counts toward `fremd_kib` (non-PPMd RSS) in Option 3's `DYN_KLEMME_KIB` check, well within `6.50 GiB`. `[Inference]` |
| **Archive / Decompressor (`-c`/`-d`)** | Must run identical deterministic state transitions on encode and decode. `ZwangByte()` in `CoderPrompt` alters the coded bitstream! `[Source-verified fact]` | `CoderZ3` state depends purely on previously decoded/encoded tokens (`causal`). `[Source-verified fact]` | **Z3 is encoder/decoder symmetric** if fed identical causal tokens; `ZwangByte()` must remain OFF in `-c`/`-d`. `[Inference]` |

---

## 6. Integration Alternatives & Tradeoffs

We evaluate three candidate integration architectures:

- **Approach A — Direct Component Adaptation:** Re-enable `CoderGate`, `CoderPrompt`, and `CoderZ3` directly by editing upstream `G1Observe()`, `CoderPrompt`, and `CoderZ3` to tolerate missing `metablock` / `redirect_table` / `enwik9` pages.
- **Approach B — Compatibility Layer (Prefix-Harness Adapter):** Keep `enwik9`-specific `CoderPrompt` (`FesteArme()`, `ZwangByte()`, `BlockZeile()`) and pre-`mf_raus_` `CoderGate` metablock rules disabled under a new compile flag (e.g., `NEURAL_Z3=1` / `NEURAL_GATE_BODY=1`), and add a thin causal adapter in `Tf1Engine::Step()` + `CoderZ3` (`at_separator` -> `PageEnd(false)`, `s_ab_` empty-guard in `Quelle()`, optional body-only `CoderGate` `kTitle`/`kBody` tracking).
- **Approach C — Independent Architectural Stage:** Re-implement a standalone `MentionIndex` / gating module outside `src/tf1/` or wait until full `-e` `enwik9` preprocessing (`reorder()`, `metablock`, `redirect_table`) is enabled.

### Comparison Matrix

| Criterion | Approach A: Direct Adaptation | Approach B: Compatibility Layer (Recommended) | Approach C: Independent Stage |
|---|---|---|---|
| **1. Correctness Risks** | **High:** Modifying `G1Observe()` and `CoderPrompt` in-place risks silently breaking upstream `-e` `enwik9` equivalence or activating `enwik9` page tables (`71148`, `220685..235499`) on `enwik8` prefixes. `[Inference]` | **Low:** Preserves upstream `-e` behavior untouched behind `#if` guards; isolates `Z3` and body-only `Gate` from `metablock`/`redirect_table`/`census` dependencies. `[Inference]` | **Medium:** Duplicating `MentionIndex` risks diverging from upstream `0x31` indexing and `WaehleK()` chunk selection; deferring until `-e` blocks prefix progress. `[Inference]` |
| **2. Encoder/Decoder Symmetry** | **Fragile:** `ZwangByte()` bypasses arithmetic coding; any page-count mismatch breaks `-d`. `[Inference]` | **Strong:** `Z3` (`Observe`, `PageEnd(false)`, `TakePrefix`) is strictly causal over coded tokens; `ZwangByte()` remains OFF. `[Inference]` | **Strong** if causal, but requires re-verifying all corner cases already solved in `tf1_z3.cpp`. `[Inference]` |
| **3. Determinism** | Deterministic if single-threaded, but `tmpfile()` / `pwrite()` / `mmap` paths must remain deterministic. `[Source-verified fact]` | Deterministic; identical `CoderZ3` `tmpfile()` + `MentionIndex` logic as upstream. `[Inference]` | Deterministic, assuming no hash/seed differences. `[Inference]` |
| **4. Memory Impact** | `Z3` (`~17–144 MiB`) + `redirect_table`/`alias_table` if enabled. `[Source-verified fact]` | `Z3` only: `16 MiB` `head_` + `512 KiB..128 MiB` `entries_` + `~2.25 MiB` `s_ab_`/`s_tl_`/`s_zi_` + `64 KiB` `wbuf_`. `[Source-verified fact]` | Similar `~17–144 MiB` if using `MentionIndex` design. `[Inference]` |
| **5. Runtime Overhead** | Extra `tmpfile()` I/O + `MentionIndex` lookups + `TF1` `Feed()` steps on injected prefixes (and `Gate` masking saves `TF1` steps on headers). `[Source-verified fact]` | `Z3` `Observe()` + `BuildPrefixNow()` + `TF1` `Feed()` for injected prefix tokens (expected modest % increase in `TF1` tokens). `[Inference]` | Same `TF1` prefix-token overhead plus adapter glue. `[Inference]` |
| **6. Integration Complexity** | **High** (touches `metablock`, `rule_view`, `redirect_table`, `alias_table`, `census`, `prompt`, `gate`, `z3`). `[Source-verified fact]` | **Low–Medium** (localized to `tf1_engine.cpp`, `tf1_z3.cpp`, `makefile`, `transformer.h`, and optionally `tf1_gate.cpp` post-`mf_raus_` path). `[Inference]` | **High** (re-implementing `MentionIndex` + `WaehleK`) or **Blocked** (waiting for `>=16 GiB` `-e` pipeline). `[Inference]` |
| **7. Testing Requirements** | Full `-e` + `-c`/`-d` matrix across `enwik8` and `enwik9`. `[Inference]` | Unit tests (`Quelle()` empty/boundary, `Observe`/`PageEnd`), `100 KB` -> `1 MB` -> `10 MB` -> `19 MB` CI ablation (`R4+Z3` vs `R4`), `-c`/`-d` roundtrip. `[Inference]` | Same full suite plus unit validation of new `MentionIndex` implementation. `[Inference]` |
| **8. Expected Compression Benefit & Uncertainty** | `[Unknown]` on `enwik8` `-c` prefixes without `-e` reordering. `[Unknown]` | `[Hypothesis]` Modest-to-meaningful `TF1` gain on `>=10 MB` `enwik8` prefixes where cross-article `[[links]]` (`0x31`) recur; near-zero at `<=1 MB` due to sparse article overlap. Exact byte delta is `[Unknown]`. | Same `[Unknown]` byte delta until measured. `[Unknown]` |

**Recommendation:** Adopt **Approach B (Compatibility Layer)** in two decoupled increments:
1. **Increment 1 (`R5a`: `NEURAL_Z3` only):** Enable `CoderZ3` in `-c`/`-d` prefix mode via `at_separator` -> `PageEnd(false)` and a safe `Quelle()` empty-guard, keeping `CoderPrompt` and `CoderGate` OFF (`zone = kZoneNone`). `[Inference]`
2. **Increment 2 (`R5b`: Body-only `CoderGate`):** Optionally test post-`mf_raus_` `CoderGate` (`kTitle`/`kHdr` via `kAnker`) if `enwik8` prefixes contain header/digit blocks that benefit from `TF1` masking, while keeping `BITLSTM` Slot 1 locked (`NEURAL_BITLSTM=1`) to isolate the effect. `[Inference]`

---

## 7. Memory & Runtime Resource Model

### 7.1 `CoderZ3` Memory Breakdown (Source-Verified)

| Component | Allocation Mechanism | Initial / Prefix Size (`10–100 MB`) | Full `enwik9` Max | Source Citation |
|---|---|---|---|---|
| `MentionIndex::head_` | `mmap(MAP_PRIVATE \| MAP_ANONYMOUS \| MAP_NORESERVE)` | `16 MiB` (`1 << 22` x `4 B`, pages faulted as buckets fill) | `16 MiB` | `tf1_z3.cpp:71-76, 99` `[Source-verified fact]` |
| `MentionIndex::entries_` | `mmap` -> `mremap(MREMAP_MAYMOVE)` doubling from `1 << 16` | `512 KiB` initial; `~2–16 MiB` for `10–100 MB` prefixes (`[Inference]`) | `128 MiB` virtual (`~79.2 MiB` used at `~9.9M` anchors) | `tf1_z3.h:88-91`, `tf1_z3.cpp:77-82, 93-100` `[Source-verified fact]` |
| `s_ab_`, `s_tl_`, `s_zi_` | `std::vector` (`reserve(1 << 18)` on `s_ab_`, `s_tl_`) | `~1.25 MiB` reserved (`1 MiB` + `256 KiB`) + small `s_zi_` | `~2.25 MiB` at `~250k` pages | `tf1_z3.h:339-343`, `tf1_z3.cpp:522` `[Source-verified fact]` |
| `wbuf_`, `scratch_`, `prefix_`, `q_seite_` | Fixed array / reserved `std::vector` | `~69 KiB` | `~69 KiB` | `tf1_z3.h:313-348` `[Source-verified fact]` |
| `file_` (`tmpfile()`) | Unlinked temp file (`pwrite`/`pread`) | On disk (`~0.62x` input bytes, e.g. `~6–62 MB` disk) | On disk (`~550 MB` disk) | `tf1_z3.cpp:310-311, 325-347` `[Source-verified fact]` |
| **Total `CoderZ3` RAM** | — | **`~18–34 MiB` RSS** `[Inference]` | **`~98–146 MiB` RSS** `[Inference]` | — |

### 7.2 Combined `R4 + Option 3 + Z3` Envelope

- **Observed `R4 + Option 3` (`TASK012E9`, `19 MB`):** Peak `VmRSS = 5,769,296 KiB` (`5.502 GiB`), `RssShmem = 131,072 KiB` (`128 MiB`), `0` swap. `[Experimentally verified result]`
- **Projected `R4 + Option 3 (up to 256 MiB) + Z3` (`10–100 MB`):**
  - Base (`TF1` + classical + `128–256 MiB` `PPMd`): `~5.50–5.63 GiB` `[Inference]`
  - `+ Z3` (`~18–34 MiB`): **`~5.52–5.67 GiB` peak RSS** `[Inference]`
  - Margin vs WSL2 `7.00 GiB` abort gate: **`~1.33–1.48 GiB` headroom** `[Inference]`
  - Margin vs GitHub Actions `ubuntu-latest` (`16 GiB` RAM): **`> 10 GiB` headroom** `[Inference]`
- **Runtime Overhead:** `[Unknown]` quantitatively; qualitatively adds `O(tokens)` `tmpfile()` buffered writes, `kLinkOpen` hash insertions, `BuildPrefixNow()` queries per article title, and `TF1` `Feed()` steps for injected prefix tokens (`<= ~256` tokens per eligible article). `[Source-verified fact]` / `[Inference]`

---

## 8. CI Workflow Audit (`.github/workflows/neif2-benchmark.yml`)

Line-by-line audit of `.github/workflows/neif2-benchmark.yml` (lines `1–96`): `[Source-verified fact]`

| # | Audit Dimension | Current State in `neif2-benchmark.yml` | Concrete Defect / Gap | Recommended Remediation |
|---|---|---|---|---|
| 1 | **Workflow triggers & inputs** (`L4-14`) | `workflow_dispatch` with `prefix_bytes` (string, default `"10000000"`) and `variants` (string JSON, default `'["opt3_diag","opt2"]'`). | No validation of `prefix_bytes` (empty, non-integer, `<= 0`, `> 100000000`) or `variants` against an allowlist. `[Source-verified fact]` | Add a `prepare` validation step rejecting non-numeric/`>100MB` `prefix_bytes` and unknown variant names before spawning matrix jobs. |
| 2 | **Source tarball fetch & verification** (`L38-41`) | Downloads `https://marwoelk.de/cmix-neif-2.0/cmix-neif-2.0.tar.gz` and verifies SHA-256 `62da32b9...`. | Good checksum check, but no retry/backoff on transient network failure and no `set -euo pipefail`. `[Source-verified fact]` | Add `curl --fail --show-error --retry 3 -L` and `set -euo pipefail`. |
| 3 | **Patch application & `-p` level** (`L43-66`) | Applies `neural_harness/tf1_only/fastweights/bitlstm` with `-p1`, then `neural_bitlstm_alpha05` and `ppmd_*` with `-p3`. | `-p3` relies on hardcoded `/root/...` path prefixes inside those patches; fragile if repo layout changes; no `--check` dry-run or git-apply cleanliness check. `[Source-verified fact]` | Normalize future patches to `-p1` or use `patch --dry-run` first; log exact applied patch SHA-256s into a provenance manifest. |
| 4 | **Build flags & toolchain** (`L31-36, 68`) | Installs `clang-18`, `lld-18`, `llvm-18`; builds `make CC=clang++-18 cmix_neural_r4 -j4`. | Hardcodes `-j4` instead of `$(nproc)`; no compiler version or binary SHA-256 recorded in artifacts. `[Source-verified fact]` | Capture `clang++-18 --version`, `nproc`, and `sha256sum cmix_neural_r4` into `provenance.json`. |
| 5 | **Corpus download & extraction** (`L70-72`) | `curl -sL http://mattmahoney.net/dc/enwik8.zip` -> `unzip -p ... | head -c ... > /tmp/enwik8_prefix.dat`. | **Critical:** Unencrypted HTTP (`http://`), **zero SHA-256 verification** of `enwik8.zip` or `enwik8_prefix.dat`, and without `pipefail` `unzip` failure is silently ignored (note: with `pipefail`, `unzip -p \| head -c` can fail on `SIGPIPE`, so extract or ignore `141` safely). `[Source-verified fact]` | Verify `enwik8.zip` SHA-256 (`sha256sum -c`), record `sha256sum /tmp/enwik8_prefix.dat`, and use safe extraction without silent truncation. |
| 6 | **Runner hardware & RAM telemetry** | None (`ubuntu-latest` assumed `16 GiB`, `4 vCPU`). `[Source-verified fact]` | No `nproc`, `lscpu`, `free -m`, `/proc/meminfo`, or `df -h` logged; no live `VmRSS`/`RssShmem`/`VmSwap` sampler (only `/usr/bin/time -v` end summary). `[Source-verified fact]` | Log host specs at job start and run a lightweight background `/proc/<pid>/status` + `df` sampler (`1–5 s` interval) alongside `/usr/bin/time -v`. |
| 7 | **Isolation & cleanup between `-c` and `-d`** (`L75-90`) | Runs `-c` and `-d` sequentially in the same `/tmp` directory (`/tmp/run_out`, `ppm.page`, `.c5` symlink). | No cleanup of `ppm.page` or temp files between `-c` and `-d`; decompression is not isolated from compression state. `[Source-verified fact]` | Run `-c` and `-d` in separate clean working directories (`work_comp/`, `work_dec/`) and verify `ppm.page` is removed cleanly. |
| 8 | **Determinism & intra-variant repeats** (`L81`) | Runs only **1** `-c` run per variant. `[Source-verified fact]` | Cannot detect non-determinism within a variant (e.g., `tmpfile()`/`mremap`/uninitialized memory). `[Inference]` | Support an optional `repeats` input (default `2` for determinism checks) and assert identical `archive.cmix` SHA-256 across repeats. |
| 9 | **Cross-variant archive neutrality** (`L91-96`) | Uploads only `stderr_*.txt` and `time_*.txt`. `[Source-verified fact]` | Does **not** upload `archive.cmix` (or its SHA-256/byte size), and has **no** downstream `compare` job (`needs: benchmark`) to verify cross-variant archive parity or delta. `[Source-verified fact]` | Upload `archive.cmix` (or `manifest.json` with byte count + SHA-256) per run and add a `summarize` job (`needs: benchmark`) that compares all variants and writes `$GITHUB_STEP_SUMMARY`. |
| 10 | **Timeout & concurrency limits** (`L21-22`) | `timeout-minutes: 350`, `fail-fast: false`. | `350 min` is near GitHub's `360 min` job limit; at `10 MB` (`~40 min` encode + `~40 min` decode) it fits, but `19–25 MB` with 2 repeats in one job would exceed `360 min`. `[Experimentally verified result]` / `[Inference]` | Shard repeats/encode/decode or variants across matrix jobs (using `actions/upload-artifact` between encode and decode) so each job stays well below `360 min`. |
| 11 | **Artifact retention & provenance** (`L91-96`) | `if: always()` uploads 4 `.txt` files per variant. | Missing `provenance.json` (git SHA, patch hashes, binary hash, input hash, output hash, peak RSS, exit codes). `[Source-verified fact]` | Emit and upload a structured `manifest.json` + CSV telemetry per matrix job. |

---

## 9. Risks & Unresolved Questions

1. **Z3 Gain on Non-Reordered `enwik8` Prefixes (`[Unknown]`):** Upstream Z3 was trained and tuned on `enwik9` with `reorder()`, `Text Start`, `redirect_table`, and `alias_table`. How much `steps_saved` / byte reduction Z3 alone (`R5a`) yields on raw `WRT+IP` `enwik8` prefixes (`1 MB`, `10 MB`, `19 MB`) is `[Unknown]`.
2. **TF1 Distribution Shift from Injected Z3 Prefixes (`[Hypothesis]`):** `.c5` weights were trained with both `Prompt` (`#` tags) and `Z3` prefixes. Injecting `Z3` prefixes without `Prompt` tags may either help `TF1` (if `Z3` `Q:`/`A:`-style link context matches) or mildly perturb `TF1`/`BITLSTM` calibration (`alpha=0.50`), requiring `alpha` re-check. `[Hypothesis]`
3. **Runtime Overhead of `Z3` `Feed()` Steps (`[Unknown]`):** On `19 MB` (`TASK012E9`), `R4` encode took `~7,388–7,963 s` (`~2.05–2.21 h`). If `Z3` adds significant `TF1` `Feed()` tokens, a single `19–25 MB` encode+decode job in GitHub Actions could approach the `360 min` limit unless encode and decode are split across jobs. `[Experimentally verified result]` / `[Inference]`
4. **Post-`mf_raus_` `CoderGate` Value on `enwik8` (`[Unknown]`):** Whether `enwik8` `10–25 MB` prefixes contain enough pure-digit metadata lines after `kAnker` to make body-only `CoderGate` (`kHdr` masking) worthwhile is `[Unknown]`.

---

## 10. Recommended Implementation Sequence & Staged GitHub Actions Plan

All execution below should run on **GitHub Actions (`ubuntu-latest`, `16 GiB` RAM)** with local machine reserved only for authoring/unit compilation:

1. **Stage 0 — CI Workflow Hardening (Pre-requisite):** Fix `.github/workflows/neif2-benchmark.yml` defects (HTTPS/SHA-256 `enwik8.zip`, `set -euo pipefail`, input validation, `provenance.json`, `archive.cmix` SHA-256 upload, encode/decode job split for `>10 MB`, and `summarize` parity job). `[Inference]`
2. **Stage 1 — Isolated Z3 Unit & Smoke Tests (`C++` harness, `< 1 min` in CI):**
   - Test `CoderZ3::Quelle()` empty-`s_ab_` guard, `PageEnd(false)` boundary indexing, `MentionIndex` `mremap` growth (`1 << 16` -> `1 << 18`), and `tmpfile()` `pwrite`/`pread` symmetry. `[Inference]`
3. **Stage 2 — `100 KB` & `1 MB` Integration + Roundtrip (`R5a = R4 + Option 3 + NEURAL_Z3`):**
   - Verify clean build, `0` crashes (`E215` / `__builtin_unreachable`), two identical `-c` runs (`Run A == Run B` SHA-256), and `-d` lossless roundtrip (`cmp -s`). `[Inference]`
4. **Stage 3 — `10 MB` (`enwik8`) Controlled Ablation (`R5a` vs `R4`):**
   - Measure exact byte delta (`R5a - R4`), wall time, `TF1` prefix token count, `Z3` `entries_` count, peak `VmRSS`, `RssShmem`, and `0` swap. `[Inference]`
5. **Stage 4 — `19 MB` (`enwik8`) Option 3 + `Z3` Scaling Check:**
   - Confirm `64 -> 128 MiB` PPMd live resize still fires cleanly alongside `Z3` `MentionIndex`, with separate encode/decode CI jobs to stay well under `360 min`. `[Inference]`
6. **Stage 5 — Decision Gate for `R5b` (Body-Only `CoderGate`) & `BITLSTM` `alpha` Re-check:**
   - Only if `R5a` passes determinism/roundtrip/memory gates and demonstrates positive or non-regressive compression, evaluate body-only `CoderGate` (`R5b`) or `256–512 MiB` scaled `SEMCACHE`. `[Inference]`

---

## 11. Explicit Acceptance Criteria for Next Phase (`R5a` Authorization Gate)

Before `NEURAL_Z3` (`R5a`) may be promoted to baseline or used for `>= 19 MB` runs, **all** of the following criteria must pass with recorded CI artifacts:

1. **Zero Upstream Regression:** Existing `R4 + Option 3` build and `10 MB` parity (`1,199,838 B` or verified `R4` baseline hash) remain unchanged when `NEURAL_Z3=0`. `[Inference]`
2. **Unit Safety:** `CoderZ3` unit tests pass with `0` sanitizer/UB errors on empty `s_ab_`, single-page, and multi-page inputs. `[Inference]`
3. **Deterministic Compression:** Two independent `-c` runs of `R5a` on `1 MB` and `10 MB` produce byte-identical `archive.cmix` SHA-256 hashes. `[Inference]`
4. **Lossless Decompression:** Independent `-d` job (clean directory, no shared `ppm.page` or temp files) restores input byte-identically (`cmp -s` exit `0`). `[Inference]`
5. **Resource & Memory Safety:** Peak `VmRSS <= 6.2 GiB` (`< 7.00 GiB` WSL2 ceiling) on `10 MB` and `19 MB`, `VmSwap == 0`, `RssShmem <= 256 MiB`, and encode wall time fits within `< 240 min` per CI job. `[Inference]`
6. **Measured Compression Attribution:** Exact byte delta (`R5a` vs `R4`) and `Z3` prefix injection counts are recorded at `1 MB` and `10 MB` before deciding on `R5b` (`Gate`) or `SEMCACHE`. `[Inference]`
