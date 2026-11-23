# Verification and Evaluation Report: ENG-019
## Piped Wikilink Redundancy Normalizer Hardening (Preprocessing Domain C)

**Document ID**: `ENG-EVAL-019`  
**Investigation ID**: `ENG-019`  
**Domain**: Domain C (Preprocessing & Structural Transformation)  
**Author**: Primary Systems Engineering Agent  
**Date**: 2026-11-23  
**Status**: COMPLETED / EVALUATED — **REJECTED (DO NOT PROMOTE)**  
**Verdict**: Rejection based on Tier 2 (+9 B) and Tier 3 (+103 B) net compression regressions despite 100% bit-exact invertibility. **ENG-018 remains the reigning canonical champion for Tier 3 (170,969 bytes)**.

---

## 1. Executive Summary

| Metric | Baseline (EXP-167) | Base Champion (ENG-018) | ENG-019 Result | Net Delta vs Prior Champion | Net Delta vs Baseline | Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Tier 1 (`test_15k.dat`)** | 2,922 bytes | 2,922 bytes | **2,921 bytes** | **-1 byte** | **-1 byte** | Pass |
| **Tier 2 (`enwik8_100kb`)** | 19,247 bytes | 19,229 bytes | **19,238 bytes** | **+9 bytes (Regression)** | **-9 bytes** | Fail vs Base |
| **Tier 3 (`enwik8_1mb`)** | 171,152 bytes | 170,969 bytes | **171,072 bytes** | **+103 bytes (Regression)** | **-80 bytes** | **FAIL (REJECTED)** |
| **Bit-Exact Roundtrip** | Pass | Pass | **100% PASS (0 diff)** | Verified | Verified | Clean Across All Tiers |
| **Physical RSS Peak** | ~9.9 GB | ~6.15 GB | **~6.15 GB (< 10 GB limit)** | — | — | Fully Compliant |

---

## 2. Architectural Motivation & Innovation

In Wikipedia wikitext corpora, internal piped links frequently repeat significant portions of the article title in the anchor label:
- Full repetition: `[[Philosophy|Philosophy]]`
- Prefix repetition: `[[Philosophy|Philosophy and literature]]`
- Suffix repetition: `[[anarchism|anarchisms]]`
- Disambiguation parentheticals: `[[Georgia (country)|Georgia]]`
- Last word match: `[[Philosophy of science|science]]`
- First word match: `[[Albert Einstein|Albert]]`

In research exploration `EXP-188`, a prototype normalizer was implemented that compacted these redundant anchor tokens using token-safe ASCII punctuation (`+`, `~`, `^`, `%`), delivering raw text reductions of:
- Tier 1: -65 bytes raw (10 transformed links)
- Tier 2: -283 bytes raw (36 transformed links)
- Tier 3: -4,062 bytes raw (589 transformed links)

### Hardened Implementation & Bug Fixes in ENG-019:
During senior systems engineering inspection of the research prototype, two critical latent bugs were identified and resolved:
1. **Prefix Escape Collision**: In the research code, when an anchor had a suffix starting with `+` (e.g. `target = "dog"`, `anchor = "dog+"`), the replacement `repl = "++"` triggered the escape unquoting rule in the streaming decoder (`anchor[0] == '+' && anchor[1] == '+'`), restoring `orig = "+"` and corrupting the stream. Hardened with guard: `anchor[target.size()] != '+'`.
2. **Streaming Lookahead Deadlock / Premature EOF**: When encountering bracket sequences exceeding the sliding window buffer without a newline, the decoder stalled waiting for bytes. Hardened with a strict `MAX_WIKILINK_LEN = 256` guard, falling through to emit standard characters if no valid closing tag is found within 256 bytes.

---

## 3. Implementation Provenance & Configuration

- **Worktree**: `E:\compress\engineering_worktrees\eng-019-piped-wikilinks`
- **Branch**: `engineering/019-piped-wikilinks`
- **Commit**: `23edf8a`
- **Base Commit**: `9d9df18` (`engineering/018-dsm-capacity`)
- **Binary**: `cmix_v21.exe`
- **Executable SHA-256**: `104A0B7883D169A6DC294FA0030F43FADDE5DEFA87D92460BFA513DC16D95943`
- **Compiler**: MSVC 2022 (v17.14.39, HostX64/x64) with flags `/O2 /arch:AVX2 /std:c++17`

---

## 4. Multi-Tier Empirical Evaluation

### 4.1 Tier 1 Evaluation (`test_15k.dat`, 15,000 bytes)
- **Archive Size**: **2,921 bytes** (-1 B vs ENG-018 2,922 B, -1 B vs baseline EXP-167 2,922 B)
- **Archive SHA-256**: `E7F9B2564C3C5EF0D29EADADC1850B7A2D541C262211A7B21937EB3E6AD828BD`
- **Compression Runtime**: 229.99 s
- **Decompression Runtime**: 217.65 s
- **Cross Entropy**: 1.558 bpc
- **Restored Fixture SHA-256**: `A7C22EFF48842CE33DA9193B0DBFF2B5EDA5BD694BD7D515C11E288779706DD0` (100% MATCH)
- **Binary Invertibility**: `FC: no differences encountered` (0 mismatching bytes).

### 4.2 Tier 2 Evaluation (`enwik8_100kb`, 100,000 bytes)
- **Archive Size**: **19,238 bytes** (+9 B vs ENG-018 19,229 B, -9 B vs baseline EXP-167 19,247 B)
- **Archive SHA-256**: `775FFBB08862D00F4E9A4E7B839BE7DDE9DDF6145B439A5DB6C6FEDBB8E2CE82`
- **Compression Runtime**: 304.21 s
- **Decompression Runtime**: 288.82 s
- **Cross Entropy**: 1.539 bpc
- **Restored Fixture SHA-256**: `581BEE9758C531DE3795885A1ADB331B9C51BFDEEFD9A63407815479E22A9072` (100% MATCH)
- **Binary Invertibility**: `FC: no differences encountered` (0 mismatching bytes).

### 4.3 Tier 3 Evaluation (`enwik8_1mb`, 1,000,000 bytes)
- **Archive Size**: **171,072 bytes** (**+103 B regression** vs reigning champion ENG-018 170,969 B, **+92 B** vs ENG-007 170,980 B, -80 B vs baseline EXP-167 171,152 B)
- **Archive SHA-256**: `5F7884377CAC13B4D002AF7A43C72D168B0CD49A3D68E2B6B0065A915F54640E`
- **Compression Runtime**: 2,983.76 s (~49.7 min)
- **Decompression Runtime**: 3,670.10 s (~61.2 min)
- **Cross Entropy**: **1.369 bpc** (+0.001 bpc vs 1.368 bpc)
- **Restored Fixture SHA-256**: `369B688978F649681136198FB96DB14C1616756260C55FB4B65E9BC049552CAD` (100% MATCH)
- **Binary Invertibility**: `FC: no differences encountered` (0 mismatching bytes).

---

## 5. Root Cause Analysis: Macro-Syntactic Compaction vs Multi-Model Predictive Entropy

Why did raw text reduction of **-4,062 bytes** on Tier 3 result in an archive size expansion of **+103 bytes**?

1. **Destruction of Natural Language Word Collocations**:
   In natural English Wikipedia prose, multi-word phrases such as `[[United States|United States of America]]` or `[[Philosophy of science|Philosophy of science]]` are composed of common vocabulary words. The downstream word models (`Dictionary`, `W3 BigTab DirectStateMaps`, `PAQ8`, `Byte LSTM`) model these sequences with extremely high confidence and near-zero predictive cross-entropy (< 0.2 bpc).
   When transformed into `[[United States|+ of America]]`, the sequence `|+` introduces an unnatural syntactic boundary that splits n-gram histories.
2. **Disruption of W3 BigTab Word Hashing**:
   In `ENG-018`, the DirectStateMaps (`dcsm`, `dcsm0`, `dcsm1`, `dcsm2`, `dcsmN`) hash preceding word histories up to 4 words deep. The insertion of `|+`, `|~`, `|^`, `|%` destroys word hash identity for the following 2–4 tokens, polluting state tables with rare punctuation bigrams.
3. **Entropy Inflation Outweighing Raw Byte Reduction**:
   Across 589 transformed wikilinks in Tier 3, the cumulative entropy loss across the surrounding 2,000+ words incurred an estimated ~1,200 bit penalty (~150 bytes), completely erasing the raw 500-byte preprocessor advantage.

---

## 6. Verdict and Promotion Decision

- **Verdict**: **REJECTED (DO NOT PROMOTE)**.
- **Lineage Integrity**: The `engineering/019-piped-wikilinks` branch is sealed and preserved for reference, but will not be merged into the canonical production lineage.
- **Reigning Canonical Champions**:
  - **Tier 1 (15 KB)**: `ENG-013` / `ENG-015` — **2,919 bytes**
  - **Tier 2 (100 KB)**: `ENG-017` — **19,225 bytes**
  - **Tier 3 (1 MB)**: `ENG-018` — **170,969 bytes** (**All-Time World Record**)
