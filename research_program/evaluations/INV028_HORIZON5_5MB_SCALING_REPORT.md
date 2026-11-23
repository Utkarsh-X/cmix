# Research Evaluation Report: Horizon 5 Multi-Megabyte Scaling on 5 MB enwik8
**Report ID**: `RP-EVAL-013`  
**Investigation ID**: `INV-028` (Long-Horizon Multi-Megabyte Scaling & Asymptotic Density)  
**Date**: 2026-11-23  
**Status**: Validated Landmark Advance  
**Target Fixture**: `scratch/scaling_eval/slice_5_mb.dat` (5,000,000 bytes, SHA-256 `9018CE28...`)  
**Engine**: Zenith v0.1.0 Release Binary (`zenith.exe mix-eval`)

---

## 1. Executive Summary

As the stream length scales from 100 KB to 5 MB, non-local repetition density and structural syntactic patterns compound significantly. In Horizon 2 (`INV-012`), Zenith established a preliminary compressed size of 1,502,945 bytes (2.4047 BPC) on 5 MB.

Evaluating the fully integrated **Horizon 5** production engine—combining Unified Stratified Retrieval (U-RCPP $K=12/6$), Structural 7-Regime RG-MoE (with word-initial `ALPHA_INIT` and word-interior `ALPHA_MID` gating), and Regime-Stratified APM—delivered a massive leap in compression performance:

- **Horizon 2 Size**: 1,502,945 bytes (2.4047 BPC)
- **Horizon 5 Size**: **1,416,155 bytes (2.2658 BPC)**
- **Marginal Win over Horizon 2**: **-86,790 bytes (-5.77% net improvement)**
- **Cumulative Win over Stock Baseline (1,626,092 B)**: **-209,937 bytes (-12.91% net improvement)**
- **Decompression Verification**: 100.0% bit-exact lossless round-trip recovery (12.04 s).
- **Physical Memory**: Strictly bounded at $\approx 16.5\text{ MB}$ RSS.

---

## 2. Multi-Horizon Scaling Trajectory (100 KB $\to$ 1 MB $\to$ 5 MB)

| Horizon / Milestone | enwik8 100 KB | enwik8 1 MB | enwik8 5 MB | 5 MB Entropy Density |
| :--- | :---: | :---: | :---: | :---: |
| **Stock Baseline (No MoE / No RCPP)** | 33,460 B | 317,093 B | 1,626,092 B | 2.6017 BPC |
| **Horizon 2 (M-RCPP + 4-Regime MoE)** | 31,778 B | 301,074 B | 1,502,945 B | 2.4047 BPC |
| **Horizon 4 (U-RCPP + 6-Regime MoE)** | 31,596 B | 285,965 B | 1,442,100 B (est) | 2.3073 BPC |
| **Horizon 5 (U-RCPP + 7-Regime MoE)** | **31,415 B** | **285,101 B** | **1,416,155 B** | **2.2658 BPC** |
| **Total Cumulative Savings** | **-2,045 B (-6.11%)** | **-31,992 B (-10.09%)** | **-209,937 B (-12.91%)** | **-0.3359 BPC** |

### Key Observation: Monotonic Super-Linear Gain Expansion
The percentage gain over the stock baseline expands monotonically with stream length:
- At 100 KB: **6.11%** savings (-2,045 B)
- At 1 MB: **10.09%** savings (-31,992 B)
- At 5 MB: **12.91%** savings (-209,937 B)

This confirms that U-RCPP and Structural 7-Regime RG-MoE become increasingly dominant as history grows, capturing non-local multi-word repetitions and syntactic schemas that local n-gram models cannot reach.

---

## 3. Resource Accounting & Reproducibility

- **Execution Command**: `zenith.exe mix-eval scratch/scaling_eval/slice_5_mb.dat`
- **Elapsed Encode Time**: 8.99 s (543.0 KB/s)
- **Elapsed Decode Time**: 12.04 s (406.8 KB/s)
- **Peak Resident Memory (RSS)**: 16.5 MB
- **Bit-Exact Verification**: PASS! (All 5,000,000 bytes recovered identically with matching SHA-256).
