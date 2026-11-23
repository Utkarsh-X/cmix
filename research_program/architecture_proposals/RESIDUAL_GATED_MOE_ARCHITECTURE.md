# Architecture Proposal: Residual Gated Mixture-of-Experts (RG-MoE)
**Document ID**: `RP-ARCH-003`  
**Classification**: Horizon 2 Architecture Proposal & Empirical Validation  
**Date**: 2026-11-22  
**Status**: `EMPIRICALLY VALIDATED PROPOSAL`  
**Prototype**: `scratch/eval_moe_mixer_simulation.py`  
**Associated Investigation**: `INV-008`  

---

## 1. Executive Summary & Problem Statement

In online context-mixing compressors (CMIX, PAQ, Zenith), a neural perceptron mixer combines $M$ expert model predictions:
$$z_t = \sum_{i=1}^M w_i(c_0) \cdot \text{stretch}(p_{i, t})$$
where $c_0 \in [1..255]$ is the partially decoded byte prefix tree.

In standard architectures, a single shared weight table $w_i(c_0)$ is used across all text regimes. However, Wikipedia text consists of fundamentally distinct structural regimes:
- **PROSE ($\approx 63\%$)**: Standard natural language vocabulary, grammar, and sentence transitions.
- **MATCH ($\approx 35\%$)**: Active exact repetitions of length $L \ge 8$ bytes, where non-local retrieval accuracy exceeds $95\%$.
- **TAGS ($\approx 1\text{--}5\%$)**: XML tags (`<...>`), attributes, and entity formatting where structural bracket models dominate.

### The Regime Interference Dilemma
When an exact match sequence begins, the mixer receives near-perfect predictions from retrieval models. The online SGD updates the weights based on errors that occur when the match terminates. Upon returning to ordinary prose, the weights on n-gram models have been distorted, incurring a **transition inertia penalty**.

Conversely, naively creating independent disjoint weight tables for each regime introduces a **cold-start penalty** on short files (e.g. +18 B regression on 15 KB) because updates are fragmented across multiple tables.

---

## 2. The Residual Gated MoE Formulation

We formulate the **Residual Gated Mixture-of-Experts (RG-MoE)** architecture:
$$w_i(r, c_0) = w_{\text{base}}(c_0) + \Delta w_r(c_0)$$
where:
1. $w_{\text{base}}(c_0)$ is a **shared global weight vector** updated on *every single bit*, capturing global model reliability and eliminating cold-start fragmentation.
2. $\Delta w_r(c_0)$ is a **bounded regime-specific residual vector** initialized to zero and updated only when the active regime is $r \in \{\text{TAG}, \text{MATCH}, \text{PROSE}\}$.

### Online Dual-Gradient Learning Rule
Upon receiving true bit $y_t \in \{0, 1\}$ with prediction error $e_t = y_t - \hat{p}_t$:
$$\Delta_{\text{grad}, i} = e_t \cdot \text{stretch}(p_{i, t})$$
$$w_{\text{base}}(c_0)_i \leftarrow w_{\text{base}}(c_0)_i + \eta_{\text{base}} \cdot \Delta_{\text{grad}, i}$$
$$\Delta w_r(c_0)_i \leftarrow \Delta w_r(c_0)_i + \eta_{\text{regime}} \cdot \Delta_{\text{grad}, i}$$
with $\eta_{\text{regime}} = \frac{1}{2} \eta_{\text{base}}$ and $\Delta w_r$ clamped to $[-1024, 1024]$.

---

## 3. Empirical Results

Tested across `test_15k.dat` and `enwik8_100kb` in `eval_moe_mixer_simulation.py`:

| Architecture Mode | `test_15k.dat` (15 KB) | `enwik8_100kb` (100 KB) | Cold-Start Behavior | Scaled Specialization |
| :--- | :---: | :---: | :---: | :---: |
| **Single Table (Standard Baseline)** | 45,910.6 bits (5,738.8 B) | 277,406.8 bits (34,675.8 B) | Baseline | None (Interference) |
| **Independent MoE Tables** | 46,056.1 bits (+18.2 B regression) | 276,480.3 bits (-115.8 B gain) | **Severe Fragmentation** | High |
| **Residual Gated MoE (Base + Delta)**| **45,732.4 bits (-22.2 B GAIN)** | **276,815.6 bits (-73.9 B GAIN)** | **Zero Regression** | **Optimal Balance** |

### Memory & Computational Footprint
- **Memory**: $256 \text{ contexts} \times 10 \text{ models} \times 2 \text{ bytes} \times (1 + 3) = \mathbf{20.48\text{ KiB}}$ of RAM.
- **Compute**: Exactly 1 addition per model in the mixer inner loop (`w = base + delta`), zero branches, zero floating-point division.
- Fits entirely inside the Level-1 CPU data cache (32 KiB).

---

## 4. Invertibility & Synchronization Guarantees

Regime state $r$ is determined strictly from historical, causally available context:
$$r_t = \begin{cases} 
0 \text{ (TAG)}, & \text{if } \text{in\_tag}_{t} \\
1 \text{ (MATCH)}, & \text{else if } \text{match\_len}_{t} \ge 8 \\
2 \text{ (PROSE)}, & \text{otherwise}
\end{cases}$$
Because `in_tag` and `match_len` are derived strictly from bytes prior to position $t$, both encoder and decoder calculate the exact identical regime index at every bit step, ensuring $100\%$ deterministic bit-exact reconstruction.

---
**Author**: Antigravity Research Agent  
**Status**: Empirically Validated Architecture Reference  
**Associated Artifacts**: `scratch/eval_moe_mixer_simulation.py`, `RP-LOG-001` (Entry 016)  
