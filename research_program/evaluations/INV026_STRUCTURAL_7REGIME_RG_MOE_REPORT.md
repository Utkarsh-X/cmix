# Research Evaluation Report: Word Retrieval Invariant & Structural 7-Regime RG-MoE
**Report ID**: `RP-EVAL-012`  
**Investigation IDs**: `INV-025` (Word-Aligned Retrieval-Conditioned Prediction) & `INV-026` (Multi-Scale Context Gating & Structural 7-Regime RG-MoE)  
**Date**: 2026-11-23  
**Status**: Empirically Validated & Promoted to Production Engine Default  
**Baseline**: Canonical Horizon 4 Engine (`moe_regimes=6`, `moe_base_lr=25`, `moe_delta_lr=10`, U-RCPP $K=12/6$, $\alpha=45$)  
**Target Architecture**: Horizon 5 Calibrated 7-Regime RG-MoE (`moe_regimes=7`, `moe_base_lr=20`, `moe_delta_lr=20`, Word-Initial Transition Gating)

---

## 1. Executive Summary

This investigation resolves two core architectural frontiers:

1. **The Natural Language Branching Factor & Unverified Word Retrieval Invariant (`INV-025`, `DEC-025`)**:
   - Initial toy simulations claiming 81%--94% accuracy for word bigram pointer retrieval were audited and revealed to suffer from an oracle lookahead flaw (`if data[c_w] == b:`) and an evaluation artifact (measuring accuracy at the delimiter space immediately following a word).
   - Under rigorous, unbiased blind prediction of actual text tokens, word bigram repetition exhibits catastrophic branching entropy: on Dickens, **87.12%** of recurrent bigrams transition to a *different* third word (accuracy: **12.88%**); on Alice, **83.22%** transition to a different third word (accuracy: **16.78%**); on Wikipedia, **74.45%** transition to a different third word (accuracy: **25.55%**).
   - Unlike character n-grams ($K=12$ and $K=6$) which verify 100% of prefix history before predicting (achieving 65%--91% accuracy), feeding unverified word pointers into a neural mixer severely destabilizes gradients and degrades compression. Word-level pointer retrieval is formally rejected.

2. **Structural 7-Regime RG-MoE with Word-Initial Transition Gating (`INV-026`, `DEC-026`)**:
   - While word pointers fail for retrieval, linguistic word rhythm provides powerful, dense conditioning for neural mixer gating without cartesian sparsity.
   - Decomposing alphabetic prose into word-initial (`ALPHA_INIT`: `b1.is_ascii_alphabetic() && b2.is_ascii_whitespace()`, predicting the 2nd letter of a word) and word-interior (`ALPHA_MID`: `b1.is_ascii_alphabetic()`, predicting 3rd+ letters) eliminates cross-gradient interference between syllable-initial capitalization/phonotactics and internal morpheme transitions.
   - Hyperparameter optimization revealed a shifted Pareto front for 7 regimes: reducing base learning rate from 25 to **20** while elevating expert delta learning rate from 10 to **20** unlocks massive synergistic specialization.

3. **Standard Canonical 10-Fixture Benchmark**:
   - In a 20-run head-to-head evaluation against the Horizon 4 champion, 7-Regime RG-MoE achieved a **9 out of 10 fixture victory**, delivering **-5,285 bytes net savings (-0.18%)**.
   - Crushed `enwik8 [0-1 MB]` from 285,965 B to **285,101 B (-864 B win / 2.2808 BPC)**.
   - Crushed `enwik8 100 KB` from 31,596 B to **31,415 B (-181 B win / 2.5132 BPC)**.
   - 100% bit-exact lossless round-trip invertibility verified across all 10 fixtures (20/20 runs).

---

## 2. Empirical Validation Ledger (10 Standard Canonical Fixtures)

All benchmarks executed on native Windows release binary (`zenith.exe mix-eval`) under single-threaded CPU execution with strict memory accounting ($\le 4.00\text{ MiB}$ retrieval state, $\le 16.5\text{ MB}$ total peak RSS).

| Corpus / Fixture | Slice / Size | Baseline 6-Regime (B) | Calibrated 7-Regime (B) | Absolute Delta (B) | Relative Delta (%) | Bit-Exact Invertible |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **enwik8 [0-1 MB]** | 1,000,000 B | 285,965 | **285,101** | **-864 B** | **-0.30%** | **PASS** (100.0%) |
| **enwik8 [25-26 MB]** | 1,000,000 B | 305,290 | **304,483** | **-807 B** | **-0.26%** | **PASS** (100.0%) |
| **enwik8 [50-51 MB]** | 1,000,000 B | 306,458 | **305,684** | **-774 B** | **-0.25%** | **PASS** (100.0%) |
| **Canterbury: alice29** | 152,089 B | 44,229 | **43,911** | **-318 B** | **-0.72%** | **PASS** (100.0%) |
| **Silesia: xml** | 1,000,000 B | 105,675 | **105,112** | **-563 B** | **-0.53%** | **PASS** (100.0%) |
| **Silesia: dickens** | 1,000,000 B | 279,544 | **279,166** | **-378 B** | **-0.14%** | **PASS** (100.0%) |
| **Silesia: ooffice** | 1,000,000 B | 491,010 | **489,687** | **-1,323 B** | **-0.27%** | **PASS** (100.0%) |
| **Silesia: mr** | 1,000,000 B | 223,519 | 224,096 | +577 B | +0.26% | **PASS** (100.0%) |
| **Held-out: mozilla** | 1,000,000 B | 651,657 | **651,455** | **-202 B** | **-0.03%** | **PASS** (100.0%) |
| **Held-out: webster** | 1,000,000 B | 218,309 | **217,676** | **-633 B** | **-0.29%** | **PASS** (100.0%) |
| **OVERALL TOTAL** | **9,152,089 B** | **2,911,656** | **2,906,371** | **-5,285 B** | **-0.18%** | **PASS (20/20)** |

---

## 3. Forensic Analysis & Theoretical Invariants

### 3.1 The Natural Language Branching Factor Invariant (`DEC-025`)
Natural language exhibits high generative branching entropy. When an identical 2-word sequence recurs, the probability distribution over subsequent words is broad:
- In `silesia_dickens`: Only **12.88%** of repeated bigrams continue with the same word; **87.12%** branch into distinct continuations.
- In `alice29.txt`: Only **16.78%** continue with the same word; **83.22%** branch.
- In `enwik8`: Only **25.55%** continue with the same word; **74.45%** branch.

Even trigrams branch 59.5% to 80.7% of the time. When a retrieval head asserts a match without verified prefix characters, the logistic mixer experiences 3-out-of-4 to 6-out-of-7 prediction errors, destroying compression through extreme cross-entropy penalties. Character n-gram retrieval ($K=12$ and $K=6$) succeeds because contiguous character sequences provide sufficient historical context to uniquely isolate non-local recurrences.

### 3.2 Word-Initial vs Word-Interior Transition Specialization (`DEC-026`)
Linguistic token generation follows distinct stages:
1. `SPACE` (`Regime 5`): Predicting word-initial letter $c_1$ given preceding whitespace.
2. `ALPHA_INIT` (`Regime 3`): Predicting word-second letter $c_2$ given initial letter $c_1$ and space.
3. `ALPHA_MID` (`Regime 4`): Predicting word-internal continuation letters $c_{\ge 3}$.

Separating `ALPHA_INIT` from `ALPHA_MID` isolates capitalization shifts and initial consonant clusters from intra-word morpheme transitions. In `ooffice` and binary formats, restricting `ALPHA_INIT` to require true whitespace (`b2.is_ascii_whitespace()`) completely eliminates false activations from binary NUL bytes (`0x00`), enabling `ooffice` to win by **-1,323 bytes**.

---

## 4. Architectural Configuration & Resource Profile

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

- **Retrieval Table Memory**: $524,288 \times 8\text{ B} = 4.00\text{ MiB}$ (strict parity).
- **Ensemble Context Tables**: $9.5\text{ MiB}$.
- **RG-MoE Gating & APM Memory**: $7 \times 256 \times 33 \times 2\text{ B} + 7 \times 256 \times 10 \times 2\text{ B} \approx 154\text{ KB}$.
- **Total Peak RSS**: $\approx 16.5\text{ MB}$.
- **Throughput**: $> 950\text{ KB/s}$ encode and decode.
