# Research Programme Engineering Handoff: Structural 6-Regime RG-MoE & Retrieval Invariants

**Document ID**: `RP-HANDOFF-005`  
**Classification**: Authoritative Engineering Specification & Handoff  
**Status**: Completed, Verified & Deployed  
**Date**: 2026-11-23  
**Authors**: Research & Architecture Agent  
**Baseline Version**: Zenith Engine v0.1.0 (`context_mixer.rs`)

---

## 1. Summary of Changes

This engineering handoff deploys **Structural 6-Regime Residual Gated Mixture-of-Experts (`INV-024`)** and documents the **Gradient Destabilization & APM Saturation Invariant (`DEC-023`)**.

### Delivered Features:
1. **6-Regime Structural Regime Decomposition**:
   - Replaces 4-regime classification with 6 distinct structural regimes:
     - `Regime 0`: `TAG` (XML/HTML syntax)
     - `Regime 1`: `LONG_MATCH` (match length $\ge 12$)
     - `Regime 2`: `SHORT_MATCH` ($4 \le \text{match length} < 12$)
     - `Regime 3`: `ALPHA` (word interior: `b1.is_ascii_alphabetic()`)
     - `Regime 4`: `SPACE` (word start / whitespace: `b1.is_ascii_whitespace()`)
     - `Regime 5`: `OTHER` (numerics, symbols, punctuation)
2. **Re-calibrated Learning Rates (`Base 25 / Delta 10`)**:
   - Re-balances base mixer learning rate from 70 to 25.
   - Re-balances delta learning rate from 30 to 10.
   - Smooths gradient updates across structural regimes without burst oscillation.
3. **Canonical Promotion (`DEC-024`)**:
   - Promoted `moe_regimes = 6`, `moe_base_lr = 25`, `moe_delta_lr = 10` as default engine configuration in `MixerConfig::default()`.

---

## 2. Quantitative Verification

In a comprehensive 10-fixture evaluation suite:
- **Wins**: **10 out of 10 fixtures (100.0%)**.
- **Net Bytes Saved**: **-49,845 bytes (-1.68% net compression reduction)**.
- **Key Milestones**:
  - `enwik8 [0-1 MB]`: **285,965 bytes (2.2877 BPC)** (down from 293,617 B, -7,652 B win).
  - `Silesia XML [1 MB]`: **105,675 bytes (0.8454 BPC)** (down from 109,600 B, -3,925 B win).
  - `Silesia Dickens [1 MB]`: **279,544 bytes (2.2364 BPC)** (down from 286,529 B, -6,985 B win).
  - `Canterbury alice29.txt`: **44,229 bytes (2.3265 BPC)** (down from 45,034 B, -805 B win).
- **Throughput**: 850 KB/s - 1,070 KB/s.
- **Invertibility**: 100.0% bit-exact round-trip match on all 20 runs.

---

## 3. Deployment Artifacts

- Engine Source: [`zenith/src/context_mixer.rs`](file:///E:/compress/zenith/src/context_mixer.rs)
- Release Binary: [`zenith/target/release/zenith.exe`](file:///E:/compress/zenith/target/release/zenith.exe)
- Authoritative Report: [`research_program/evaluations/INV024_STRUCTURAL_6REGIME_RG_MOE_REPORT.md`](file:///E:/compress/research_program/evaluations/INV024_STRUCTURAL_6REGIME_RG_MOE_REPORT.md) (`RP-EVAL-011`)
- Evaluation Data: [`scratch/moe6_10fixtures/moe6_head_to_head_results.json`](file:///E:/compress/scratch/moe6_10fixtures/moe6_head_to_head_results.json)
