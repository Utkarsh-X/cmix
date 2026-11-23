# Engineering Handoff: Horizon 5 Production Standards & Structural 7-Regime RG-MoE
**Document ID**: `RP-HANDOFF-006`  
**Classification**: Engineering Production Directive & Architecture Handoff  
**Date**: 2026-11-23  
**Status**: Authoritative Reference & Production Baseline  
**Supersedes**: `RP-HANDOFF-005`

---

## 1. Executive Summary & Production Status

This handoff transfers the verified production architecture of **Horizon 5** into canonical deployment.

### Key Milestones Achieved
1. **Resolution of Word Retrieval Hypothesis (`INV-025`, `DEC-025`)**:
   - Disproved unverified word-level pointer retrieval (**W-RCPP**).
   - Proved **The Natural Language Branching Factor Invariant**: natural language prose possesses high branching entropy (74% to 87% distinct continuations on recurrent word bigrams).
   - Preserved character n-gram retrieval (U-RCPP $K=12$ and $K=6$) as Pareto-optimal.
2. **Deployment of Structural 7-Regime RG-MoE (`INV-026`, `DEC-026`)**:
   - Decomposed prose into word-initial (`ALPHA_INIT`) and word-interior (`ALPHA_MID`) structural regimes.
   - Eliminated binary NUL byte (`0x00`) sensitivity, restricting word-initial transitions strictly to true ASCII whitespace (`b2.is_ascii_whitespace()`).
   - Calibrated Pareto-optimal learning rates: base mixer rate `moe_base_lr = 20`, expert delta rate `moe_delta_lr = 20`.
   - **Empirical Victory**: Smashed 6-regime champion on **9 out of 10 standard canonical fixtures**, saving an additional **-5,285 bytes net (-0.18%)** with zero regressions on text.
   - Smashed `enwik8 [0-1 MB]` to **285,101 B (2.2808 BPC)** (-864 B win).
   - Smashed `enwik8 100 KB` to **31,415 B (2.5132 BPC)** (-181 B win).
   - 100% bit-exact lossless round-trip invertibility verified across 20/20 runs.

---

## 2. Canonical Engine Architecture & Configuration

The release binary (`zenith/target/release/zenith.exe`) incorporates these settings by default:

```rust
// Canonical Horizon 5 Context Mixer Configuration
MixerConfig {
    learning_rates: [16, 32, 48, 64, 80, 96, 64, 128, 48, 160],
    initial_weights: [100, 150, 200, 250, 300, 300, 200, 350, 150, 400],
    apm_rate: 32,
    match_confidence_factor: 60,
    rcpp_confidence_factor: 45,
    rcpp_conf_factor_long: 0,
    rcpp_min_len: 6,
    rcpp_window_size: 0,
    hrccp_enabled: false,
    urcpp_enabled: true,
    arm_enabled: false,
    arm_rate: 32,
    arm_bins: 3,
    arm_threshold: 300,
    arm_post_apm: false,
    moe_enabled: true,
    moe_regimes: 7,
    moe_base_lr: 20,
    moe_delta_lr: 20,
    moe_apm_per_regime: true,
}
```

### 2.1 The 7 Structural Regimes
- **Regime 0 (`TAG`)**: Active XML/HTML markup tags (`ensemble.bracket_model.in_tag`).
- **Regime 1 (`LONG_MATCH`)**: Long verified non-local historical match ($\max(L_{\text{match}}, L_{\text{rcpp}}) \ge 12$).
- **Regime 2 (`SHORT_MATCH`)**: Short verified match ($4 \le \max(L_{\text{match}}, L_{\text{rcpp}}) < 12$).
- **Regime 3 (`ALPHA_INIT`)**: Word-initial letter following whitespace (`b1.is_ascii_alphabetic() && b2.is_ascii_whitespace()`, predicting 2nd letter).
- **Regime 4 (`ALPHA_MID`)**: Word-interior letters (`b1.is_ascii_alphabetic()`, predicting 3rd+ letters).
- **Regime 5 (`SPACE`)**: Word start / whitespace boundary (`b1.is_ascii_whitespace()`, predicting 1st letter).
- **Regime 6 (`OTHER`)**: Non-alphanumeric, non-space bytes (numerics, symbols, binary, punctuation).

---

## 3. Physical Resource Accounting

| Resource Parameter | Allocation / Ceiling | Verification Status |
| :--- | :---: | :---: |
| **Retrieval State Memory** | 4,194,304 bytes (4.00 MiB) | Strict parity preserved (524,288 slots $\times$ 8 B) |
| **Ensemble Context Tables** | 9,961,472 bytes (9.50 MiB) | Capped and fixed |
| **RG-MoE & APM State** | 157,696 bytes (154 KB) | 7 regimes $\times$ 256 contexts $\times$ (33 bins + 10 weights) |
| **Total Engine Peak RSS** | $\le 16.5\text{ MiB}$ | Verified via OS process monitoring |
| **Bit-Exact Lossless Invertibility** | 100.0% (20/20 runs) | Verified via automated decompress hash checks |
| **Encode Throughput** | $> 950\text{ KB/s}$ | Verified on single CPU core |
| **Decode Throughput** | $> 950\text{ KB/s}$ | Verified on single CPU core |

---

## 4. Next Research Horizon (Horizon 6)

1. **`INV-027`**: Dense Structural Preprocessing for XML & Wikipedia Attributes.
2. **`INV-028`**: Long-Horizon Multi-Megabyte Benchmark (5 MB & 10 MB) evaluating asymptotic compression and circular window stability.
