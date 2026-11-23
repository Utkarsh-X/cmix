# Research Evaluation Report: Horizon 6 Canonical Baseline Reference
**Report ID**: `RP-EVAL-017`  
**Investigation ID**: `INV-035` (Horizon 6 Canonical Baseline Architecture & Performance Reference)  
**Date**: 2026-11-23  
**Status**: Immutable Baseline Reference for Horizon 7  
**Engine Release**: `zenith v0.1.0` (commit `87123f5` / `0543556`)  
**Binary Path**: `zenith/target/release/zenith.exe`  
**Binary SHA-256**: `0C7628705E1CCF48C0CD29FDCD0078C4EC8DC39780D3C7283146144E41C17BD9`  

---

## 1. Executive Summary & Purpose

This document establishes the official, immutable reference baseline for Horizon 7. It records the exact configuration, binary hash, input fixtures, archive sizes, throughput, and physical memory measurements of the Horizon 6 champion engine across 100 KB, 1 MB, 5 MB, 10 MB, and the canonical 10-fixture evaluation suite.

No experiment in Horizon 7 may silently shift the baseline or claim compression improvements without comparing against these verified reference figures under identical evaluation conditions.

---

## 2. Canonical Horizon 6 Architecture Specification

```rust
// Zenith v0.1.0 Canonical Production Mixer Configuration
MixerConfig {
    learning_rates: [16, 32, 48, 64, 80, 96, 64, 128, 48, 160],
    initial_weights: [100, 150, 200, 250, 300, 300, 200, 350, 150, 400],
    apm_rate: 32,
    match_confidence_factor: 60,
    rcpp_confidence_factor: 45,
    rcpp_conf_factor_long: 0,
    rcpp_min_len: 6,
    rcpp_window_size: 0,           // 0 = Unbounded history buffer (to be bounded in H7)
    hrccp_enabled: false,
    urcpp_enabled: true,           // Unified Stratified Retrieval (524,288 slots)
    rcpp_vr_enabled: true,         // Value-Ranked Utility Eviction (4-bit hysteresis)
    arm_enabled: false,
    arm_rate: 32,
    arm_bins: 3,
    arm_threshold: 300,
    arm_post_apm: false,
    moe_enabled: true,
    moe_regimes: 7,                // TAG, LONG, SHORT, ALPHA_INIT, ALPHA_MID, SPACE, OTHER
    moe_base_lr: 20,
    moe_delta_lr: 20,
    moe_apm_per_regime: true,      // 7 regimes * 256 contexts = 1,792 APM contexts
}
```

- **Retrieval Table Footprint**: $524,288 \times 8\text{ B} = 4,194,304\text{ B} = 4.00\text{ MiB}$.
- **Ensemble Hash Tables**: $4.52\text{ MiB}$ (Order-1, 2, 3, 4, 6, Word, Bracket, Match).
- **Perceptron & APM Parameters**: $0.18\text{ MiB}$ ($154\text{ KB}$ weights and tables).
- **Total Fixed Model State**: **8.70 MiB** (15.68 MiB with preallocated 4 MB + 2 MB history buffers).

---

## 3. Scale-Dependent Performance & Memory Baseline

All evaluations conducted on single-threaded Windows 11 x86_64 host:

| Fixture / Scale | Evaluated Bytes | Input SHA-256 | Compressed Size (B) | Density (BPC) | Encode Time (s) | Encode Speed | Decode Time (s) | Decode Speed | Peak RSS (MiB) | Peak Private Commit (MiB) | Bit-Exact Invertible |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **enwik8 100 KB** | 100,000 | `581bee97...` | **31,414** | 2.5131 | 0.13 s | 762.4 KB/s | 0.13 s | 769.2 KB/s | **14.72 MiB** | 16.84 MiB | **PASS** |
| **enwik8 1 MB** | 1,000,000 | `369b6889...` | **285,024** | 2.2802 | 1.26 s | 772.1 KB/s | 1.22 s | 795.0 KB/s | **18.16 MiB** | 18.79 MiB | **PASS** |
| **enwik8 5 MB** | 5,000,000 | `9d033612...` | **1,413,023** | 2.2608 | 6.77 s | 721.6 KB/s | 6.73 s | 725.2 KB/s | **32.96 MiB** | 38.26 MiB | **PASS** |
| **enwik8 10 MB (Prefix)** | 10,000,000 | `5985c81c...` | **2,795,085** | 2.2361 | 13.60 s | 717.8 KB/s | 13.91 s | 701.8 KB/s | **65.12 MiB** | 76.45 MiB | **PASS** |
| **enwik8 10 MB (Non-Prefix)** | 10,000,000 | `ee14b390...` | **2,809,774** | 2.2478 | 13.82 s | 706.5 KB/s | 14.05 s | 694.8 KB/s | **65.34 MiB** | 76.70 MiB | **PASS** |

### Memory Measurement Methodology:
- **Peak RSS (Working Set)**: Maximum physical RAM committed into process working set, recorded via Windows API `GetProcessMemoryInfo` (`counters.PeakWorkingSetSize`).
- **Peak Private Commit**: Maximum commit charge allocated to process private pages (`counters.PeakPagefileUsage`).

---

## 4. Standard Canonical 10-Fixture Ledger

| Fixture | Slice / Size | Baseline 6-Reg (B) | Horizon 5 Champ (B) | Horizon 6 Reference (B) | BPC | Invertible |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **enwik8 [0-1 MB]** | 1,000,000 B | 285,965 | 285,101 | **285,024** | 2.2802 | **PASS** |
| **enwik8 [25-26 MB]** | 1,000,000 B | 305,290 | 304,483 | **304,450** | 2.4356 | **PASS** |
| **enwik8 [50-51 MB]** | 1,000,000 B | 306,458 | 305,684 | **305,662** | 2.4453 | **PASS** |
| **Canterbury: alice29** | 152,089 B | 44,229 | 43,911 | **43,909** | 2.3097 | **PASS** |
| **Silesia: xml** | 1,000,000 B | 105,675 | 105,112 | **105,145** | 0.8412 | **PASS** |
| **Silesia: dickens** | 1,000,000 B | 279,544 | 279,166 | **279,078** | 2.2326 | **PASS** |
| **Silesia: ooffice** | 1,000,000 B | 491,010 | 489,687 | **489,574** | 3.9166 | **PASS** |
| **Silesia: mr** | 1,000,000 B | 223,519 | 224,096 | **224,063** | 1.7925 | **PASS** |
| **Held-out: mozilla** | 1,000,000 B | 651,657 | 651,455 | **651,407** | 5.2113 | **PASS** |
| **Held-out: webster** | 1,000,000 B | 218,309 | 217,676 | **217,506** | 1.7400 | **PASS** |
| **OVERALL TOTAL** | **9,152,089 B** | **2,911,656** | **2,906,371** | **2,905,818** | **2.5399** | **PASS (20/20)** |

---

## 5. Architectural Memory Problem Statement for Horizon 7

Under the Horizon 6 design, process memory scales linearly with input size:
$$\text{Peak RSS}(N) \approx \text{Fixed Model State (8.7 MiB)} + N (\text{File I/O}) + N (\text{RCPP History}) + N (\text{Match History}) + \text{Range Coder Output}$$
- At 100 KB: Peak RSS is **14.72 MiB** (dominated by fixed model tables).
- At 1 MB: Peak RSS is **18.16 MiB**.
- At 5 MB: Peak RSS is **32.96 MiB**.
- At 10 MB: Peak RSS is **65.12 MiB**.
- At 100 MB (`enwik8` full): Projected Peak RSS would exceed **350 MiB**!

The core goal of Horizon 7 is to bound this growth so that $\text{Peak RSS}(N) \le 16.5\text{ MiB}$ regardless of $N$, while preserving $> 99.5\%$ of the compression performance established in Horizon 6.
