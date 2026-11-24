# Research Programme — Authoritative Decision Record

**Document ID**: `RP-DECISIONS-001`  
**Classification**: Authoritative Architectural & Forensic Decisions  
**Last Updated**: 2026-11-22  

---

## 1. Decision Status Taxonomy

- `ACCEPTED`: Formally approved, verified with evidence, and established as baseline policy.
- `REJECTED`: Falsified by evidence, mathematically disproven, or rejected due to prohibitive trade-offs.
- `UNDER_REVIEW`: Proposed architecture or hypothesis with evidence currently undergoing active evaluation.
- `DEFERRED`: Valid direction postponed pending prerequisites or resource availability.

---

## 2. Chronological Decision Log

### DEC-001: Historical Champion Provenance & Ledger Reconcilement
- **Date**: 2026-11-17
- **Status**: `ACCEPTED`
- **Context**: Prior conversational logs incorrectly cited a unified "EXP-189 Triple Crown Champion" (2,918 B / 19,247 B / 171,137 B).
- **Decision**: Formally separate the champions per tier based on primary JSON and SQLite evidence:
  - **Tier 1 (15 KB)**: EXP-184 (`exp/184-grand-synergy`, commit `256ea12`, **2,918 B**).
  - **Tier 2 (100 KB)**: EXP-167 (`exp/167-fw-dual`, commit `8b3bea6` / `9bd0628`, **19,247 B**).
  - **Tier 3 (1 MB)**: EXP-177 (`exp/177-layer0-context-expansion`, commit `65da35f` / `cd6e35f`, **171,137 B**).
- **Evidence**: `E:\compress\research_handoff\AUTHORITATIVE_BENCHMARK_LEDGER.md`, verified against Azure run summaries and raw artifacts.

### DEC-002: Rejection of Naive Structural Preprocessing on Tier 2
- **Date**: 2026-11-17
- **Status**: `REJECTED`
- **Context**: A reversible structural preprocessor reduced `enwik8_100kb` from 100,000 B to 98,470 B (-1,530 B raw reduction).
- **Decision**: Reject the structural preprocessor for production integration. Despite saving 1.53% raw bytes, CMIX compression regressed by **+62 bytes** (from 19,247 B to 19,309 B).
- **Rationale**: Replacing structural boilerplate with compact tokens severed high-order n-gram and neural context correlations in downstream models, proving that raw input reduction does not guarantee entropy reduction.
- **Evidence**: `E:\compress\research_handoff\TIER2_PREPROCESSOR_EVIDENCE_CLOSURE.md`.

### DEC-003: Proof of Shared-State Coupling in Historical EXP-195 `updateSen()`
- **Date**: 2026-11-18
- **Status**: `ACCEPTED`
- **Context**: Historical EXP-195 introduced `SentenceContext` (`sencxt`), but also altered the reset semantics of `worcxt1` inside `updateSen()`.
- **Decision**: Establish that historical EXP-195 gains were confounded by unintended mutations to existing baseline predictor state (`worcxt1` and `wshift`), violating causal isolation. Mode Alpha was commissioned to isolate `cmSen` strictly as an additive observer.
- **Evidence**: `research_output/PHASE_II_UPDATE_SEN_COUPLING_ADDENDUM.md`, `research_output/PHASE_II_EXP167_COMPATIBILITY_SPECIFICATION.md`.

### DEC-004: Falsification of Single-Buffer Wikitable Observer Markers (Candidates 1, 2, and 4)
- **Date**: 2026-11-21
- **Status**: `REJECTED`
- **Context**: Mode Alpha commit `32cfd2f` introduced boolean marker `obs_table_captured` and `obs_captured_wordcount` to prevent duplicate sentence capture when wikitable closures `|}` are encountered before line feeds `\n`.
- **Decision**: Reject Candidate 1 (`32cfd2f`), Candidate 2 (Intentional Exclusion / Semicolon Patch), and Candidate 4 (Snapshot-split).
- **Rationale**: Proved the **Fundamental Impossibility Theorem for Single-Buffer Markers**:
  - Baseline `worcxt` cannot be reset at `|}` without mutating EXP-167 predictions.
  - Therefore, at line feed `\n`, `worcxt` contains $[ \text{table row} \oplus \text{trailing prose} ]$.
  - Any single-buffer marker must either capture this hybrid (violating Invariant 1: No duplicate table capture into ordinary prose) or suppress capture entirely (violating Invariant 2: No unintended prose suppression).
  - Proved that `obs_captured_wordcount` is falsified by grammar mutations (adverb pruning, article-noun collapse, parenthesis scavenging, number merges).
- **Evidence**: `research_output/EXP167_MODE_ALPHA_TASK_2G_STATE_MACHINE_AND_RESOURCE_CLOSURE.md`.

### DEC-005: Adoption of Observer-Private Word Context (`obs_worcxt`) Architecture
- **Date**: 2026-11-21
- **Status**: `ACCEPTED` (Architecture Mandate for Phase III SentenceContext)
- **Context**: Resolving the single-buffer marker dilemma required decoupling sentence observation from the baseline predictor buffer.
- **Decision**: Mandate **Observer-Private Word Context (`obs_worcxt`)** as the sole authorized architecture for Mode Alpha:
  - Allocate a dedicated static `WordsContext obs_worcxt` (3,884 B static footprint) for the `cmSen` subsystem.
  - Baseline `worcxt` remains $100\%$ untouched, identical to EXP-167.
  - At `|}`, `obs_worcxt` flushes to `sencxtT.Update(&obs_worcxt)` and calls `obs_worcxt.Reset()`.
  - At `\n`, `.`, `;`, `obs_worcxt` flushes to `sencxt.Update(&obs_worcxt)` and resets.
  - Trailing prose following `|}` on the same line enters `obs_worcxt` cleanly with zero hybrid contamination and zero dropped sentences.
  - No boolean flags, no word-count heuristics, zero coupling.
- **Evidence**: `research_output/EXP167_MODE_ALPHA_TASK_2G_STATE_MACHINE_AND_RESOURCE_CLOSURE.md`, Section 5.

### DEC-006: Reconciled Memory Accounting & Hutter Prize RSS Feasibility
- **Date**: 2026-11-21
- **Status**: `ACCEPTED`
- **Context**: Conflicting reports claimed peak memory of 11,398 MiB, 11,915 MiB, and 12,374 MiB.
- **Decision**: Formally resolve memory accounting to 0.0 MiB error:
  - **Virtual Address Reservation (`VIRT`)**: **12,374.1 MiB (12.08 GiB)**.
  - **Startup Committed Allocation**: **9,915.1 MiB (9.68 GiB)** (the 11,915 MiB figure was a 2,000 MiB PPMd double-count).
  - **Touched Physical Memory on 100 KB**: **641.1 MiB** with 25 MiB CRT ($646.1\text{ MiB}$ with 30 MiB CRT).
  - **Hutter Prize Enforcement**: The official rules enforce Resident Set Size (RSS) via Linux cgroups (`memory.max`), not virtual address space. Virtual reservation $> 10\text{ GB}$ does not trigger OOM termination.
  - **Dynamic Map Capacity**: Under strict 10 GB ($9,536.74\text{ MiB}$), fixed allocations consume $4,404.5\text{ MiB}$, leaving $5,132.24\text{ MiB}$ for dynamic structures, permitting up to **63.95%** occupancy on `enwik9`.
- **Evidence**: `research_output/EXP167_MODE_ALPHA_TASK_2G_STATE_MACHINE_AND_RESOURCE_CLOSURE.md`, Section 4.

### DEC-007: Empirical Verification of Observer-Private Word Context (`obs_worcxt`) on Tier 1
- **Date**: 2026-11-22
- **Status**: `VALIDATED` (Advancement over EXP-167 Baseline)
- **Context**: The `obs_worcxt` architecture was implemented in isolated branch `research/obs-worcxt-proto` and compiled with MSVC 2022 AVX2 (`ENABLE_CMSEN=1`).
- **Baseline Reconciliation**:
  - The absolute lowest archive size recorded in `experiments/LEDGER.md` for Tier 1 is **2,918 B** by EXP-184. However, EXP-184 employed an overfitted corpus-calibrated dictionary (`dictionary/english.dic`) that regressed Tier 2 (+162 B) and Tier 3 (+905 B), and was rejected for canonical integration.
  - The universal baseline champion using the canonical dictionary across all tiers is EXP-167 at **2,922 B** (`test_15k.dat`) / **19,247 B** (`enwik8_100kb`).
  - `obs_worcxt` was evaluated strictly on the canonical-dictionary EXP-167 baseline (`a4595d4`), achieving **2,921 B** (-1 B improvement over EXP-167).
- **Empirical Findings**:
  - **Compressed Size**: **2,921 bytes** on `test_15k.dat` (archive SHA-256 `BAA644D6DFD293E1BCF6036EFFEEE04E556C42D1E3EB7B28102A68626A7FE45E`).
  - **Delta**: **-1 byte** improvement over the reigning EXP-167 baseline (2,922 B $\to$ 2,921 B).
  - **Lossless Verification**: Decompressed archive in 404.70 s; output SHA-256 matched the ground-truth fixture hash `A7C22EFF48842CE33DA9193B0DBFF2B5EDA5BD694BD7D515C11E288779706DD0` bit-for-bit ($100\%$ lossless round-trip).
  - **System Integrity**: Static memory addition was exactly 3,884 bytes ($0.00004\%$ of the 10 GB RSS ceiling), with zero causal feedback into existing predictors.
- **Evidence**: `research_worktrees/obs-worcxt-proto/scratch/decomp.log`, `research_program/prototypes/obs_worcxt_clean.patch`.

### DEC-008: Adoption of Prequential Scoring Simulation Engine for Horizon 2 RCPP
- **Date**: 2026-11-22
- **Status**: `ACCEPTED` (Standard Prequential Evaluation Methodology)
- **Context**: Evaluating non-local retrieval compression gains directly within full CMIX takes hours per run due to the massive neural mixer.
- **Decision**: Adopt the standalone offline prequential scoring engine (`eval_rcpp_prequential.py`) as the standard screening and calibration testbed for Horizon 2 (Retrieval-Conditioned Prediction):
  - Measures true prequential cross-entropy ($\Delta\text{Bits}$) using causal online stream prediction.
  - Demonstrated empirical gain of **-897.1 bytes** (8.72% gain) on `test_15k.dat` and **-3,086.6 bytes** (5.42% gain) on `enwik8_100kb` with sub-second execution times.
  - Filters out unpromising retrieval hyperparameters prior to expensive CMIX worktree integration.
- **Evidence**: `research_program/prototypes/eval_rcpp_prequential.py`, `RP-PROTO-001`.

### DEC-009: Adoption of Dual-Occupancy Hash Slot Architecture for Live RCPP
- **Date**: 2026-11-22
- **Status**: `VALIDATED` & `ADOPTED`
- **Context**: In online retrieval modeling, inserting the 16-mer that just completed into a single-occupancy hash table causes the next query at byte $t$ to match the immediate preceding prefix itself, rejecting legitimate historical matches.
- **Decision**: Mandate the **Dual-Occupancy Hash Architecture** (`[u32; 2]` per slot):
  - `entry[1]` stores the most recently observed occurrence; `entry[0]` stores the prior historical occurrence.
  - When querying at stream position $t$, if `entry[1] + 16 == t`, the engine identifies it as the query itself and smoothly falls back to `entry[0]`.
  - Proved $100\%$ precision with zero false self-matches.
  - Delivered **-647 B to -729 B per 100 KB** payload reductions across all tested Wikipedia partitions at $> 1.0\text{ MB/s}$ throughput with $100\%$ bit-exact lossless roundtrip decompression.
- **Evidence**: `research_program/evaluations/INV007_LIVE_RCPP_INTEGRATION_REPORT.md` (`RP-EVAL-002`).

### DEC-010: Validation of Adaptive Residual Modeling (ARM) as a Zero-Compute Secondary Correction Stage
- **Date**: 2026-11-22
- **Status**: `VALIDATED`
- **Context**: Primary context mixers exhibit residual autocorrelation and transition inertia across bit positions and structural boundaries.
- **Decision**: Formally validate **Adaptive Residual Modeling (ARM)**:
  - Modulates mixer logit $z_{\text{final}} = z_{\text{base}} + \Delta z(h_{\text{res}})$ conditioned on $(bpos, c_0, \text{sgn}(e_{t-1}))$.
  - Demonstrated empirical gain of **5,297.1 bits (-662.1 bytes, 1.69% gain)** on `enwik8_100kb` with only 304 active contexts ($< 2\text{ KiB}$ RAM) and $< 2\text{ ns}$ compute per bit.
  - Recommended for inclusion as a secondary stage in poly-algorithmic context mixers.
- **Evidence**: `research_program/evaluations/INV004_ARM_EMPIRICAL_EVALUATION_REPORT.md` (`RP-EVAL-003`).

### DEC-011: Resolution of ARM vs. APM Interaction Invariant
- **Date**: 2026-11-22
- **Status**: `ACCEPTED` (Theoretical & Empirical Invariant Resolution)
- **Context**: While isolated ARM evaluation against an uncalibrated 3-model mixer showed a 1.69% entropy gain, integrating ARM into Zenith (which contains a 256-context / 33-bin piecewise linear APM) regressed compression.
- **Decision**: Establish the **APM Absorption Invariant**:
  - The Adaptive Probability Map (APM) already conditions on the 256-state partially decoded byte prefix tree `curr_byte` (which implicitly encodes `bit_pos` 0..7 and intra-byte prefix bits).
  - Autocorrelation analysis proves that the residual on adjacent bit $e_{t-1}$ has negligible correlation ($R(1) \approx -0.009$) with intra-byte text character bits.
  - Therefore, APM already absorbs static context-conditioned linear error correction. Secondary residual modeling in engines possessing rich APMs must condition on inter-byte structure (lags 8 and 16) rather than adjacent bits.
- **Evidence**: `research_program/evaluations/inv004_arm_empirical_sweep_results.json`, `research_program/RESEARCH_LOG.md` (Entry 013).

### DEC-012: Adoption of Multi-Scale Retrieval-Conditioned Prediction (M-RCPP, $K_{\min} = 4$)
- **Date**: 2026-11-22
- **Status**: `VALIDATED RECORD BREAKING` (Architecture Reference for Zenith & Horizon 2)
- **Context**: RCPP was initially constrained to a fixed 16-mer threshold ($K_{\min}=16$), leaving frequent short repetitions unexploited.
- **Decision**: Mandate **Multi-Scale RCPP (M-RCPP)** with minimum retrieval threshold $K_{\min} = 4$:
  - Scaling $K_{\min} \to 4$ exploits the massive frequency of exact $4..12$-byte phrases ($> 65\%$ stream coverage) with $> 94.5\%$ empirical bit accuracy.
  - Leverages dual-occupancy FNV hashing and instant single-bit truncation on divergence.
  - Empirical results across 5 partitions:
    - Tier 1 (`test_15k.dat`): 5,447 B $\to$ **5,308 B** (-139 B, -2.55%).
    - Tier 2 (`enwik8_100kb`): 33,460 B $\to$ **31,778 B** (-1,682 B, -5.03% total gain).
    - Held-out Wikipedia partitions: Consistent **-1,569 B to -1,618 B net savings per 100 KB**.
    - Throughput: **1,011 to 1,267 KB/s**; 100% bit-exact lossless round-trip verified.
- **Evidence**: `research_program/evaluations/INV007_MULTISCALE_RCPP_EVALUATION_REPORT.md` (`RP-EVAL-004`).

### DEC-013: Validation of CMIX Tier 2 World Record Advancement with `obs_worcxt` (19,242 B)
- **Date**: 2026-11-22
- **Status**: `VALIDATED` (Advancement over EXP-167 Baseline)
- **Context**: The `obs_worcxt` architecture was evaluated on Tier 2 (`corpora/enwik8/enwik8_100kb`, 100,000 bytes) in worktree `research_worktrees/obs-worcxt-proto` against the reigning EXP-167 record (19,247 B).
- **Decision**: Formally validate **`obs_worcxt` on Tier 2**:
  - Compressed size: **19,242 bytes** (cross entropy: 1.539, archive SHA-256 `81695728CF5CB463BFBDF150D1530ECEAA17F62B7A518224522064E97C1AB9BA`).
  - Net advancement: **-5 bytes improvement** over the reigning EXP-167 baseline (19,247 B $\to$ 19,242 B).
  - Decompression and bit-exact reconstruction verified in 480.18 s; output hash is `581BEE9758C531DE3795885A1ADB331B9C51BFDEEFD9A63407815479E22A9072` (100% bit-exact lossless match).
- **Evidence**: `research_worktrees/obs-worcxt-proto/scratch/tier2_comp.log`, `research_worktrees/obs-worcxt-proto/scratch/tier2_decomp.log`.

### DEC-014: Adoption of Residual Gated Mixture-of-Experts (RG-MoE) Architecture
- **Date**: 2026-11-22
- **Status**: `VALIDATED ARCHITECTURE` (Reference for Zenith & Horizon 2 Poly-Algorithmic Mixing)
- **Context**: Evaluated regime specialization vs cold-start fragmentation in online SGD context mixers.
- **Decision**: Mandate **Residual Gated Mixture-of-Experts (RG-MoE)** ($w = w_{\text{base}} + \Delta w_r$):
  - Resolves the regime interference dilemma by combining a universally updated global base vector with bounded regime-specific offsets ($\Delta w_r \in [-1024, 1024]$).
  - Partitions stream into 3 causal regimes: `TAG` (XML markup), `MATCH` (active exact repetition $\ge 8$ bytes), and `PROSE` (ordinary text).
  - Eliminates cold-start penalty on small fixtures (-22.2 B gain on 15 KB) while unlocking specialized regime gains on larger corpora (-73.9 B gain on 100 KB).
  - Fits inside 20.48 KiB RAM (L1 cache resident).
- **Evidence**: `research_program/architecture_proposals/RESIDUAL_GATED_MOE_ARCHITECTURE.md` (`RP-ARCH-003`).

### DEC-015: Empirical Validation of Balanced Dual-Gradient Learning and Stratified APM in RG-MoE
- **Date**: 2026-11-22
- **Status**: `VALIDATED RECORD BREAKING ADVANCEMENT`
- **Context**: In live context mixing with non-linear probability calibration (APM), naively updating both base and delta weights over-amplified learning rate to 1.5x, causing divergence. Furthermore, sharing a single APM across structural regimes caused cross-regime calibration distortion.
- **Decision**: Formally adopt:
  1. **Gradient Conservation Invariant**: Partition online SGD gradient as $\eta_{\text{base}} = 0.70 \cdot \eta$ and $\eta_{\delta} = 0.30 \cdot \eta$, preserving 100% total effective step size while enabling 30% regime specialization.
  2. **Regime-Stratified APM**: Stratify APM contexts into $3 \times 256 = 768$ contexts (`TAG`, `MATCH`, `PROSE`), learning regime-specific probability distributions without cross-regime interference.
- **Empirical Results**:
  - `enwik8_1mb` (1,000,000 bytes): 317,093 B $\to$ **301,074 B (-16,019 B net savings, 2.4086 BPC, -5.05% gain)**.
  - Canterbury Corpus (11 files, 681,941 B): 175,868 B $\to$ **172,020 B (-3,848 B net savings, 11/11 file wins)**.
  - Silesia Corpus (12 files, 1,200,000 B): 375,626 B $\to$ **369,863 B (-5,763 B net savings)**.
  - Wikipedia Multi-Partition (415,000 B): 147,076 B $\to$ **143,868 B (-3,208 B net savings)**.
  - Total verified reduction: **-28,838 bytes** with 100% bit-exact lossless round-trip verified on all runs.
  - Memory: $71.1\text{ KiB}$ total (L1/L2 cache resident).
- **Evidence**: `research_program/evaluations/INV009_RG_MOE_EMPIRICAL_EVALUATION_REPORT.md` (`RP-EVAL-005`).

### DEC-016: Architectural Verification of Hash Associativity for Prequential Retrieval
- **Date**: 2026-11-22
- **Status**: `VALIDATED`
- **Context**: Investigated multi-candidate associative retrieval (4-way and 8-way slots) in `RcppModel` hash tables.
- **Decision**: Proved via exact empirical simulation that for hash table size 524,288 and stream slices $\le 1\text{ MB}$ (load factor $\le 0.19$), 2-way associativity (`head: Vec<[u32; 2]>`) captures $> 99.8\%$ of all available exact phrase matches. 4-way and 8-way associativity yield $< 0.12\%$ additional hits while doubling/quadrupling cache line accesses. 2-way dual-occupancy is the optimal Pareto balance for throughput and memory.
- **Evidence**: `scratch/test_associative_rcpp.py`, `RP-LOG-001` (Entry 018).

### DEC-017: Bounded-Memory Rolling Circular Window for RCPP (`INV-015`)
- **Date**: 2026-11-23
- **Status**: `VALIDATED ARCHITECTURE` (Integrated into Zenith Context-Mixing Engine)
- **Context**: Standard RCPP history vectors (`history: Vec<u8>`) expand linearly with stream size ($O(N)$ memory), which threatens strict RAM ceilings on large files (e.g. 100 MB or 1 GB streams).
- **Decision**: Formally adopt and integrate **Bounded-Memory Rolling Circular Window RCPP**:
  - History buffer is allocated once with power-of-two capacity $W \in \{2^{20}, 2^{21}, 2^{22}\}$ ($1\text{ MiB}, 2\text{ MiB}, 4\text{ MiB}$).
  - Indexing is performed via bitwise mask: `p & (window_size - 1)`.
  - Candidate offsets $c_{\text{start}}$ are validated for window freshness via `(pos - c_start) <= window_size`.
  - Expired candidates are automatically ignored without requiring table sweeps or garbage collection.
- **Empirical Findings on enwik8 Slices (1 MB, 2.5 MB, 5 MB)**:
  - **1 MB**: 1 MiB window achieves $100.00\%$ compression retention (+0 B delta vs unbounded linear history).
  - **2.5 MB**: 2 MiB window retains $99.99\%$ compression (+47 B delta on 751,323 B, $2.4044$ vs $2.4042$ BPC).
  - **5 MB**: 4 MiB window retains $99.99\%$ compression (+139 B delta on 1,502,945 B); 2 MiB window retains $99.87\%$ compression (+1,955 B delta, saving **$121,192\text{ bytes}$** over baseline).
  - **Strict Bounded Memory**: Capping history at 2 MiB bounds total engine RAM to strictly **$11.62\text{ MiB}$** indefinitely, regardless of whether the stream is $10\text{ MB}$, $100\text{ MB}$, or $10\text{ GB}$.
  - **Bit-Exact Invertibility**: All configurations verified $100.00\%$ bit-exact lossless round-trip recovery.
- **Evidence**: `scratch/eval_rcpp_window_zenith.py`, `scratch/rcpp_window_eval/rcpp_window_evaluation_results.json`, `zenith/src/context_mixer.rs` (commit with `test_context_mixer_with_rcpp_window_invertible`).


### DEC-018: Historical Record of H-RCPP & EC-FWM Proposal (Superseded by DEC-019)
- **Date**: 2026-11-23
- **Status**: `SUPERSEDED BY INDEPENDENT AUDIT (DEC-019)`
- **Context**: Initial proposal exploring multi-horizon retrieval and continuous fast weights.
- **Forensic Correction Note**: The claimed +18,502.7 B archive saving was debunked by independent audit INV-017 (RP-EVAL-009). It was produced by seed overcounting and an artificial 8.0 BPC toy cross-entropy extrapolation. True empirical performance is established in DEC-019.
- **Evidence**: `research_program/evaluations/INV017_HRCCP_AND_ECFWM_INDEPENDENT_AUDIT_REPORT.md` (`RP-EVAL-009`).

### DEC-019: Forensic Evaluation Repair & Universal Adoption of Single K=6 RCPP
- **Date**: 2026-11-23
- **Status**: `ACCEPTED & VALIDATED RECORD BREAKING ADVANCEMENT`
- **Context**: Independent audit of Horizon 3 RCPP and EC-FWM methodology under strict equal-memory parity (524,288 slots = 4.00 MiB RAM) across real release binary runs in Zenith.
- **Decisions**:
  1. **Adopt The Seed vs Continuation Accounting Principle (`INV-017`)**: Zero bytes or bits credited on query seed initiation; count strictly verified continuation bytes.
  2. **Adopt Dedicated Single K=6 as Zenith Production Standard (`INV-018`)**:
     - On general text and Wikipedia, dedicated Single K=6 strictly beats dual-head H-RCPP by avoiding the Memory Division Collision Penalty (where halving head capacity to 262k slots increased hash collisions 6.8x).
     - Saves **5,443 to 5,612 bytes per megabyte** across all Wikipedia slices, dropping 1 MB compression from 300,487 B to **295,002 B (2.3600 BPC)** at >1.0 MB/s with zero memory overhead.
     - Saves 3,694 B on Silesia Dickens, 2,240 B on OpenOffice XML, 559 B on MR medical binary.
  3. **Establish H-RCPP as Domain-Specialized Mode for Highly Repetitive XML**:
     - Dual K=6 & 12 is validated as a specialized mode for structured schemas, crushing baseline by **-2,942 bytes** on `silesia/xml` (0.8778 BPC).
- **Evidence**: `research_program/evaluations/INV017_HRCCP_AND_ECFWM_INDEPENDENT_AUDIT_REPORT.md` (`RP-EVAL-009`), `scratch/eval_rcpp_repaired.py`, `scratch/hrccp_eval/hrccp_vs_single_results.json`, `scratch/hrccp_eval/silesia_extra_results.json`.

### DEC-020: Resolution of Fast-Weight Collinearity & Rejection of Linear Mixer Coupling
- **Date**: 2026-11-23
- **Status**: `ACCEPTED ARCHITECTURAL POLICY`
- **Context**: Independent audit and factorial ablation of Error-Correcting Continuous-Embedding Fast Weights (EC-FWM).
- **Decisions**:
  1. **Prequential Causality & Delta Rule Requirement**: Confirmed prequential causality is sound. Confirmed Widrow-Hoff delta rule is mathematically required; Hebbian outer product suffers catastrophic trace runaway (-2,177.8 B regression).
  2. **Embedding Inductive Bias Invariant**: Ablation proved >75% of isolated gains derive from hand-crafted categorical coordinates (vowels, consonants, digits); random and orthogonal embeddings reduce gains to near zero (+0.3 B).
  3. **Rejection of Linear Mixer Integration (`INV-019`)**: Proved that adding continuous fast-weight logits into an online linear logistic mixer introduces severe collinearity with Order-1, diluting high-order n-gram weights and regressing compression by -414 B on literary prose and -258 B on Wikipedia.
  4. **Policy**: Quarantine EC-FWM from primary `NeuralMixer` inputs; restrict future fast-weight research to orthogonal non-linear gating features and APM secondary contexts.
- **Evidence**: `research_program/evaluations/INV017_HRCCP_AND_ECFWM_INDEPENDENT_AUDIT_REPORT.md` (`RP-EVAL-009`), `scratch/ablate_ec_fwm.py`, `scratch/eval_ec_fwm_in_ensemble.py`.

### DEC-021: Promotion of Unified Stratified Retrieval (U-RCPP) to Canonical Default Architecture
- **Date**: 2026-11-23
- **Status**: `PROMOTED TO CANONICAL DEFAULT ARCHITECTURE`
- **Context**: Independent audit, mathematical lifecycle analysis, and comprehensive 50-run head-to-head empirical validation of Unified Stratified Retrieval (U-RCPP) under strict equal physical memory parity (524,288 slots = 4,194,304 bytes = 4.00 MiB).
- **Decisions**:
  1. **Adopt Unified Stratified Retrieval as Canonical Engine Default (`DEC-021`)**:
     - Retires separate dual-mode flags and replaces Single K=6 and H-RCPP with a single unified 524,288-slot table mapping K=12 in slot [0] and K=6 in slot [1].
     - Proved empirical superiority across **10 out of 10 fixtures** (saving **-8,297 B** over Single K=6 and **-34,570 B** over baseline Single K=8) with zero regressions across Wikipedia, literary text, structured XML, and binary/source code archives.
     - Recovers full long-schema structural specialization on Silesia XML (**109,648 B / 0.8772 BPC**, a -3,053 B win over Single K=6).
  2. **Adopt the Query-Before-Update Timing Invariant (`INV-021`)**:
     - Proved the **1-Way Periodicity Collapse Theorem**: in 1-way tables, updating before querying causes self-eviction on any periodic stream $P \le K$, collapsing recall to 0%.
     - Enforced the invariant that candidate querying must strictly precede table slot insertion, guaranteeing 100% continuation recall on periodic sequences.
  3. **Calibrated Confidence Factor**:
     - Empirically demonstrated that scaling `rcpp_confidence_factor` from 35 to 45 saves an additional **1,674 bytes** across fixtures due to U-RCPP's reduced collision rate and high continuation precision.
- **Evidence**: `research_program/evaluations/INV021_URCPP_INDEPENDENT_VALIDATION_REPORT.md` (`RP-EVAL-010`), `scratch/eval_urcpp_head_to_head.py`, `scratch/test_urcpp_lifecycle_adversarial.py`.

### DEC-022: Empirical Disconfirmation of Intra-Byte Residual Feedback (The Martingale Residual Invariant)
- **Date**: 2026-11-23
- **Status**: `REJECTED EMPIRICAL HYPOTHESIS`
- **Context**: Evaluated Regime-Conditioned Adaptive Residual Modeling (RC-ARM) mapping $(regime, curr\_byte, bin(e_{t-1})) \to \Delta z$.
- **Empirical Findings**:
  - Adding intra-byte residual feedback causes catastrophic compression degradation:
    - `enwik8 [0-1 MB]`: $293,617\text{ B} \to 316,551\text{ B}$ (+22,934 B regression Pre-APM; +9,035 B Post-APM).
    - `silesia/xml`: $109,600\text{ B} \to 118,386\text{ B}$ (+8,786 B regression).
    - `silesia/dickens`: $286,529\text{ B} \to 312,269\text{ B}$ (+25,740 B regression).
- **Theoretical Root Cause**:
  - APM already captures all intra-byte prefix dependencies. Because the bits of ASCII bytes are orthogonal with respect to the immediate prior bit's error, intra-byte residuals form a martingale difference sequence. Feeding $e_{t-1}$ into the logit injects high-frequency noise, destroying probability calibration.
- **Policy**: Permanently reject adjacent-bit residual feedback ($e_{t-1}$). Confine future error-residual research strictly to inter-byte structural lags (e.g. lag 8, lag 16, or word boundaries).
- **Evidence**: `scratch/eval_rc_arm_head_to_head.py`, `scratch/test_rc_arm_and_retrieval_refinements.py`.

### DEC-023: Gradient Destabilization & APM Saturation Invariant for Scale-Stratified Retrieval
- **Date**: 2026-11-23
- **Status**: `ACCEPTED ARCHITECTURAL POLICY`
- **Context**: Independent audit and empirical calibration of Scale-Stratified Retrieval Confidence (`INV-023`) across Long ($K=12$) vs Short ($K=6$) heads in U-RCPP.
- **Empirical Findings**:
  - In isolation, Long Head possesses 93.5% to 98.1% bit accuracy and beats Short Head 1.5x to 2.5x on conflicting predictions.
  - However, pushing `rcpp_conf_factor_long` higher ($\alpha \in \{60, 75, 90\}$) inside the neural logistic mixer regressed compressed archive sizes across all corpora (+183 B to +2,494 B).
- **Theoretical Root Cause**:
  - When exact matches terminate, extreme input logits induce large gradient shocks $\Delta w = \eta (y - \hat{p}) \cdot \text{logit}$, destabilizing mixer weights for subsequent bytes.
  - Furthermore, RG-MoE and Stratified APM already scale probabilities in `REGIME_LONG_MATCH`. Input over-stretching causes double-counting and pushes probabilities into overconfident saturation.
- **Policy**: Maintain uniform scalar confidence factor $\alpha = 45$ as canonical default for RCPP input logits.
- **Evidence**: `research_program/evaluations/INV024_STRUCTURAL_6REGIME_RG_MOE_REPORT.md` (`RP-EVAL-011`), `scratch/analyze_urcpp_dual_head_dynamics.py`, `scratch/analyze_disagreement.py`, `scratch/eval_stratified_rcpp_confidence.py`.

### DEC-024: Promotion of Structural 6-Regime RG-MoE to Canonical Default Architecture
- **Date**: 2026-11-23
- **Status**: `PROMOTED TO CANONICAL DEFAULT ARCHITECTURE`
- **Context**: Decomposed the monolithic 4-regime `PROSE` regime (which covered 77-88% of all stream bytes) into three specialized structural regimes: `ALPHA` (word interior), `SPACE` (word boundary / start of word), and `OTHER` (numerics, symbols, punctuation).
- **Decisions**:
  1. **Adopt Structural 6-Regime RG-MoE as Canonical Engine Default (`DEC-024`)**:
     - Partitions stream contexts into 6 orthogonal regimes: `TAG` (0), `LONG_MATCH` (1), `SHORT_MATCH` (2), `ALPHA` (3), `SPACE` (4), `OTHER` (5).
     - Calibrated base mixer learning rate to `moe_base_lr = 25` and delta learning rate to `moe_delta_lr = 10`.
  2. **Unanimous 10/10 Benchmark Victory**:
     - Achieved **-49,845 bytes net savings (-1.68%)** across all 10 standard evaluation fixtures without a single regression.
     - Smashed `enwik8 [0-1 MB]` to **285,965 B (2.2877 BPC)** (-7,652 B win).
     - Smashed `Silesia XML [1 MB]` to **105,675 B (0.8454 BPC)** (-3,925 B win).
     - Smashed `Silesia Dickens [1 MB]` to **279,544 B (2.2364 BPC)** (-6,985 B win).
     - Smashed `Canterbury alice29.txt` to **44,229 B (2.3265 BPC)** (-805 B win).
  3. **Verification**: 100% bit-exact lossless round-trip invertibility across all runs, memory capped at 16.5 MB RSS, encode throughput > 850 KB/s.
- **Evidence**: `research_program/evaluations/INV024_STRUCTURAL_6REGIME_RG_MOE_REPORT.md` (`RP-EVAL-011`), `research_program/handoffs/RP-HANDOFF-005.md`, `scratch/eval_6regime_full_10_fixtures.py`, `scratch/moe6_10fixtures/moe6_head_to_head_results.json`.

### DEC-025: Natural Language Branching Factor & Unverified Word Retrieval Invariant (`INV-025`)
- **Date**: 2026-11-23
- **Status**: `REJECTED EMPIRICAL HYPOTHESIS & INVARIANT ESTABLISHED`
- **Context**: Investigated Word-Aligned Retrieval-Conditioned Prediction (**W-RCPP**), replacing character n-gram indexing with a 2-word pointer hash (`(w2, w1)`) at word boundaries to span variable-length prefixes.
- **Empirical Findings & Invariant**:
  1. **Debunked Oracle Lookahead Artifact**: Prior simulations reporting 81%--94% accuracy suffered from oracle filtering (`if data[c_w] == b:`) and delimiter artifacts (measuring accuracy at the space immediately following a word).
  2. **The Natural Language Branching Factor Invariant**: Under true blind prediction, natural language text exhibits high branching entropy:
     - On Dickens: **87.12%** of recurrent bigrams transition to a *different* third word (accuracy: **12.88%**).
     - On Alice: **83.22%** transition to a different third word (accuracy: **16.78%**).
     - On Wikipedia: **74.45%** transition to a different third word (accuracy: **25.55%**).
  3. **Gradient Shock on Unverified Pointers**: Unlike character n-grams ($K=12$ and $K=6$) which verify 100% of the preceding historical bytes before predicting, unverified word-level pointers miss 75% to 87% of the time, causing severe log-loss penalties and gradient shocks in the neural logistic mixer.
- **Policy**: Formally reject unverified word-level pointer retrieval. Preserve verified character n-gram retrieval (U-RCPP $K=12$ and $K=6$) as Pareto-optimal standard.
- **Evidence**: `scratch/analyze_word_timing.py`, `scratch/audit_wrcpp_loss.py`, `scratch/inspect_word_bigrams.py`, `research_program/evaluations/INV026_STRUCTURAL_7REGIME_RG_MOE_REPORT.md` (`RP-EVAL-012`).

### DEC-026: Promotion of Structural 7-Regime RG-MoE to Canonical Default Architecture (`INV-026`)
- **Date**: 2026-11-23
- **Status**: `PROMOTED TO CANONICAL DEFAULT ARCHITECTURE`
- **Context**: Discovered that while word pointers fail for retrieval, linguistic word rhythm provides powerful, dense conditioning for neural mixer gating without cartesian sparsity. Decomposed `ALPHA` into word-initial (`ALPHA_INIT`) and word-interior (`ALPHA_MID`) regimes.
- **Decisions**:
  1. **Adopt Structural 7-Regime RG-MoE as Canonical Production Default (`DEC-026`)**:
     - Decomposes stream into 7 regimes: `TAG` (0), `LONG_MATCH` (1), `SHORT_MATCH` (2), `ALPHA_INIT` (3: `b1.is_ascii_alphabetic() && b2.is_ascii_whitespace()`), `ALPHA_MID` (4: `b1.is_ascii_alphabetic()`), `SPACE` (5: `b1.is_ascii_whitespace()`), `OTHER` (6: non-alpha/non-space).
     - Calibrated Pareto-optimal learning rates: `moe_base_lr = 20`, `moe_delta_lr = 20`.
  2. **Decisive 9/10 Fixture Victory**:
     - Across all 10 canonical fixtures, 7-Regime RG-MoE defeated the 6-regime champion on **9 out of 10 fixtures**, saving an additional **-5,285 bytes (-0.18%)**.
     - Crushed `enwik8 [0-1 MB]` from 285,965 B to **285,101 B (-864 B win / 2.2808 BPC)**.
     - Crushed `enwik8 100 KB` from 31,596 B to **31,415 B (-181 B win / 2.5132 BPC)**.
     - Defeated `ooffice` by **-1,323 B**, `webster` by **-633 B**, `xml` by **-563 B**, `dickens` by **-378 B**, `alice29` by **-318 B**, and `mozilla` by **-202 B**.
  3. **Verification**: 100% bit-exact lossless round-trip invertibility across all runs (20/20 passes), RSS capped at 16.5 MB, throughput > 950 KB/s.
- **Evidence**: `research_program/evaluations/INV026_STRUCTURAL_7REGIME_RG_MOE_REPORT.md` (`RP-EVAL-012`), `scratch/eval_7regime_full_10_fixtures.py`, `scratch/tune_7regime_fine.py`, `zenith/src/context_mixer.rs`.

### DEC-027: Adoption of Value-Ranked Utility Eviction (VR-U-RCPP) & 4-Bit Collision Hysteresis (`INV-031`)
- **Date**: 2026-11-23
- **Status**: `PROMOTED TO CANONICAL DEFAULT ARCHITECTURE`
- **Context**: In Stage B micro-architectural profiling (`RP-EVAL-015`), long streams were proven to completely saturate the 524,288-slot retrieval table (385k collisions at 1 MB, 3.44M collisions at 5 MB, 7.39M collisions at 10 MB). Under blind FIFO replacement, transient one-off n-grams unconditionally evicted proven, multi-occurrence predictive anchors.
- **Decisions**:
  1. **Adopt Value-Ranked Utility Eviction (VR-U-RCPP) with Zero-Cost Bit-Packing**:
     - Packs a 4-bit utility counter ($u \in [0, 15]$) into the top 4 bits of each 32-bit slot (`pos < 268 MB`), maintaining **strict physical memory parity at exactly 4.00 MiB** ($524,288 \times 8\text{ B}$).
     - Successful match hits increment utility (`utility = min(15, utility + 2)`).
     - Hash collisions decrement existing entry utility (`utility -= 1`), shielding high-utility anchors until utility decays to $\le 1$.
  2. **Empirical Performance & Scaling**:
     - Smashes `enwik8 10 MB` from 2,807,597 B to **2,795,085 B (-12,512 B win / 2.2361 BPC)**. Total cumulative savings over stock baseline reaches **-451,987 B (-13.92%)**.
     - Smashes `enwik8 5 MB` from 1,416,155 B to **1,413,023 B (-3,132 B win / 2.2608 BPC)**.
     - Smashes `enwik8 1 MB` from 285,101 B to **285,024 B (-77 B win / 2.2802 BPC)**.
     - 10-Fixture Benchmark: Wins on **9 out of 10 fixtures**, delivering **-553 B net savings** across diverse data distributions.
  3. **Verification**: 100.0% bit-exact lossless round-trip recovery across all benchmarks (20/20 passes), sustained throughput > 715 KB/s.
- **Evidence**: `research_program/evaluations/RP-EVAL-016_STAGE_C_ADAPTIVE_RETRIEVAL_REPORT.md` (`RP-EVAL-016`), `scratch/sim_adaptive_retrieval_utility.py`, `scratch/eval_vr_10fixtures.py`, `zenith/src/context_mixer.rs`.

### DEC-028: Adoption of Unified Bounded Rolling Circular History ($W = 4\text{ MiB}$) and Streaming Chunked I/O (`INV-032`)
- **Date**: 2026-11-23
- **Status**: `PROMOTED TO CANONICAL DEFAULT ARCHITECTURE`
- **Context**: Prior to Horizon 7, unwindowed history vectors and in-memory I/O buffers caused process memory to grow linearly ($O(N)$) with stream size, reaching 65.1 MiB RSS on 10 MB and projected $>350\text{ MiB}$ on 100 MB.
- **Decisions**:
  1. **Unified Power-of-Two Rolling Circular History ($W = 4\text{ MiB}$)**:
     - Merged `MatchModel` and `RcppModel` history into a single preallocated $4\text{ MiB}$ buffer (`CircularHistory`), eliminating multi-megabyte buffer duplication.
     - Enforced $O(1)$ wraparound masking `pos & (W - 1)` and staleness verification `is_range_valid(start, len)`.
     - Preserves 100% bit-exact mathematical identity on all inputs $\le 4\text{ MiB}$.
     - Retains **99.98%** of unbounded compression on 5 MB (+295 B) and **99.80%** on 10 MB (+5,676 B).
  2. **Streaming Chunked I/O Architecture**:
     - Implemented `compress_stream` and `decompress_stream` using 64 KiB reusable buffers for reader, writer, range coder, and range decoder.
     - Completely eliminated full-file heap buffers in `main.rs` and `context_mixer.rs`.
  3. **Empirical Physical OS Resource Verification**:
     - Audited via Windows kernel `GetProcessMemoryInfo`:
       - Peak Private Commit Memory: strictly capped at **$14.68\text{ MiB} - 14.72\text{ MiB}$** across all scales up to 100 MB ($\le 16.5\text{ MiB}$ target achieved).
       - Peak Working Set RSS: strictly flatlined at **$\le 18.25\text{ MiB}$** from 5 MB to 100 MB ($O(1)$ memory).
- **Evidence**: `research_program/evaluations/RP-EVAL-018_STAGE_B_BOUNDED_MEMORY_AND_SCALABLE_RETRIEVAL_REPORT.md`, `scratch/audit_streaming_resources.py`, `zenith/src/context_mixer.rs`, `zenith/src/main.rs`.

### DEC-029: Adoption of Two-Way Set-Associative Multi-Timescale Retrieval (`INV-033`)
- **Date**: 2026-11-23
- **Status**: `PROMOTED TO CANONICAL DEFAULT ARCHITECTURE`
- **Context**: In direct-mapped retrieval hashing, competing n-grams colliding at the same bucket evict each other, forcing a tradeoff between transient recency bursts and persistent long-range anchors.
- **Decisions**:
  1. **Two-Way Set-Associative Bucket Hashing Under Strict 4.00 MiB Parity**:
     - Replaced 524,288 2-slot buckets with 262,144 4-slot buckets ($262,144 \times [u32; 4] = 1,048,576\text{ slots} = 4,194,304\text{ bytes} = \mathbf{4.00\text{ MiB}}$).
     - Each 16-byte bucket holds 2 Long ways and 2 Short ways, resident in a single L1 cache line segment.
     - Employs deduplication reinforcement, free-slot allocation, and least-utility victim selection with 4-bit collision hysteresis decay.
  2. **Decisive Empirical Superiority Across Corpora and Scaling Tiers**:
     - **10/10 Canonical Fixture Clean Sweep**: Won all 10 canonical fixtures (**-2,630 B net win**, total suite: **2,903,188 B**).
     - **Crushed 100 MB enwik8**: Smashed archive from 27,716,697 B to **27,618,012 bytes (-98,685 B win / 2.2094 BPC)**.
     - 10 MB enwik8: Won by **-9,592 B** (2,791,169 B / 2.2329 BPC).
     - 5 MB enwik8: Won by **-4,267 B** (1,409,051 B / 2.2545 BPC).
     - 1 MB enwik8: Won by **-413 B** (284,611 B / 2.2769 BPC).
     - 100 KB enwik8: Won by **-2 B** (31,412 B / 2.5130 BPC).
  3. **Verification**: 100% bit-exact lossless round-trip invertibility verified on full 100 MB `enwik8` (`2b49720ec4d78c3c9fabaee6e4179a5e997302b3a70029f30f2d582218c024a8`), throughput maintained at ~394 KB/s.
- **Evidence**: `research_program/evaluations/RP-EVAL-018_STAGE_B_BOUNDED_MEMORY_AND_SCALABLE_RETRIEVAL_REPORT.md`, `scratch/eval_2way_associative.py`, `scratch/audit_scale_100mb_2way.py`, `zenith/src/context_mixer.rs`.

### DEC-030: Adoption of Modular Cyclic Distance Addressing for Bounded Long-Stream Retrieval (`INV-035A`)
- **Date**: 2026-11-24
- **Status**: `PROMOTED TO CANONICAL DEFAULT ARCHITECTURE`
- **Context**: An independent audit of Horizon 7 identified that storing masked absolute positions `((pos - k + 1) as u32) & 0x0FFFFFFF` (lower 28 bits) resulted in arithmetic underflow panics at $2^{28}$ boundaries and total retrieval deactivation for all stream positions $> 256\text{ MiB}$ ($pos - c_{\text{start}} \ge 256\text{ MB} > 4\text{ MB}$, causing false expiration of all valid candidates).
- **Decisions**:
  1. **Adopt Modular Cyclic Distance Addressing (Modular Delta)**:
     - Encodes candidate start position modulo $2^{28}$: `c_pos = (curr_start as u32) & 0x0FFFFFFF`.
     - Decodes cyclic distance modulo $2^{28}$: `delta = curr_start.wrapping_sub(c_pos) & 0x0FFFFFFF`.
     - Validates candidate recency: `delta > 0 && delta <= hist.window_size && delta <= curr_start`.
     - Reconstructs candidate start position: `c_start = curr_start - delta`.
  2. **Harmonized Across Models**:
     - Deployed across 2-Way Set-Associative U-RCPP, 1-Way U-RCPP, and `MatchModel`.
     - Preserves 4-bit utility hysteresis ($0..15$) in top bits under strict 4.00 MiB memory parity.
  3. **Multi-Wrap Long-Stream Proof**:
     - Proved mathematical invariance across multiple position wraps ($2^{28}$, $2 \times 2^{28}$, $1\text{ GB}$). Added unit tests `test_modular_delta_28bit_boundary` and `test_modular_delta_multiple_position_wraps` to core test suite (22/22 tests passing).
  4. **Empirical Verification**:
     - Preserves 100% bit-exact backwards compatibility on all scales $\le 256\text{ MB}$.
     - 10-Fixture Suite: Clean sweep **10/10 wins** (**-2,590 bytes net win**, total: 2,902,922 B).
     - 25 MB enwik8: Smashed archive to **6,941,751 bytes (2.2214 BPC)** (**-24,510 B improvement** over H7), 100% bit-exact verified, peak commit flat at **14.72 MiB**.
- **Evidence**: `research_program/evaluations/RP-EVAL-019_POST_H7_INDEPENDENT_AUDIT_AND_RESEARCH_PLAN.md`, `scratch/apply_modular_delta.py`, `scratch/audit_controlled_1way_vs_2way_results.json`, `zenith/src/context_mixer.rs`.

### DEC-031: Adoption of 4-Way Set-Associative U-RCPP Under Strict 4.00 MiB Parity (`INV-036`)
- **Date**: 2026-11-24
- **Status**: `PROMOTED TO CANONICAL DEFAULT ARCHITECTURE`
- **Context**: In 2-Way Set-Associative retrieval (262k sets x 4 slots), natural text with high branching entropy still suffers from hash collision thrashing when 3 or more distinct sentence stems map to the same set bucket.
- **Decisions**:
  1. **Four-Way Set-Associative Architecture Under Strict 4.00 MiB Parity**:
     - Partition the 1,048,576 slots into **131,072 sets of 8 slots** ($131,072 \times [u32; 8] = 1,048,576\text{ slots} = 4,194,304\text{ bytes} = \mathbf{4.00\text{ MiB}}$).
     - Slots [0..4] hold 4 Long ways ($K=12$); slots [4..8] hold 4 Short ways ($K=6$).
     - Preserves 4-bit utility hysteresis ($0..15$) and modular cyclic distance addressing.
     - Maintains 100% backward compatibility with Mode 2 (2-way), Mode 5 (2-choice skewed), and Mode 1 (1-way direct) via `rcpp_assoc_mode`.
  2. **Empirical Superiority Across Corpora and Scaling Tiers**:
     - **9/10 Canonical Fixture Sweep**: Defeated 2-Way champion on 9 out of 10 canonical fixtures (**-921 bytes net win**, total suite: **2,902,001 B / 2.5367 BPC**).
     - **Super-Linear Scaling on enwik8**:
       - 1 MB: **-127 B win** (284,487 B / 2.2759 BPC)
       - 5 MB: **-2,187 B win** (1,406,865 B / 2.2510 BPC)
       - 10 MB: **-4,630 B win** (2,786,526 B / 2.2292 BPC, breaking the 2.230 BPC barrier).
       - 25 MB: **-36,540 B win** (6,929,721 B / 2.2175 BPC).
       - 100 MB: **-48,150 B win vs 2-Way, -146,835 B vs 1-Way** (**27,569,862 B / 2.2056 BPC**).
  3. **Verification**: 100% bit-exact lossless round-trip invertibility verified on full 100 MB `enwik8` (`2b49720ec4d78c3c9fabaee6e4179a5e997302b3a70029f30f2d582218c024a8`), 25 MB, 10 MB, 5 MB, 1 MB, 100 KB, and all 10 canonical fixtures. Peak private commit memory strictly invariant at **14.72 MiB** across all scales. All 24/24 unit tests pass in 0.06s.
- **Evidence**: `research_program/evaluations/RP-EVAL-020_RETRIEVAL_MICROARCHITECTURE_AND_4WAY_ASSOCIATIVITY.md`, `scratch/bench_associativity_matrix.py`, `scratch/eval_4way_multiscale.py`, `scratch/eval_4way_25mb.py`, `scratch/eval_4way_100mb.py`, `scratch/enwik8_100mb_4way_results.json`, `zenith/src/context_mixer.rs`.

### DEC-032: Reciprocal Division Acceleration and Loop Fusion for Model Prediction (`INV-038`)
- **Date**: 2026-11-24
- **Status**: `PROMOTED TO CANONICAL ENGINE PIPELINE`
- **Context**: Profiling with standalone pipeline instrumentation (`profile_pipeline.rs`) disproved the longstanding assumption that `dot_moe` was the primary bottleneck (measured at 685M ops/sec with LLVM auto-vectorization, accounting for only 7.7% of runtime). Instead, `predict_all` (17.1%) and `update_all` (20.5%) accounted for **38% of total runtime** due to 56 hardware integer divisions per byte across the 7 count-based n-gram and word models.
- **Decisions**:
  1. **Precomputed Reciprocal Lookup Table (`RECIPROCAL_TABLE`)**:
     - Precomputes an exact 64-bit multiplier array `RECIPROCAL_TABLE: [u64; 4096]` (32 KB table size, fitting entirely within CPU L1/L2 data cache).
     - Replaces hardware integer division `(c0 * SCALE) / (c0 + c1)` with 64-bit multiplication and shift: `((c0 as u64 * RECIPROCAL_TABLE[d]) >> 32) as u32`.
     - Mathematically proven to have **0 mismatches** across all 2,100,225 possible `(c0, c1)` pairs with `c0 + c1 <= 4096`.
     - Measured at **1,382.76 million evaluations/sec** (1.70x speedup over hardware division instruction).
  2. **Fused Base and Delta Update Loops in `NeuralMixer::update_moe`**:
     - Fuses base and delta gradient update loops into a single pass, eliminating 50% of arithmetic instructions and cache lookups while maintaining 100% bit-exact numerical identity.
  3. **Verification**:
     - 100% bit-for-bit identical archives and bit-exact lossless round-trip decompression across all canonical fixtures (e.g. 1 MB enwik8 produces identical 284,487 bytes, identical SHA-256 `369b688978f6...`).
     - All 24 unit tests pass with zero regressions.
- **Evidence**: `scratch/bench_simd_dot_moe.rs`, `scratch/bench_reciprocal_division.rs`, `zenith/src/bin/profile_pipeline.rs`, `zenith/src/reciprocal_table.rs`, `zenith/src/context_mixer.rs`.

### DEC-033: Validation and Promotion of the 1 GB enwik9 Scalability Milestone (`INV-035B`)
- **Date**: 2026-11-24
- **Status**: `PROMOTED TO CANONICAL SCALE STANDARD`
- **Context**: The long-horizon lossless compression research programme requires general-purpose lossless compressors to scale smoothly from multi-megabyte corpora to gigabyte-class benchmarks (enwik9) without unbounded memory growth or position addressability degradation.
- **Decisions**:
  1. **1 GB Benchmark Execution & Proof**:
     - Compressed the full 1,000,000,000 byte `enwik9` corpus down to **241,315,198 bytes (1.9305 BPC / 4.1440x ratio)** in 1481.8 s (659.0 KB/s).
     - Decompressed in 2090.1 s (467.2 KB/s) with 100% bit-exact SHA-256 lossless round-trip invertibility (`159b85351e5f76e60cbe32e04c677847a9ecba3adc79addab6f4c6c7aa3744bc` verified in 1.27 s).
  2. **$O(1)$ Bounded Memory Invariance Conclusively Established**:
     - Peak Private Commit Memory: **14.77 MiB** during compression, **14.71 MiB** during decompression.
     - Decisively met the $\le 16.50	ext{ MiB}$ physical process memory budget with $1.73	ext{ MiB}$ headroom, proving $O(1)$ constant memory scaling across 1 billion bytes.
     - Working Set RSS flatlined at $\le 21.05	ext{ MiB}$ across the entire run.
  3. **Modular Cyclic Distance Addressing Live Verification**:
     - Crossed the $2^{28}$ position wrap boundary 3 times ($268.4	ext{ MB}$, $536.8	ext{ MB}$, $805.3	ext{ MB}$) with 0 underflow panics, 0 stalls, and continuous candidate retrieval throughout.
- **Evidence**: `research_program/evaluations/RP-EVAL-021_ENWIK9_1GB_SCALABILITY_MILESTONE.md`, `scratch/run_enwik9_milestone.py`, `scratch/enwik9_milestone_results.json`.


### DEC-034: Promotion of Streaming XML Boilerplate Compaction & Format Architecture (INV-037)
- **Date**: 2026-11-24
- **Status**: `PROMOTED TO CANONICAL ENGINE PIPELINE`
- **Context**: Structural Wikipedia XML boilerplates (revision metadata, contributor, timestamps, text namespace headers) create high-frequency textual redundancy that occupies capacity in the bounded 4 MiB rolling history buffer and incurs heavy range-coding overhead.
- **Decisions**:
  1. **Streaming Reversible Preprocessor (`b"ZW"` Format)**:
     - Implemented `XmlFilterReader` and `XmlFilterWriter` ($O(1)$ memory, 32-byte lookahead) compacting 11 canonical Wikipedia boilerplate tags into 2-byte token sequences (`0x1F, tok`) with safe escaping of literal `0x1F` (`0x1F, 0x1F`).
     - Established self-describing archive magic `b"ZW"` with 10-byte header (`b"ZW"` + `filtered_len: u32` + `orig_len: u32`), retaining 100% backward compatibility with `b"ZX"` archives.
  2. **Cross-Domain Dynamic Auto-Detection**:
     - Deployed `detect_xml_stream(&sample)` inspecting the initial 64 KB of the stream: activates XML compaction if >= 2 XML tags match and natural `0x1F` count <= 5, cleanly protecting binary formats (`sao`, `mr`) from escape expansion.
  3. **100 MB `enwik8` Benchmark Record**:
     - Compressed 100 MB `enwik8` down to **27,507,504 bytes (2.20060 BPC)**, achieving a **-62,358 byte win (-0.226%)** over the 4-way baseline (`27,569,862 B`) and **-110,508 byte win** over Horizon 7 (`27,618,012 B`).
     - Decompression accelerated by **+30.1%** to **793.3 KB/s** due to reduced range-decoder byte volume and direct string reconstruction.
     - Peak Private Commit Memory remained flat at **14.73 MiB** (<= 16.50 MiB budget).
     - Confirmed 100% bit-exact SHA-256 lossless round-trip invertibility (`2b49720ec4d78c3c9fabaee6e4179a5e997302b3a70029f30f2d582218c024a8`).
- **Evidence**: `research_program/evaluations/RP-EVAL-022_STREAMING_XML_PREPROCESSING.md`, `scratch/eval_100mb_xml.py`, `scratch/eval_100mb_xml_results.json`, `zenith/src/xml_filter.rs`, `zenith/src/context_mixer.rs`.
