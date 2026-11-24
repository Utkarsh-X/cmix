# RP-EVAL-019: Post-Horizon 7 Independent Audit, Architecture Verification, and Strategic Research Plan

**Document ID**: `RP-EVAL-019`  
**Classification**: Authoritative Independent Audit & Research Roadmap  
**Date**: 2026-11-24  
**Author**: Research & Architecture Discovery Agent  
**Status**: COMPLETED & VERIFIED  

---

## Executive Summary

Following the completion of Horizon 7, an independent forensic audit of the Zenith compression engine was conducted to establish a verified baseline before scaling toward 1 GB `enwik9`.

This audit investigated five critical dimensions:
1. **Position Representation & Long-Stream Addressing**: Discovered a critical defect in the retrieval table: positions were stored using a masked absolute representation `((pos - k + 1) as u32) & 0x0FFFFFFF` (lower 28 bits) rather than relative window offsets. This introduces an arithmetic underflow vulnerability at wrap boundaries and causes **100% retrieval failure for all stream positions beyond 256 MiB ($2^{28}$ bytes)**.
2. **Streaming Engine & Archive Format**: Audited `compress_stream`, `decompress_stream`, and the 6-byte `ZX` header. Established that while the archive header `u32` length safely supports inputs up to 4.29 GB (sufficient for 1 GB `enwik9`), `total_len: Option<u64>` silently writes an empty archive if `None` is passed, and evaluation utilities (`MixEval`, `Evolve`) still perform full-file heap allocations.
3. **Memory Metrics Reconciliation**: Reconciled Windows OS physical memory metrics (`PROCESS_MEMORY_COUNTERS_EX`). Clarified that the reported ~14.71 MiB is the process **Commit Charge / Private Commit** (`PeakPagefileUsage`), which strictly obeys the $\le 16.5\text{ MiB}$ budget across all input scales up to 100 MB ($O(1)$ scaling). However, the physical **Resident Working Set (RSS)** (`PeakWorkingSetSize`) is ~18.25 MiB due to ~3.5 MiB of mapped OS binary image and runtime DLL pages.
4. **Experiment Provenance & Paired Replication**: Reconciled the 1,000,000-byte typographical discrepancy in the Horizon 7 10-fixture aggregate input size (actual: 9,152,089 B vs reported: 8,152,089 B). Conducted a contemporaneous paired replication of 1-way vs 2-way set-associative retrieval under strict 4.00 MiB memory parity, independently verifying a clean sweep of **10/10 wins**, **-2,630 bytes net win**, and **100% bit-exact round-trip decompression**.
5. **Evolutionary Optimizer Audit**: Audited `evolution.rs` and identified lack of candidate decompression verification, incomplete crossover inheritance of MoE/ARM parameters, and full-file memory loading.

---

## 1. Section A: Current Architecture Verification

### 1.1 Source-Level Architectural Composition
The current Zenith engine (`zenith/src/context_mixer.rs`) comprises:
- **Entropy Coding Pipeline**: Carry-free 32-bit arithmetic bit range coder (`BitRangeCoderStream` and `BitRangeDecoderStream`) operating over reusable 64 KiB chunked I/O buffers.
- **Neural Logistic Regression Mixer**: Online Perceptron mixer with Stochastic Gradient Descent (SGD) updating weights conditioned on partially decoded byte bit-prefixes (`curr_byte` 1..255).
- **Residual Gated Mixture-of-Experts (RG-MoE)**: 7 semantic regimes (TAG, LONG_MATCH, SHORT_MATCH, ALPHA_INIT, ALPHA_MID, SPACE, OTHER) with dual learning rates (`base_lr = 20`, `delta_lr = 20`).
- **Stratified Adaptive Probability Map (APM)**: 1,792 independent APM contexts ($256 \times 7$ regimes) performing piecewise linear probability calibration.
- **Linear Feature Ensemble (10 models)**:
  1. Order-1 hash context ($65,536$ states).
  2. Order-2 hash context ($1,048,576$ states).
  3. Order-3 hash context ($2,097,152$ states).
  4. Order-4 hash context ($2,097,152$ states).
  5. Order-6 64-bit rolling context ($2,097,152$ states).
  6. WordModel ($65,536$ states).
  7. BracketModel (XML structural depth & quote matching).
  8. MatchModel (recent 4-byte match tracking via 262k entries).
  9. RcppModel (2-Way set-associative long-range retrieval).
  10. Static bias.
- **Bounded-Memory Rolling Circular History**: Unified `CircularHistory` buffer ($W = 4\text{ MiB} = 4,194,304\text{ bytes}$) shared between `MatchModel` and `RcppModel`.
- **2-Way Set-Associative Multi-Timescale Retrieval (2-Way VR-U-RCPP)**:
  - Table allocation: 262,144 sets $\times$ 4 slots of `u32` = 1,048,576 slots ($4.00\text{ MiB}$).
  - Slots 0..1: Long-range head ($K=12$, Ways 0..1).
  - Slots 2..3: Short-range head ($K=6$, Ways 0..1).
  - Utility Hysteresis: 4 bits ($0..15$).

### 1.2 Current Canonical Configuration
```json
{
  "learning_rates": [16, 32, 48, 64, 80, 96, 64, 128, 48, 160],
  "initial_weights": [100, 150, 200, 250, 300, 300, 200, 350, 150, 400],
  "apm_rate": 32,
  "match_confidence_factor": 60,
  "rcpp_confidence_factor": 45,
  "rcpp_conf_factor_long": 0,
  "rcpp_min_len": 6,
  "rcpp_window_size": 4194304,
  "hrccp_enabled": false,
  "urcpp_enabled": true,
  "rcpp_vr_enabled": true,
  "rcpp_2way_associative": true,
  "arm_enabled": false,
  "arm_rate": 32,
  "arm_bins": 3,
  "arm_threshold": 300,
  "arm_post_apm": false,
  "moe_enabled": true,
  "moe_regimes": 7,
  "moe_base_lr": 20,
  "moe_delta_lr": 20,
  "moe_apm_per_regime": true
}
```

### 1.3 Repository & Binary Provenance
- **Git Commit**: `07a726894bbb044860589e8c8d8b3f5b98bc1bbe` (with Zenith H7 committed at `2a24b7ba7611237df6cb1d7ba5d96dd15a4b72fe`).
- **Target Release Binary**: `zenith/target/release/zenith.exe`
- **Binary SHA-256**: `64575dfbae9392124744b981e9f28d48ddbae7f0fb6fe19535b86e2ff060e2c0`
- **Compiler Target**: `x86_64-pc-windows-msvc`, Rust 1.85+ (profile: `opt-level = 3`, `lto = true`, `codegen-units = 1`).
- **Test Suite Status**: 17 unit tests passing (0.05s execution time).

### 1.4 Differences Between Documented and Implemented Architecture
1. **Addressing Scheme**: RP-EVAL-018 Section 4 documented a "22-bit relative window offset encoding" for scaling to 1 GB. However, the Rust source code in `context_mixer.rs` was never updated with relative offsets; it remained a 28-bit masked absolute position.
2. **Streaming Scope**: Streaming chunked I/O was implemented for `mix-compress` and `mix-decompress`, but `mix-eval`, `evolve`, and `compress_with_config` still perform full in-memory file buffers (`fs::read`).
3. **Archive Format Limitations**: Header length is stored as a 32-bit integer `u32`, which supports streams up to $4.29\text{ GB}$ (adequate for 1 GB `enwik9`, but not for general $>4\text{ GB}$ streams). Passing `total_len = None` results in silent termination without compression.

---

## 2. Section B: Horizon 7 Audit Findings

### Issue 1: 28-Bit Position Masking, Wrap-around Cliff at 256 MiB, and Underflow Vulnerability
- **Source Location**: `zenith/src/context_mixer.rs` lines 659-663, 707-711, 752-756, 790-794, 937, 945, 968, 998, 1006, 1029, 1060, 1065, 1099, 1104.
- **Severity**: **CRITICAL / IMMEDIATE BLOCKER FOR 1 GB**.
- **Description**:
  When storing positions in the 2-way and 1-way VR tables, the implementation stores:
  ```rust
  let new_val = ((pos - k + 1) as u32) & 0x0FFFFFFF;
  ```
  On lookup, it reconstructs candidate start position via:
  ```rust
  let c_start = ((c & 0x0FFFFFFF) as usize) - 1;
  ```
- **Consequences**:
  1. **Arithmetic Underflow Panic**: When `pos - k + 1 = 2^{28} = 268,435,456`, `new_val = 0`. On lookup, `c & 0x0FFFFFFF = 0`. Evaluating `0usize - 1` causes an arithmetic underflow panic in debug mode, or wraps to `usize::MAX` in release mode. Evaluating `hist.is_range_valid(usize::MAX, len)` causes an arithmetic overflow panic on `start + len`.
  2. **Total Retrieval Deactivation Beyond 256 MiB**: For any position $pos \ge 256\text{ MiB}$, `c & 0x0FFFFFFF` produces an absolute position in $0..2^{28}-1$. The circular history check:
     $$\Delta = pos - c_{\text{start}} \ge 256\text{ MiB} > 4\text{ MiB}$$
     Consequently, **every single retrieval candidate is falsely rejected as expired**. The retrieval hit rate drops to exactly zero for the remainder of the 1 GB stream.
- **Recommended Correction**:
  Adopt **Modular Cyclic Distance Addressing (Modular Delta)**:
  Store the candidate start position modulo $2^{28}$:
  ```rust
  let c_pos = ((pos - k) as u32) & 0x0FFFFFFF;
  self.head_2way[idx][way] = ((util as u32) << 28) | c_pos;
  ```
  On lookup at `curr_start = pos - k`:
  ```rust
  let c_pos = (entry & 0x0FFFFFFF) as usize;
  let delta = curr_start.wrapping_sub(c_pos) & 0x0FFFFFFF;
  if delta <= hist.window_size && delta > 0 {
      let c_start = curr_start - delta;
      // c_start is mathematically guaranteed to be within [pos - W, pos)
  }
  ```
  This formulation:
  - Eliminates the `- 1` underflow risk.
  - Computes exact cyclic distance modulo $2^{28}$. Because $W = 4\text{ MiB} = 2^{22} \ll 2^{28}$, candidates wrap cyclically and seamlessly across 1 GB, 5 GB, or infinite stream lengths.
- **Blocks Larger-Scale Operation**: **YES**. Must be resolved prior to 1 GB `enwik9`.

---

### Issue 2: Streaming Engine Unknown-Length Silencing and In-Memory CLI Evaluators
- **Source Location**: `zenith/src/context_mixer.rs` lines 1722-1730; `zenith/src/main.rs` lines 366, 419.
- **Severity**: **HIGH**.
- **Description**:
  1. `compress_stream` accepts `total_len: Option<u64>`. When `total_len` is `None`, it executes `let total = total_len.unwrap_or(0)`. It writes a 6-byte header with length 0 and immediately exits with `Ok(6)`.
  2. CLI subcommands `mix-eval` and `evolve` call `fs::read(&input)`, loading the full input file into RAM.
- **Consequences**:
  Piped stdin streams (`cat data | zenith mix-compress -`) fail silently, producing empty 6-byte archives. Running evaluation tools on 1 GB files causes out-of-memory spikes.
- **Recommended Correction**:
  Enforce explicit file size validation on CLI entry points. Ensure evaluation commands stream in chunks.
- **Blocks Larger-Scale Operation**: Blocks pipe streaming; does not block CLI `mix-compress` when file metadata is available.

---

### Issue 3: Memory Measurement Reconciliation & Operating Ceiling
- **Source Location**: `scratch/audit_streaming_resources.py` lines 42-43; `RP-EVAL-018` Section 2.2.
- **Severity**: **MEDIUM / AUDIT CLARITY**.
- **Description**:
  Windows memory counters in `PROCESS_MEMORY_COUNTERS_EX`:
  - `PeakPagefileUsage`: Total peak commit charge of private pages allocated to the process.
  - `PeakWorkingSetSize`: Total peak physical RAM pages resident in memory.
  Previous documentation referred to `PeakPagefileUsage` as "Peak Private Commit" and compared it against the "16.5 MiB working set budget".
- **Reconciliation**:
  - **Peak Private Commit Charge**: **14.71 MiB - 14.72 MiB** across all scales (100k, 1M, 5M, 10M, 25M, 100M). This metric is strictly invariant to input length and complies with the 16.5 MiB budget with 1.78 MiB of headroom.
  - **Peak Physical Working Set RSS**: **18.23 MiB - 18.25 MiB** on encode, and **18.29 MiB** on decode. This exceeds 16.5 MiB because Windows maps the executable image (`zenith.exe`), runtime DLLs (`ntdll.dll`, `kernel32.dll`, `ucrtbase.dll`), thread stacks, and OS page tables into the working set (accounting for ~3.5 MiB of mapped read-only OS overhead).
- **Recommended Correction**:
  Clearly separate Application Commit Charge (14.71 MiB) from OS Working Set RSS (18.25 MiB) in all future reporting.
- **Blocks Larger-Scale Operation**: **NO**. The memory consumption is $O(1)$ flat.

---

### Issue 4: Experiment Provenance & Contemporaneous Paired Re-Evaluation
- **Source Location**: `RP-EVAL-018` Section 3.2; `scratch/audit_scale_100mb_2way.py` line 61.
- **Severity**: **MEDIUM / SCIENTIFIC REPRODUCIBILITY**.
- **Description**:
  1. The 10-fixture aggregate input size was reported as 8,152,089 B instead of the actual sum of 9,152,089 B (a 1,000,000 B clerical typo).
  2. `scratch/audit_scale_100mb_2way.py` hardcoded `prev_1way = 27716697` rather than executing a contemporaneous paired 1-way run.
- **Verification Performed**:
  Executed `scratch/audit_controlled_1way_vs_2way.py` as an automated contemporaneous paired run across all 10 canonical fixtures using binary `64575dfbae9392124744b981e9f28d48ddbae7f0fb6fe19535b86e2ff060e2c0` at commit `07a7268`.
- **Verified Results**:

| Fixture | Input (B) | 1-Way Baseline | 2-Way Associative | Delta (B) | Delta (%) | Round-Trip Invertible |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `enwik8_0_1mb` | 1,000,000 | 285,024 B | **284,611 B** | -413 B | -0.14% | 100% SHA-256 Match |
| `enwik8_25_26mb` | 1,000,000 | 304,450 B | **303,986 B** | -464 B | -0.15% | 100% SHA-256 Match |
| `enwik8_50_51mb` | 1,000,000 | 305,662 B | **305,206 B** | -456 B | -0.15% | 100% SHA-256 Match |
| `alice29` | 152,089 | 43,909 B | **43,906 B** | -3 B | -0.01% | 100% SHA-256 Match |
| `silesia_xml` | 1,000,000 | 105,145 B | **105,081 B** | -64 B | -0.06% | 100% SHA-256 Match |
| `silesia_dickens` | 1,000,000 | 279,078 B | **278,588 B** | -490 B | -0.18% | 100% SHA-256 Match |
| `silesia_ooffice` | 1,000,000 | 489,574 B | **489,313 B** | -261 B | -0.05% | 100% SHA-256 Match |
| `silesia_mr` | 1,000,000 | 224,063 B | **224,036 B** | -27 B | -0.01% | 100% SHA-256 Match |
| `silesia_mozilla` | 1,000,000 | 651,407 B | **651,280 B** | -127 B | -0.02% | 100% SHA-256 Match |
| `silesia_webster` | 1,000,000 | 217,506 B | **217,181 B** | -325 B | -0.15% | 100% SHA-256 Match |
| **TOTAL SUITE** | **9,152,089** | **2,905,818 B** | **2,903,188 B** | **-2,630 B** | **-0.09%** | **W: 10 / L: 0 / T: 0** |

All outputs saved with SHA-256 hashes in [`scratch/audit_controlled_1way_vs_2way_results.json`](file:///E:/compress/scratch/audit_controlled_1way_vs_2way_results.json).

---

### Issue 5: Evolutionary Optimizer Architecture Limitations
- **Source Location**: `zenith/src/evolution.rs` lines 20-25, 86-107, 221-238.
- **Severity**: **MEDIUM**.
- **Description**:
  1. `evaluate_candidate` only measures compression length; it never performs decompression round-trip verification during generation cycles.
  2. `crossover` only crosses 5 fields (`learning_rates`, `initial_weights`, `apm_rate`, `match_confidence_factor`, `rcpp_confidence_factor`), ignoring `moe_base_lr`, `moe_delta_lr`, ARM parameters, and retrieval geometry.
  3. Search slice is taken from the prefix (`0..100k`), and "full corpus validation" is tested on the corpus containing that exact prefix, violating strict held-out evaluation.
- **Recommended Correction**:
  Quarantine `EvolutionLab` from guiding major architectural promotions until it incorporates held-out evaluation and round-trip verification.

---

## 3. Section C: Strategic Research Priority Reassessment

The standing queue (P25–P28) is reprioritized to ensure correctness precedes scale:

```
[P25-A] Address Hardening (Modular Delta)  -->  Prerequisite for all >256 MB scale
     |
[P25-B] 1 GB enwik9 Scalability Milestone  -->  Baseline scale validation
     |
[P26]   Retrieval Micro-Architecture       -->  4-Way sets & Skewed Hashing
     |
[P28]   Computational Efficiency & AVX2    -->  Throughput acceleration (>500 KB/s)
     |
[P27]   Reversible Streaming Transforms    -->  XML structural preprocessing
```

### Revised Priority Matrix

| Priority | Identifier | Domain | Description | Status |
| :---: | :---: | :---: | :--- | :---: |
| **P25-A** | `INV-035A` | Correctness | **Modular Cyclic Distance Addressing**: Implement and test modular delta retrieval representation to eliminate 256 MiB wrap-around and underflow defects. | **IMMEDIATE** |
| **P25-B** | `INV-035B` | Scalability | **1 GB `enwik9` Scalability Milestone**: Execute bit-exact streaming compression/decompression on 1,000,000,000 bytes under $O(1)$ memory. | **QUEUED** |
| **P26** | `INV-036` | Retrieval | **4-Way Set Associativity & 2-Choice Skewed Hashing**: Investigate 4-way sets ($131,072 \times 8$ slots) and dual-hash choices under strict 4.00 MiB memory parity. | **QUEUED** |
| **P28** | `INV-038` | Performance | **AVX2 SIMD Acceleration**: Accelerate dot products and activations to increase throughput $>500\text{ KB/s}$ with bit-exact numerical determinism. | **QUEUED** |
| **P27** | `INV-037` | Preprocessing | **Streaming Structural XML Compaction**: Integrated streaming schema token compaction on 100 MB Wikipedia XML. | **QUEUED** |

---

## 4. Section D: Proposed Phased Investigation Plan

### Phase 1: Addressing Hardening (`INV-035A`)
- **Objective**: Deploy modular delta position encoding across all retrieval and match models in `zenith/src/context_mixer.rs`.
- **Hypothesis**: Replacing masked absolute position with modular cyclic distance eliminates the 256 MiB boundary failure and underflow risk while retaining 100% bit-exact parity on files $\le 256\text{ MiB}$.
- **Baseline**: Current release binary (`64575dfbae9392124744b981e9f28d48ddbae7f0fb6fe19535b86e2ff060e2c0`).
- **Required Changes**:
  - In `RcppModel::on_byte_start`: decode `c_start = curr_start - delta` where `delta = curr_start.wrapping_sub(c_pos) & 0x0FFFFFFF`.
  - In `RcppModel::on_byte_start`: store `c_pos = curr_start & 0x0FFFFFFF`.
  - In `MatchModel`: apply modular delta distance `pos.wrapping_sub(prev_u32)`.
- **Correctness Criteria**:
  - Synthetic boundary tests crossing $2^{28}$ pass with 100% bit-exact recovery.
  - All 10 canonical fixtures reproduce identical compressed bytes.
  - Full 100 MB `enwik8` reproduces identical 27,618,012 bytes.
- **Falsification Threshold**: Any decompression failure, underflow panic, or compressed byte divergence on existing fixtures.

### Phase 2: 1 GB `enwik9` Scalability Milestone (`INV-035B`)
- **Objective**: Execute full round-trip compression and decompression of 1,000,000,000 bytes.
- **Hypothesis**: Bounded circular history ($W = 4\text{ MiB}$) with modular delta addressing achieves complete 1 GB bit-exact recovery with peak private commit strictly $\le 16.5\text{ MiB}$.
- **Deliverables**: Comprehensive benchmark dossier with input/output SHA-256 hashes, timing, and memory logs.

### Phase 3: Retrieval Micro-Architecture Advancements (`INV-036`)
- **Objective**: Evaluate 4-way set-associative layouts and 2-choice hashing under strict 4.00 MiB memory parity.
- **Ablation Protocol**:
  1. 1-Way direct mapped (524k sets $\times$ 2 slots).
  2. 2-Way set associative (262k sets $\times$ 4 slots).
  3. 4-Way set associative (131k sets $\times$ 8 slots).
  4. 2-Choice skewed hashing (two independent hash functions).
- **Falsification Threshold**: If 4-way sets or 2-choice hashing regress on the 10-fixture suite or decrease throughput by $>15\%$ without saving $>1,000\text{ bytes}$, reject.

---

## 5. Section E: Immediate Next Action

The single highest-priority task is **P25-A (`INV-035A`): Addressing Hardening in `context_mixer.rs`**.

**Justification**:
1. Correctness is the non-negotiable prerequisite for all research progress.
2. Attempting a 1 GB `enwik9` run on the current binary will silently fail retrieval after 256 MiB, wasting computation and producing invalid benchmark numbers.
3. Hardening the addressing scheme makes the engine provably scalable to arbitrary stream lengths while preserving 100% bit-exact backward compatibility.

We now proceed immediately to the execution of `INV-035A`.
