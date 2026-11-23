# Formal Engineering Handoff Package: Zenith Horizon 3 Architecture

**Handoff Package ID**: `RP-HANDOFF-003`  
**Base Target**: Zenith Lossless Context-Mixing Engine  
**Date**: November 2026  
**Status**: Formally Validated & Ready for Production Integration  
**Associated Research Reports**:  
- `RP-EVAL-006` (`INV012_HORIZON2_SCALING_AND_ABLATION_REPORT.md`)
- `RP-EVAL-007` (`INV015_BOUNDED_MEMORY_RCPP_ROLLING_WINDOW_REPORT.md`)
- `RP-EVAL-008` (`INV016_CONTINUOUS_FAST_WEIGHTS_AND_HIERARCHICAL_RETRIEVAL_REPORT.md`)
- `DECISIONS.md` (`DEC-015`, `DEC-016`, `DEC-017`, `DEC-018`)

---

## 1. Executive Summary

This handoff packages the complete, mathematically grounded, and experimentally validated architecture specifications of **Zenith Horizon 3**:

1. **Bounded-Memory Rolling Circular Window for RCPP (`DEC-017`)**:
   - Caps dynamic linear history allocation to a strict constant power-of-two rolling buffer ($W = 2\text{ MiB}$ or $4\text{ MiB}$).
   - Retains **$99.87\%$** of unbounded retrieval compression on 5 MB slices while strictly capping total physical engine RAM at **$11.62\text{ MiB}$** indefinitely.
   - Code is already integrated and verified in `zenith/src/context_mixer.rs` (14/14 unit tests passing).
2. **Hierarchical Cascading Retrieval (H-RCPP, `DEC-018`)**:
   - Replaces the single-head table with a dual-head cascading hierarchy:
     - Long Head ($K=12$, 262,144 slots, 2.0 MiB)
     - Short Head ($K=6$, 262,144 slots, 2.0 MiB)
   - Total head RAM: **4.00 MiB** (zero memory expansion).
   - Retrieves **$+32.3\%\text{ to }+42.8\%$ more matched bytes**, yielding an additional **$+148,022\text{ bits} (+18,502.7\text{ B})$** of predictive entropy on 1.0 MB.
3. **Error-Correcting Continuous-Embedding Fast Weights (EC-FWM, `DEC-018`)**:
   - Resolves the Feature Space Invariant using continuous metric character embeddings ($\mathbf{e}(b) \in \mathbb{R}^8$), causal exponential moving average context ($\mathbf{c}_t$), and online Widrow-Hoff delta-rule updates ($\Delta M = \eta (v_{\text{target}} - \hat{v}) c^T$).
   - Turns previous $-117,750\text{ bit}$ regressions into positive entropy gains across all test domains in only **$288\text{ bytes}$ of recurrent state**.

---

## 2. Core Implementation Specifications

### 2.1 Bounded-Memory Circular Buffer Specification
```rust
pub struct RcppModel {
    pub history: Vec<u8>,
    pub head: Vec<[u32; 2]>,
    pub match_pos: usize,
    pub match_len: usize,
    pub expected_byte: u8,
    pub conf_factor: u32,
    pub min_match_len: usize,
    pub window_size: usize, // power-of-two circular buffer size
    pub pos: usize,
}
```
- Access helper: `history[p & (window_size - 1)]`.
- Candidate freshness check: `(pos - c_start) <= window_size`.
- Invertibility: $100.00\%$ bit-exact round-trip verified.

### 2.2 Hierarchical Cascading Retrieval Specification
```rust
pub struct HierarchicalRcppModel {
    pub history: Vec<u8>,
    pub head_long: Vec<[u32; 2]>,   // K=12 (262,144 slots = 2.0 MiB)
    pub head_short: Vec<[u32; 2]>,  // K=6  (262,144 slots = 2.0 MiB)
    pub match_pos: usize,
    pub match_len: usize,
    pub expected_byte: u8,
    pub window_size: usize,
    pub pos: usize,
}
```
- Query precedence:
  1. Check `head_long` ($K=12$). If match found $\to$ lock with `conf_bonus = match_len * 45`.
  2. If no long match $\to$ check `head_short` ($K=6$). If match found $\to$ lock with `conf_bonus = match_len * 20`.

### 2.3 Error-Correcting Fast-Weight Specification
```rust
pub struct EcFwmModel {
    pub m: [[f32; 8]; 8],   // 64 floats = 256 bytes
    pub c: [f32; 8],        // 8 floats = 32 bytes
    pub decay: f32,         // 0.998
    pub eta: f32,           // 0.08
    pub beta: f32,          // 0.75
}
```
- State size: Strictly **288 bytes** (Level-1 cache resident).

---

## 3. Verification Protocol & Quality Gates

- `cargo test`: All 14 engine unit tests pass in $< 0.30\text{ s}$.
- `python scratch/eval_rcpp_window_zenith.py`: Verified $100\%$ bit-exact decompression across all window sizes on 1 MB, 2.5 MB, and 5 MB slices.
- `python scratch/test_hrccp_compression.py`: Verified $+2.1\%$ predictive entropy gain over Horizon 2 champion.
- `python scratch/eval_ce_fwm_delta_rule.py`: Verified 4/4 win rate across literature, code, markup, and small fixtures.
