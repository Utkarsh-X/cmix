# Architecture Research Dossier — Online Retrieval-Conditioned Probability Prediction (RCPP)

**Document ID**: `RP-ARCH-001`  
**Investigation ID**: `INV-003`  
**Horizon**: Horizon 2 (New Building Blocks)  
**Author**: Independent Research & Architecture Agent  
**Classification**: Architecture Proposal & Formulation  
**Date**: 2026-11-22  

---

## 1. Problem Being Addressed

Modern statistical context mixers (CMIX, PAQ8PX, PPMd) and autoregressive neural predictors operate primarily on local history windows:
- **PPMd**: Retains a bounded context tree (typically max order $N=16\text{--}32$, with a sliding window or periodic tree resets to respect memory caps).
- **DirectStateMaps / ContextMaps**: Use fixed-bit hash tables ($2^{24}\text{--}2^{28}$ buckets) indexed by combinations of recent byte/word n-grams. When n-gram order increases, hash collision noise rapidly drowns out genuine signal.
- **Neural Networks (Transformers / FastWeights)**: Attention over millions of tokens is computationally infeasible on a single CPU core. Fast-weights matrices decay exponentially over time, forgetting sequences observed megabytes earlier.

Consequently, when large-scale natural-language corpora (e.g., Wikipedia `enwik8` / `enwik9`) repeat extensive structural fragments (templates, category blocks, citations, legal notices, or standard biographical headers) separated by hundreds of kilobytes or tens of megabytes, **existing compressors treat them as almost entirely novel sequences**, re-encoding them at high local conditional entropy ($\approx 1.5\text{--}2.5\text{ bpc}$).

---

## 2. Empirical Evidence of the Problem

Our multi-region empirical study across `enwik8` (`research_program/corpus_analysis/MULTI_REGION_ENTROPY_AND_REPETITION_REPORT.md`, `RP-CORPUS-001`) demonstrated:
1. In deep corpus slices ($25\text{ MB}$, $50\text{ MB}$, $75\text{ MB}$), **$2.16\%$ to $4.35\%$ of all bytes belong to exact 32-byte strings that occurred previously in the corpus beyond the local $64\text{ KB}$ window**.
2. At the 50 MB mark, distant 32-byte exact repetition is **$7.5\times$ more frequent** than local repetition ($4.35\%$ distant vs $0.58\%$ local).
3. At the 75 MB mark, distant repetition is **$12.3\times$ more frequent** than local ($3.20\%$ distant vs $0.26\%$ local).
4. Local models encode these recurring sequences at $\approx 1.54\text{ bpc}$, incurring $\approx 48\text{ bits}$ per 32-byte chunk. If recognized as exact continuations from history, each chunk could be encoded for $\le 3\text{ bits}$, representing an unexploited potential of $> 350\text{ bytes}$ per 100 KB ($\approx 3.5\text{ MB}$ over 1 GB).

---

## 3. Proposed Mechanism: Online Retrieval-Conditioned Probability Prediction (RCPP)

RCPP is an online, streaming probability predictor that couples an exact long-range rolling index with a confidence-calibrated predictive distribution:

```
[Decoded Byte Stream x_{<t}]
       │
       ▼
 [Rolling Hash H(x_{t-k..t-1})]  (64-bit Rabin-Karp, k=16)
       │
       ▼
 [Bounded Direct Hash Index]     (2^27 slots, 512 MiB RAM)
       │
       ├─────────────────────────────────┐
  (Hash Miss / Abstain)             (Hash Hit at Offset p)
       │                                 │
       ▼                                 ▼
 [Confidence = 0.0]              [Verify Prefix Match: x_{p-16..p-1} == x_{t-16..t-1}]
 [Emit Neutral Logit: 0]                 │
                                         ├───────────────────────────────┐
                                      (Mismatch)                     (Match!)
                                         │                               │
                                         ▼                               ▼
                                 [Confidence = 0.0]             [Active Match Run L]
                                                                [Candidate Continuation: c* = x_p]
                                                                         │
                                                                         ▼
                                                                [Confidence Weight w_L]
                                                                w_L = min(w_max, alpha * (L - 16))
                                                                         │
                                                                         ▼
                                                                [Bit-Level Feature Logit x_cal]
                                                                For bit b: x_cal = w_L * (2*b* - 1)
                                                                         │
                                                                         ▼
                                                            [Linear Mixing into CMIX fp]
```

### 3.1 Index Data Structure & Memory Bounds
- **Key**: 64-bit rolling hash $H(x_{t-16..t-1})$.
- **Table**: Direct-mapped array of 32-bit stream positions: `U32 index_table[1 << 27]` (128M entries $\times$ 4 bytes = **512 MiB**).
- **History Storage**: The decompressed byte stream itself serves as the reference buffer, requiring zero redundant memory since the stream must be written to disk / memory buffer anyway.

### 3.2 Candidate Verification & Run Extension
1. When $H(x_{t-16..t-1})$ hashes to entry $E = \text{index\_table}[H \pmod{2^{27}}]$:
   - Check if $E > 0$ and $t - E > 16$.
   - Verify: `memcmp(&stream[E - 16], &stream[t - 16], 16) == 0`.
   - If verified, record active match offset $p = E$. Initial match length $L = 16$.
2. As subsequent bytes arrive at step $t + j$:
   - If $x_{t+j} == x_{p+j}$, increment match length: $L = L + 1$.
   - If $x_{t+j} \neq x_{p+j}$, terminate match run ($L = 0$).

### 3.3 Confidence Calibration & Mathematical Gating
Unlike naive LZ copying which forces hard binary decisions, RCPP translates the retrieved character $c^* = x_{p+j}$ into soft bit-level predictions:
- For bit position $b \in [7, 0]$ of byte $c_{t+j}$, let $b^* = (c^* \gg b) \ \& \ 1$.
- Define calibrated feature logit:
  $$x_{\text{RCPP}}(y_t) = \begin{cases} 
  +w_L & \text{if } y_t = b^* \\
  -w_L & \text{if } y_t \neq b^* 
  \end{cases}$$
- Where $w_L$ grows monotonically with run length $L$:
  $$w_L = w_{\max} \cdot \left( 1 - \exp\left(-\frac{L - 16}{\tau}\right) \right)$$
  with parameters $\tau = 8.0, w_{\max} = 6.0$.
- When $L < 16$ or during a hash miss: $w_L = 0.0$ (**Strict Abstention**).

---

## 4. Information-Theoretic Rationale & Advantages

1. **Entropy Reduction on Repeated Boilerplate**:
   When $L \ge 32$ and $w_L \approx 5.0$, the joint probability assigns $\hat{P}(c^*) \approx 0.993$, dropping cross-entropy from $1.5\text{ bpc}$ to $\approx 0.01\text{ bpc}$ across identical sequences.
2. **Zero Degradation on Non-Repeating Text (Abstention Invariant)**:
   By strictly enforcing $w_L = 0$ whenever no match of length $\ge 16$ is verified, RCPP injects zero noise into the mixer during novel text, avoiding the dilution penalties that plague dense models.
3. **Symmetric Decompression**:
   Because the index is built strictly prequentially from $x_{<t}$, the decompressor reconstructs the identical rolling hash and index state with zero side-channel communication.

---

## 5. Resource Budget & Constraints

- **Peak RSS**: 512 MiB for index table + 0 MiB auxiliary (uses stream buffer). Well within the 10 GB Hutter Prize ceiling.
- **Compute Overhead**: Rolling hash update: ~3 CPU instructions per byte. Verification occurs only on hash hits ($\le 5\%$ of stream). Expected throughput overhead: $< 5\%$.
- **Thread Model**: Single-core deterministic C++.

---

## 6. Experimental Verification Plan & Falsification Criteria

### Phase 1: Offline Prequential Probe
- Extract 100 KB test slices from `enwik8` at offsets 25 MB, 50 MB, and 75 MB.
- Evaluate bit-level log-loss reduction $\Delta\text{Bits}$ over the baseline EXP-167 ensemble using `research_handoff/CANDIDATE_MODEL_PROTOCOL_FINAL.md`.
- **Falsification Threshold**: If $\Delta\text{Bits} \le 0$ on mid-corpus slices, or if verification overhead exceeds $15\%$ runtime.

### Phase 2: Isolated C++ Prototype
- Implement in `research_worktrees/rcpp-prototype` with standalone executable.
- Test roundtrip lossless compression on Tier 2 (100 KB) and Tier 3 (1 MB).
