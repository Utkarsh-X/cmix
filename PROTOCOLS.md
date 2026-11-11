# STANDARD OPERATING PROTOCOLS: GATED VERIFICATION & HIGH-VELOCITY RESEARCH

> **Status**: ACTIVE & MANDATORY  
> **Adopted**: 2026-11-11  
> **Scope**: All compression experiments, subagent researches, and benchmark evaluations across `research/cmix`.

---

## 1. Executive Summary

This protocol governs the testing, benchmarking, and verification lifecycle for the `cmix` text compression engine lineage. It reconciles two non-negotiable imperatives:
1. **Zero Compromise on Correctness**: No code is ever merged to `master` without 100% bit-exact SHA-256 lossless roundtrip decompression verification.
2. **Maximum Development Velocity**: Zero CPU cycles are wasted decompressing neutral or regressive experiments.

---

## 2. The Gated Verification Lifecycle

Decompression in `cmix` requires evaluating the identical neural networks, PPMd context models, PAQ8 predictors, and multi-layer mixers as compression, consuming **~50% of total run time**. 

Under this protocol, testing follows a strict **3-Tier Stage Gate**:

```mermaid
flowchart TD
    A["Code Change Implemented\n(Isolated Branch exp/...)"] --> B["Tier 1: 15KB Smoke Screen\n(test_15k.dat, ~1.5 min)"]
    B --> C{"15KB Invertible\n& Size OK?"}
    C -- "No (Crash/Regression)" --> Z["Immediate Revert / Fix"]
    C -- "Yes" --> D["Tier 2: 100KB Intermediate Screen\n(enwik8_100kb, Compress-Only)"]
    D --> E{"100KB Delta\nvs Master Record?"}
    E -- "Regression / Neutral (>= 0 B)" --> Z
    E -- "Win (< 0 B)" --> F["Verify 100KB Decompression\n(SHA-256: 581BEE97...)"]
    F --> G["Tier 3: 1MB Production Scale\n(enwik8_1mb, Compress-Only)"]
    G --> H{"1MB Delta\nvs Master Record?"}
    H -- "Regression (> 0 B)" --> Z
    H -- "Win / Record (<= 0 B)" --> I["Verify 1MB Decompression\n(SHA-256: 369B6889...)"]
    I --> J["Merge to Master\nUpdate LEDGER.md\nTag New World Record"]
```

---

## 3. Tiered Testing Specifications

### Tier 1: Smoke & Pointer Safety (`test_15k.dat`, 15,000 bytes)
- **Purpose**: Verify compilation, ABI compatibility, zero null dereferences, zero heap corruption, and basic invertibility.
- **Execution**: Full roundtrip (Compress + Decompress).
- **Runtime**: ~1.5 to 2.0 minutes.
- **Passing Condition**: 100% bit-exact SHA-256 match (`A7C22EFF48842CE33DA9193B0DBFF2B5EDA5BD694BD7D515C11E288779706DD0`) and size $\le$ baseline control.

### Tier 2: Intermediate Screen (`corpora/enwik8/enwik8_100kb`, 100,000 bytes)
- **Purpose**: Rapid evaluation of cold-start model dynamics, stationary context tables, and immediate ratio delta.
- **Execution**: **Compress-First**.
  - Run `cmix_v21.exe -c <dict> <input> <comp>`.
  - Check `compressed_size` against active master record.
  - **Halt Condition**: If delta $\ge 0\text{ bytes}$, halt immediately. **Do not run decompression.**
  - **Promotion Condition**: If delta $< 0\text{ bytes}$, execute decompression pass and verify SHA-256 (`581BEE9758C531DE3795885A1ADB331B9C51BFDEEFD9A63407815479E22A9072`).
- **Runtime**: ~9 minutes (532s measured in EXP-060) for compress-only, saving ~9.5 minutes (574s measured) of decompression on failed attempts.

### Tier 3: Production Scale Benchmark (`corpora/enwik8/enwik8_1mb`, 1,000,000 bytes)
- **Purpose**: True world-record validation: asymptotic table load, long-distance context correlation, and bits-per-character (bpc) density.
- **Execution**: **Win-Gated Decompression**.
  - Run `cmix_v21.exe -c <dict> <input> <comp>`.
  - If compressed size $\le$ master record, immediately trigger decompression and verify SHA-256 (`369B688978F649681136198FB96DB14C1616756260C55FB4B65E9BC049552CAD`).
  - If compressed size $>$ master record, log the regression and revert cleanly without decompressing.
- **Runtime**: ~31–38 minutes (`1,874s` measured on EXP-053 baseline) for compress-only, saving ~31–38 minutes (`1,836s` measured) of decompression on regressions.
- **Why Tier 3 Is Required Before `master` Merge (Even After Tier 1 & Tier 2 Pass)**:
  - **False Positives on 100KB**: In **EXP-057**, 15KB tied (`2,995 B`) and 100KB dropped by **$-6\text{ B}$** (`19,363 B`), yet **1MB regressed by $+93\text{ B}$** (`171,912 B`) once steady-state multi-article topic shifts started past ~200 KB.
  - **False Negatives on 100KB**: In **EXP-058**, 100KB showed **$+1\text{ B}$** noise (`19,370 B` at <0.4% hash table fill), yet **1MB won by $-4\text{ B}$** (`171,815 B`) once hash collisions ramped up.
  - **Batching Option for Higher Velocity**: When iterating rapidly on multiple orthogonal changes, small independent Tier-2 wins can be stacked/batched before running one combined Tier-3 1MB verification gate instead of running a 35-minute 1MB pass after every single micro-edit.

---

## 4. Hardware & Memory Ceiling Rule

- **Host RAM Budget**: The host machine has 15.3 GB physical RAM.
- **Hard Ceiling**: Total resident process memory for `cmix_v21.exe` must **never exceed 10.0 GB**.
- **Reason**: Any allocation beyond 10 GB risks triggering OS page swapping to disk, which collapses throughput by $10\times$ to $50\times$.
- **Audit Requirement**: Every table expansion (e.g. BigTab ContextMap, DSM, Indirect models) must have its theoretical heap allocation verified in a standalone audit script before compiling into the main engine.

---

## 5. Parallel Subagent Research Protocol

- **Single-Threaded Coordinator**: The primary agent exclusively owns the C++ build pipeline, git branches, and benchmark execution to maintain absolute state coherence.
- **Background Research Subagents**: Subagents are dispatched in parallel to:
  1. Reverse-engineer reference algorithms (e.g., Ex-Girlfriend, PAQ8, PPMd).
  2. Audit data structures and calculate exact byte allocations.
  3. Test compiler ABI quirks, SIMD intrinsics, and compile test harnesses in `scratch/`.
  4. Write surgical patch proposals.
- **Subagent Context Hygiene**: Subagents run in isolated contexts, returning evidence-backed reports with verified line numbers, formulas, and test outcomes without bloating coordinator memory.

---

## 6. Ledger & Accountability Standards

1. Every experiment is permanently documented in `experiments/LEDGER.md` regardless of whether it succeeded, tied, or regressed.
2. Regressions must include a documented **Root-Cause Diagnosis** explaining *why* the hypothesis failed at scale.
3. Only verified, invertible improvements are merged into `master`.
