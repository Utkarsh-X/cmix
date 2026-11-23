# Architecture Research — Residual Prediction & Error Autocorrelation in Context Mixing

**Document ID**: `RP-ARCH-002`  
**Investigation ID**: `INV-004`  
**Horizon**: Horizon 2 (New Building Blocks)  
**Author**: Independent Research & Architecture Agent  
**Classification**: Theoretical Analysis & Mathematical Formulation  
**Date**: 2026-11-22  

---

## 1. Information-Theoretic Foundations

In sequential probability forecasting for lossless data compression, an ensemble of predictors $M_1, \dots, M_K$ produces conditional probabilities $P_k(y_t = 1 \mid x_{<t}, y_{<t})$. A meta-mixer combines these into a joint forecast:
$$\hat{p}_t = \sigma\left(\sum_{k=1}^K w_k^{(t)} x_k^{(t)}\right)$$
where $x_k^{(t)} = \text{logit}(P_k)$. The true outcome is $y_t \in \{0, 1\}$.

The prequential prediction residual is defined as:
$$e_t = y_t - \hat{p}_t \in (-1, 1)$$

### The Martingale Optimality Condition
Under the hypothesis that the mixer and its feature set are information-theoretically sufficient:
1. **Unbiasedness**: $\mathbb{E}[e_t \mid \mathcal{F}_{t-1}] = 0$.
2. **Orthogonality**: $\mathbb{E}[e_t e_{t-\tau}] = 0$ for all $\tau \ge 1$.
3. **Conditional Independence**: No measurable function $g(\mathcal{F}_{t-1})$ satisfies $\text{Cov}(g(\mathcal{F}_{t-1}), e_t) \neq 0$.

If any of these conditions fails, **the mixer is sub-optimal**, and a secondary model can extract additional compression without modifying the primary predictors.

---

## 2. Structural Failure Modes in Modern Context Mixers

Why do real-world CMIX residuals violate the martingale condition?

1. **Bit-Position Regime Shifts**:
   - Bit position $b \in [0, 7]$ within an ASCII byte exhibits starkly different entropy profiles.
   - Bit 7 is almost always 0 in standard ASCII text ($P(y_t=0) \approx 0.999$).
   - Bits 6 and 5 encode character class (uppercase, lowercase, control, punctuation).
   - Bits 0–4 encode character identity.
   - While CMIX conditions weights on `(bpos, c0)`, gradient step learning rates cause residual inertia across byte boundaries.
2. **Transition Latency (Cold-Start Boundary Shocks)**:
   - When encountering a structural boundary (e.g. crossing from natural language prose into an XML tag `<` or Wikitext table `{|`), the optimal mixture weights change abruptly.
   - Online gradient descent requires multiple steps ($\approx 10\text{--}50\text{ bytes}$) to adapt weights, creating a run of positively autocorrelated prediction errors:
     $$e_t > 0, e_{t+1} > 0, \dots, e_{t+k} > 0$$
3. **Probability Miscalibration (Extreme Value Under-Confidence)**:
   - Mixers with clamped weights or aggressive L2 regularization exhibit bounded logit ranges ($|z| \le 16$).
   - For highly predictable tokens (e.g. `">"` following `"</ref"`), the true probability is $P \approx 0.9999$, but the mixer caps at $P \approx 0.999$.
   - This produces persistent small residuals that accumulate into hundreds of wasted bits.

---

## 3. Mathematical Architecture for Adaptive Residual Modeling (ARM)

Instead of feeding hundreds of additional dense inputs into the primary mixer, ARM introduces a lightweight, decoupled secondary stage:

```
[Primary Ensemble Mixer] ───► Emits logit z_base = sum(w_i * x_i)
                                    │
                                    ▼
[Residual Context Formulator] ──► Extracts Context Hash h_res:
                                  h_res = hash(bpos, sgn(e_{t-1}), |e_{t-1}| > theta, c0)
                                    │
                                    ▼
[Adaptive Residual Map (ARM)] ──► Emits logit correction delta_z:
                                  delta_z = ARM_table[h_res]
                                    │
                                    ▼
[Corrected Joint Output] ───────► z_final = z_base + delta_z
                                  p_final = squash(z_final)
                                    │
                                    ▼
[Pre-Update Loss & Arithmetic Coder]
                                    │
                                    ▼
[Post-Scoring Update Phase] ────► Update ARM_table[h_res]:
                                  delta_z^(t+1) = delta_z^(t) + eta_res * (y_t - p_final)
```

### Key Architectural Advantages:
- **Zero Primary Disturbance**: The primary mixer weights continue their normal adaptation without noticing the correction stage.
- **Microsecond Execution**: ARM is a single table lookup (`delta_z = table[h]`) and a single scalar addition, adding $< 1\text{ ns}$ per bit.
- **Symmetric Decompression**: Encoder and decoder maintain identical historical residuals and update tables synchronously.
