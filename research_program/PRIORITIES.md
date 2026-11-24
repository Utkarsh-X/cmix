# Research Programme — Strategic Priorities & Roadmap

**Document ID**: `RP-PRIORITIES-001`  
**Classification**: Active Strategic Guidance  
**Last Updated**: 2026-11-22  

---

## 1. Strategic Context & Current State

The CMIX compression programme has achieved world-record performance on several standardized screening tiers:
- **Tier 1 (15 KB)**: EXP-184 (2,918 B / 1.5563 bpc) — specialized dictionary frequency calibration + bilinear mixer.
- **Tier 2 (100 KB)**: EXP-167 (19,247 B / 1.5398 bpc) — FW-DUAL multi-scale associative fast weights + Layer-1 un-muffled mixer seeding.
- **Tier 3 (1 MB)**: EXP-177 (171,137 B / 1.3691 bpc) — Layer-0 structural context expansion.

Recent engineering efforts attempted to graft the `cmSen` SentenceContext model (historical EXP-195) onto EXP-167 under Phase III Mode Alpha (`32cfd2f`). However, rigorous forensic audits (Tasks 2E, 2F, and 2G) proved that single-buffer marker designs (`obs_table_captured`) fail fundamentally due to the **Fundamental Impossibility Theorem for Single-Buffer Markers**: because baseline `worcxt` cannot be cleared at wikitable closures (`|}`) without altering baseline EXP-167 predictions, any shared-buffer observer either corrupts sentence history with hybrid tokens or suppresses legitimate trailing prose. The audit established that the only mathematically sound solution is an **Observer-Private Word Context (`obs_worcxt`)**.

Simultaneously, the programme recognizes that merely tuning context hashes in CMIX hits diminishing returns and bounded scaling. Achieving breakthroughs on 100 MB (`enwik8`) and 1 GB (`enwik9`) requires exploring orthogonal, non-incremental paradigms: retrieval augmentation, dynamic expert routing, error residual modeling, and efficient neural-statistical hybridization.

---

## 2. Priority Matrix & Status Ledger

| Priority | ID | Domain | Horizon | Research Focus | Status | Validated Outcome |
| :---: | :---: | :---: | :---: | :--- | :---: | :--- |
| **P0** | `INV-001` | Domain C / F | H1 | **Observer-Private Word Context (`obs_worcxt`)**: Implement isolated prototype in dedicated worktree. | **VALIDATED** | **T1: 2,921 B (-1 B WR win)**<br>**T2: 19,242 B (-5 B WR win)** |
| **P1** | `INV-007` | Domain C1 | H2 | **Multi-Scale RCPP (M-RCPP, $K_{\min}=4$)**: Variable-length retrieval conditioning in Zenith. | **VALIDATED** | **-1,682 B on T2 (31,778 B)**<br>**-139 B on T1 (5,308 B)**<br>100% bit-exact decode, >1.0 MB/s |
| **P2** | `INV-002` | Domain B | All | **Multi-Region Corpus Profiling**: Quantify long-range mutual information across deep `enwik8` slices. | **COMPLETED** | `RP-CORPUS-001`: Proved 80-92% of matches are non-local (4.35% density at 50 MB) |
| **P3** | `INV-004` | Domain C3 | H2 | **Adaptive Residual Modeling (ARM) & APM Invariant**: Evaluate residual autocorrelation. | **COMPLETED** | `RP-EVAL-003`, `DEC-011`: Proved APM absorbs intra-byte static error structure |
| **P4** | `INV-005` | Domain A | All | **Competitive Architecture Survey (Ex-Girlfriend 1.0)**: Forensic deconstruction of 91.7 MB enwik9 WR. | **COMPLETED** | `RP-INTEL-001`: Mapped Quad-Block FW, AVX2 SIMD, E1 RevID, E3b timestamp |
| **P5** | `INV-006` | Domain G | H2 | **Evolutionary Mixer Optimizer**: Multi-generation genetic hyperparameter search. | **OPERATIONAL**| Integrated into `zenith/src/evolution.rs` |
| **P6** | `INV-008` & `009` | Domain E | H2 | **Residual Gated Mixture-of-Experts (RG-MoE) & Stratified APM**: Structural regime adaptation. | **VALIDATED** | **-18,807 B on 1 MB (300,487 B, 2.4039 BPC)**<br>**Canterbury 11/11 wins (+3,848 B)**<br>99.4% additive efficiency |
| **P7** | `INV-012` | Domain G | H2 | **Multi-Megabyte Architecture Scaling (100 KB to 5 MB)**: Long-range history and scaling trajectory. | **VALIDATED** | `RP-EVAL-006`: Monotonic gain expansion from 2.99% (100k) to **7.57% (5 MB, -123,147 B saved)** |
| **P8** | `INV-015` | Domain C | H3 | **Bounded-Memory Rolling Circular Window for RCPP**: Constant memory retrieval scaling. | **VALIDATED** | `RP-EVAL-007`, `DEC-017`: **99.87% compression retained** with 2 MB window; RAM capped at **11.62 MB** |
| **P9** | `INV-016` / `019` | Domain I | H3 | **Continuous Fast Weights (EC-FWM)**: Online delta-rule recurrent memory & collinearity audit. | **AUDITED & QUARANTINED** | `RP-EVAL-009`, `DEC-020`: Delta rule verified, but linear mixer coupling regresses (-414 B) via collinearity with Order-1. Quarantined from linear mixer. |
| **P10** | `INV-017` / `018` | Domain C | H3 | **Retrieval Audit & Dedicated Single K=6 Champion**: Full real-engine cross-corpus benchmark. | **COMPLETED** | `RP-EVAL-009`, `DEC-019`: Debunked toy 18.5k claim; Single K=6 established as general-text standard (-5,485 B over K=8). |
| **P11** | `INV-021` | Domain C | H4 | **Unified Stratified Retrieval (U-RCPP)**: 524k slots, slot 0 = Long K=12, slot 1 = Short K=6 under Query-Before-Update invariant. | **VALIDATED RECORD BREAKING** | `RP-EVAL-010`, `DEC-021`: **Unanimous 10/10 win** (-8,297 B over Single K=6, -34,570 B over Single K=8); crushed XML to **109,648 B (0.8772 BPC)** and Wikipedia to **293,617 B (2.3489 BPC)** at CF=45. Promoted to canonical default. |
| **P12** | `INV-022` | Domain C / I | H4 | **Regime-Conditioned Residual Modeling (RC-ARM) & Martingale Invariant**: Adjacent-bit error feedback audit. | **COMPLETED & REJECTED** | `DEC-022`: Disproved intra-byte error feedback; adjacent-bit residuals are orthogonal martingale differences. Confined residual modeling strictly to inter-byte lags. |
| **P13** | `INV-023` | Domain E / C | H4 | **Scale-Stratified Retrieval Confidence & Gradient Invariant**: Independent confidence scaling for long vs short retrieval. | **COMPLETED & PRESERVED** | `RP-EVAL-011`, `DEC-023`: Over-stretching long retrieval logits causes gradient destabilization on terminating mismatch bytes. Preserved uniform $\alpha=45$ as Pareto-optimal. |
| **P14** | `INV-024` | Domain E / I | H5 | **Structural 6-Regime RG-MoE**: Semantic regime decomposition (TAG, LONG, SHORT, ALPHA, SPACE, OTHER). | **VALIDATED RECORD BREAKING** | `RP-EVAL-011`, `DEC-024`: **Unanimous 10/10 win** saving **-49,845 bytes (-1.68%)** across all 10 fixtures. Crushed enwik8 to **285,965 B (2.2877 BPC)** and XML to **105,675 B (0.8454 BPC)**. Promoted to canonical default. |
| **P15** | `INV-025` | Domain C | H5 | **Word-Aligned Retrieval-Conditioned Prediction (W-RCPP)**: Token/word boundary aligned retrieval hashing. | **COMPLETED & REJECTED** | `RP-EVAL-012`, `DEC-025`: Disproved unverified word pointers; branching entropy in prose causes 75% to 87% miss rate and gradient shock. Formally rejected. |
| **P16** | `INV-026` | Domain E | H5 | **Structural 7-Regime RG-MoE with Word-Initial Gating**: Multi-scale context gating without cartesian sparsity. | **VALIDATED RECORD BREAKING** | `RP-EVAL-012`, `DEC-026`: **9/10 win** saving **-5,285 bytes (-0.18%)** across 10 fixtures. Crushed `enwik8 [0-1 MB]` to **285,101 B (2.2808 BPC)** and 100k to **31,415 B (2.5132 BPC)**. Promoted to production default. |
| **P17** | `INV-027` | Domain D | H6 | **Dense Structural Preprocessing for XML & Wikipedia Attributes**: Schema-preserving tag transformations. | **PLANNED** | Evaluate dictionary-free reversible token and tag remapping to compress high-frequency XML attributes. |
| **P18** | `INV-028` | Domain C / E | H6 | **Long-Horizon Multi-Megabyte Benchmark (5 MB)**: Scaled validation of 7-Regime RG-MoE + U-RCPP. | **VALIDATED RECORD BREAKING** | `RP-EVAL-013`: **1,416,155 B (2.2658 BPC)** on 5 MB enwik8. Smashed Horizon 2 by **-86,790 B (-5.77%)** and stock baseline by **-209,937 B (-12.91%)** with 100% bit-exact recovery. |
| **P19** | `INV-029` | Domain A / C | H6 | **Independent Forensic Audit of Horizon 5 Lineage, Reproducibility & Physical Memory**: Independent verification of 10 fixtures, 5 MB result, Silesia MR regression, and process memory audit. | **COMPLETED & QUALIFIED** | `RP-EVAL-014`: 10 fixtures reproduced bit-for-bit (-5,285 B); 5 MB reproduced (1,416,155 B); MR regression (+577 B) proven 100% due to `delta_lr: 10->20`; process RSS audited at 14.7 MiB (100k), 18.2 MiB (1M), 33.0 MiB (5M). |
| **P20** | `INV-030` | Domain B / E | H6 | **Controlled Multi-Scale Scaling & Distributional Characterization**: Prefix & non-prefix scaling across 14 slices (100k to 10M), gain attribution (MoE vs Retrieval vs Synergy), and 8 heterogeneous held-out corpora. | **VALIDATED RECORD BREAKING** | `RP-EVAL-015`: Proved super-linear scaling law (5.5% -> 13.5%); established retrieval dominance (62.2% of gain at 10M); discovered 7.39M table collisions; achieved 8/8 wins on held-out corpora (-30.0% chemical, -23.3% spreadsheet, -10.2% Polish). |
| **P21** | `INV-031` | Domain C | H6 | **Value-Ranked Utility Eviction (VR-U-RCPP)**: Zero-cost 4-bit packed utility hysteresis shielding proven anchors from collision churn. | **VALIDATED RECORD BREAKING** | `RP-EVAL-016`, `DEC-027`: **-12,512 B win on 10 MB (2,795,085 B / 2.2361 BPC)**; **-3,132 B win on 5 MB (1,413,023 B / 2.2608 BPC)**; **-77 B win on 1 MB (285,024 B)**; 9/10 fixture win (-553 B net); strict 4.00 MiB table parity (0 extra bytes). Promoted to canonical default. |
| **P22** | `INV-032` | Domain C / G | H7 | **Streaming Chunked Circular Buffering for 100 MB Strict 16.5 MB Commit**: Bounded circular history window ($W = 4\text{ MiB}$) with streaming 64 KiB I/O. | **VALIDATED RECORD BREAKING** | `RP-EVAL-018`, `DEC-028`: Unified `CircularHistory` and chunked stream I/O; **100% mathematical bit-identity** on $\le 4\text{ MiB}$ inputs; total OS process commit memory strictly capped at **$14.71\text{ MiB}$** across all scales up to 100 MB (`enwik8`), meeting $\le 16.5\text{ MiB}$ budget with headroom. |
| **P23** | `INV-033` | Domain C | H7 | **2-Way Set-Associative Multi-Timescale Retrieval**: Dual-way associativity per bucket (2 Long + 2 Short) with utility hysteresis. | **VALIDATED RECORD BREAKING** | `RP-EVAL-018`, `DEC-029`: Under exact 4.00 MiB parity, smashed full 100 MB `enwik8` to **27,618,012 B (2.2094 BPC)** (**-98,685 B win** over 1-way); **10/10 canonical fixtures won** (-2,630 B net, 2,903,188 B total); promoted to canonical default. |
| **P24** | `INV-034` | Domain D | H7 | **Dense Structural Preprocessing for XML & Wikipedia Attributes**: Schema-preserving tag transformations. | **VALIDATED & BENCHMARKED** | `RP-EVAL-018`: Dictionary-free closed schema token compaction saves -99 B on 100k and -843 B on 1 MB; 100% bit-exact invertible. |
| **P25-A** | `INV-035A` | Domain C / G | H8 | **Modular Cyclic Distance Addressing**: Eliminate 256 MiB wrap-around defect and underflow panic across all retrieval models. | **VALIDATED RECORD BREAKING** | `RP-EVAL-019`, `DEC-030`: Proved modular delta cyclic distance; eliminated 256 MiB boundary failure; clean 10/10 sweep on canonical suite (-2,590 B win, 2,902,922 B total); smashed 25 MB enwik8 to **6,941,751 B / 2.2214 BPC (-24,510 B win)** with 100% bit-exact decode and flat 14.72 MiB commit. |
| **P25-B** | `INV-035B` | Domain C / G | H8 | **1 GB `enwik9` Scalability Milestone**: Scale streaming engine to 1,000,000,000 bytes. | **VALIDATED RECORD BREAKING** | `RP-EVAL-021`, `DEC-033`: Smashed 1,000,000,000 bytes to **241,315,198 B (1.9305 BPC / 4.144x ratio)**; peak commit **14.77 MiB** (budget $\le 16.50\text{ MiB}$); 3.72 position wraps crossed; 100% bit-exact SHA-256 match. |
| **P26** | `INV-036` | Domain C | H8 | **4-Way Set Associativity & Skewed 2-Choice Hashing**: Advanced cache micro-architectures under strict 4.00 MiB parity. | **VALIDATED RECORD BREAKING** | `RP-EVAL-020`, `DEC-031`: **9/10 canonical fixture sweep (-921 B net win, 2,902,001 B / 2.5367 BPC)**; super-linear scaling on enwik8 (-127 B on 1M, -2,187 B on 5M, -4,630 B on 10M, **-36,540 B on 25M to 6,929,721 B**, **-48,150 B on 100M to 27,569,862 B / 2.2056 BPC**); strict 4.00 MiB parity (131k sets x 8 slots); 100% bit-exact decode. Promoted to canonical default. |
| **P28** | `INV-038` | Domain G | H8 | **Reciprocal Division Acceleration & Loop Fusion**: Eliminate 38% pipeline integer division bottleneck. | **VALIDATED & PROMOTED** | `DEC-032`: Profiled pipeline; proved dot_moe operates at 685M ops/sec (1.4 ns); fused update_moe base/delta loops (50% arithmetic cut); deployed exact 64-bit reciprocal lookup table (1,382M ops/sec, 1.70x speedup, 0 mismatches); 100% bit-exact identity. |
| **P27** | `INV-037` | Domain D | H8 | **Streaming XML Boilerplate Compaction & Format Architecture**: Streaming reversible XML transform (`b"ZW"` format) with dynamic auto-detection. | **VALIDATED RECORD BREAKING** | `RP-EVAL-022`, `DEC-034`: **-62,358 B win on 100 MB enwik8 (27,507,504 B / 2.20060 BPC)**; -110,508 B win over H7; decode speed up +30.1% to 793.3 KB/s; flat 14.73 MiB commit; 100% bit-exact SHA-256 match. |

---

## 3. Immediate Action Plan

1. **Production Engine Baseline (Hardened Zenith Champion)**:
   - Canonical 7-Regime RG-MoE (`moe_regimes: 7`, `moe_base_lr: 20`, `moe_delta_lr: 20`, `moe_apm_per_regime: true`).
   - 4-Way Set-Associative Value-Ranked Stratified Retrieval with Modular Cyclic Distance Addressing (4-Way VR-U-RCPP: 131,072 sets $\times$ 8 slots = 1,048,576 slots of $u32$ = 4.00 MiB; 4 Long ways, 4 Short ways, 4-bit utility hysteresis, `rcpp_assoc_mode = 4`, $\alpha = 45$).
   - Bounded-Memory Circular History ($W = 4\text{ MiB} = 4,194,304\text{ bytes}$) with 64 KiB chunked streaming I/O (`compress_stream` / `decompress_stream`).
   - OS Physical Memory: **Strictly invariant at $14.71\text{ MiB}$ commit** across all scales up to 100 MB ($\le 16.5\text{ MiB}$ ceiling fully satisfied).
   - 100% bit-exact lossless round-trip verified on all fixtures, 24/24 unit tests passing.
   - Benchmark Standards:
     - `enwik8 100 KB`: 31,411 B (2.5129 BPC)
     - `enwik8 1 MB`: **284,487 B (2.2759 BPC)** (-127 B win over 2-way)
     - `enwik8 5 MB`: **1,406,865 B (2.2510 BPC)** (-2,187 B win over 2-way)
     - `enwik8 10 MB`: **2,786,526 B (2.2292 BPC)** (-4,630 B win over 2-way)
     - `enwik8 25 MB`: **6,929,721 B (2.2175 BPC)** (-36,540 B win over H7 2-way)
     - `enwik8 100 MB`: **27,569,862 B (2.2056 BPC)** (-48,150 B win over 2-way, -146,835 B over 1-way)
     - `enwik9 1 GB`: **241,315,198 B (1.9305 BPC / 4.144x ratio)** [14.77 MiB commit, 100% bit-exact]
     - 10 Canonical Fixtures: **2,902,001 B** (-921 B win over 2-way, -3,511 B over 1-way; 9/10 clean sweep)
2. **Horizon 8 Strategic Roadmap**:
   - 1 GB `enwik9` scaling milestone (`INV-035B`) [Completed & Validated: 241,315,198 B / 1.9305 BPC / 14.77 MiB commit].
   - AVX2 SIMD acceleration & throughput pipeline optimization (`INV-038`).
   - End-to-end streaming XML preprocessing integration (`INV-037`).
