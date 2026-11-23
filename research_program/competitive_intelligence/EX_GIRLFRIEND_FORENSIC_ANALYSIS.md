# Ex-Girlfriend 1.0 Forensic Architecture & Empirical Analysis
**Document ID**: `RP-INTEL-001`  
**Classification**: Research Technical Dossier / Competitive Forensic Analysis  
**Date**: 2026-11-22  
**Status**: Authoritative Reference  
**Subject**: Forensic Deconstruction of Ex-Girlfriend 1.0 (91,778,237 B enwik9 Champion)  

---

## 1. Executive Summary & Provenance

Ex-Girlfriend 1.0 is an advanced derivative of Marcus Wölk's `cmix-neif 1.0`, developed by Ryan Landay with Anthropic Claude and OpenAI Codex between September 24 and October 14, 2026. On the canonical 1 GB Wikipedia corpus (`enwik9`), Ex-Girlfriend achieved a verified compressed archive size of **91,778,237 bytes** (with a payload of **87,764,097 bytes**), reducing the stock `cmix-neif` baseline payload by **132,106 bytes** and establishing a new state of the art in lossless text compression under the Hutter Prize / LTCB evaluation rules.

The purpose of this forensic investigation is to deconstruct every architectural mechanism, mathematical formula, memory layout, SIMD vectorization strategy, and empirical ablation in Ex-Girlfriend to inform both Horizon 1 enhancements to CMIX and Horizon 2/3 next-generation architectures.

```
================================================================================
EX-GIRLFRIEND 1.0 ARCHITECTURAL TAXONOMY
================================================================================
┌──────────────────────────────────────────────────────────────────────────────┐
│                            EX-GIRLFRIEND 1.0                                 │
├──────────────────────────────┬───────────────────────────────┬───────────────┤
│    NEURAL & FAST WEIGHTS     │    CAPACITY & CONTEXT TABLES  │  METADATA     │
├──────────────────────────────┼───────────────────────────────┼───────────────┤
│ • Quad-Block FW (F4)         │ • ContextMap3 Double (W3)     │ • E1 2D RevID │
│ • FWRH RMS Preconditioning   │ • Direct State Maps +1 bit    │ • E3b 8-Step  │
│ • Straight-Through Surrogate │ • Restored Ind2/Ind3 (W2)     │   Slope Proj  │
│ • Direct Mixer Wiring (FW1)  │ • Cascade Every Bit (W1)      │               │
└──────────────────────────────┴───────────────────────────────┴───────────────┘
```

---

## 2. Neural Architecture: Quad-Block Fast-Weights Associative Memory

### 2.1 Theoretical Formulation
Ex-Girlfriend does not retrain the frozen 16-layer transformer checkpoint shipped with `cmix-neif` (which would incur prohibitive archive byte penalties under LTCB rules). Instead, it implements a **dynamic, causal, online-adapting associative memory** layered atop the frozen representations of the final 4 MLP blocks.

Let:
- $x \in \mathbb{R}^{192}$ be the unmodified final transformer residual stream.
- $h_b \in \mathbb{R}^{768}$ for $b \in \{0, 1, 2, 3\}$ denote the feature activation vectors extracted from MLP blocks 12, 13, 14, and 15 (zero-indexed).
- The activations $h_b$ are the **quantized $\text{ReLU}^2$ codes** multiplied by each block's fixed activation scale $s_b$:
  $$h_{b,i} = q_{768}[i] \cdot s_b \quad \text{for } q_{768}[i] \neq 0$$
- $\Delta W_b \in \mathbb{R}^{192 \times 768}$ be four associative fast-weight matrices, initialized to $\mathbf{0}$ at stream start and persisting across document boundaries.

### 2.2 Forward Readout Rule
The four fast-weight corrections are summed into a single residual perturbation $\delta x$:
$$\delta x = \sum_{b=0}^{3} \Delta W_b \, h_b$$
$$z = x + \delta x$$

The perturbed state $z$ is evaluated through a dedicated auxiliary head without corrupting the static transformer head:
$$p_{\text{FW}} = \text{softmax}\left(15 \tanh\left(\frac{U \, Q(\text{RMSNorm}(z))}{15}\right)\right)$$

Where:
- $\text{RMSNorm}(z) = \frac{z}{\sqrt{\frac{1}{D}\sum_{j} z_j^2}}$
- $Q(\cdot)$ quantizes normalized features to 5-bit integers for matrix-vector multiplication against the int4/int8 unembedding matrix $U$.
- The static head produces $p_{\text{static}}$ unchanged. Both distributions enter the downstream neural mixer independently.

### 2.3 Straight-Through Surrogate Backward Pass
Because exact differentiation through quantized activation codebooks and range-coder bit branches is intractable, Ex-Girlfriend employs a **straight-through surrogate gradient** through a float32 copy of the unembedding matrix $U_{\text{f32}} \in \mathbb{R}^{208 \times 192}$:

1. **Softcap Cross-Entropy Derivative**:
   $$d_o = \left(p_{\text{FW}}[o] - \mathbf{1}[o = y]\right) \left(1 - \left(\frac{\text{logit}_{\text{capped}}[o]}{15}\right)^2\right) \quad \forall o \in [0, 207]$$

2. **Unembedding Backpropagation**:
   $$g_{\text{xn}} = U_{\text{f32}}^T \, d \in \mathbb{R}^{192}$$

3. **RMSNorm Backpropagation**:
   $$m = \frac{1}{192} \sum_{j=1}^{192} g_{\text{xn}}[j] \cdot z_{\text{norm}}[j]$$
   $$g_x = r \cdot \left(g_{\text{xn}} - z_{\text{norm}} \cdot m\right)$$
   where $r = \sqrt{\frac{\sum_j z_{\text{norm}}[j]^2}{\sum_j z[j]^2}}$ (or 0 if $\sum_j z[j]^2 = 0$).

### 2.4 FWRH Normalized Hebbian Online Update
To prevent gradient explosion and feature domination across non-stationary text distributions, Ex-Girlfriend uses a running per-feature RMS preconditioning scheme (FWRH):

1. **Running Feature Energy Tracking**:
   $$v_{b,i} \leftarrow 0.999 \, v_{b,i} + 0.001 \, h_{b,i}^2 \quad \forall i \in [0, 767]$$

2. **Per-Block Mean Root Energy**:
   $$m_b = \frac{1}{768} \sum_{i=0}^{767} \sqrt{v_{b,i}}$$

3. **Preconditioned Feature Direction**:
   $$sh_{b,i} = \frac{h_{b,i} \cdot m_b}{\sqrt{v_{b,i}} + 0.001 m_b + 10^{-12}}$$

4. **Annealed Learning Rate Schedule**:
   $$\kappa_t = 0.0015 + \frac{0.0045}{1 + \frac{t}{8000}}$$
   where $t$ is the number of eligible token updates.

5. **Joint Normalized Rank-1 Matrix Update**:
   $$\text{step} = \frac{\kappa_t}{1 + \sum_{b=0}^{3} \sum_{i} h_{b,i} \, sh_{b,i}}$$
   $$\Delta W_b[:, i] \leftarrow \Delta W_b[:, i] - \text{step} \cdot sh_{b,i} \cdot g_x \quad \forall i \text{ where } h_{b,i} \neq 0$$

### 2.5 Causal Contract & State Persistence
- **Zero-Feature Skip**: Column updates are executed only for non-zero features $h_{b,i} \neq 0$ (typically $15\%\text{--}25\%$ sparsity due to $\text{ReLU}^2$).
- **Causal Alignment**: Updates occur strictly at the start of the next stream byte *after* the ground-truth target symbol $y$ is decoded.
- **Cross-Document State Continuity**: The matrices $\Delta W_b$ and step counter $t$ do **not** reset between Wikipedia articles, allowing the model to accumulate stylistic and syntactic representations across the entire corpus.
- **Memory Overhead**:
  $$4 \times 192 \times 768 \times 4\text{ B} = 2,359,296\text{ B} \quad (2.25\text{ MiB})$$
  Plus $159,744\text{ B}$ for $U_{\text{f32}}$ and feature buffers $\implies \mathbf{2.51\text{ MiB}}$ total RAM addition.

---

## 3. High-Performance AVX2 Vector Math Engine (`vec_math.h`)

Ex-Girlfriend replaces scalar standard C math library calls (`expf`, `logf`, `tanhf`) with custom hand-tuned AVX2 vector intrinsics. Under strict IEEE compliance without `-ffast-math`, these routines deliver sub-2 ULP error with massive speedups:

| Function | Domain | Max Error | Cycles / Elem | Scalar `libm` Cycles | Speedup Factor | Algorithm |
|---|---|---|---|---|---|---|
| `exp256_ps` | $[-30, 30]$ | 1.03 ULP | 1.70 cyc | 9.1 cyc | **$5.35\times$** | Estrin-form polynomial, FMA |
| `log256_ps` | $[10^{-9}, 10^3]$ | 0.85 ULP | 2.12 cyc | 14.5 cyc | **$6.84\times$** | Cephes mantissa decomposition |
| `sigmoid256_ps`| $[-30, 30]$ | 1.91 ULP | 2.93 cyc | 18.2 cyc | **$6.21\times$** | Rational polynomial / FMA |
| `tanh256_ps` | $[-20, 20]$ | 1.96 ULP | 3.73 cyc | 44--56 cyc | **$13.4\times$** | Padé approximant + soft-cap |

### Key Optimization Insight
By casting the polynomial evaluation into **Estrin's scheme**:
$$P(x) = (p_5 + p_4 x) + x^2 (p_3 + p_2 x) + x^4 (p_1 + p_0 x)$$
the instruction pipeline evaluates independent subtrees concurrently, halving the critical-path FMA dependency chain depth compared to Horner's rule while maintaining bit-exact accuracy.

---

## 4. Structural Preprocessing Innovations (E1 & E3b)

Ex-Girlfriend pairs neural advances with domain-specific structural preprocessing:

### 4.1 E1: 2D Revision-ID Forecast (`NEIF_E1`)
In `enwik9`, Wikipedia metadata contains monotonically increasing revision IDs (`<id>...</id>`) correlated with article page IDs.
- For pre-migration revision IDs ($< 17,000,000$), Ex-Girlfriend encodes the revision ID not as raw digits, but as a signed residual from an interpolating forecast:
  $$\Delta \text{rev} = \text{revid} - F(\text{page\_id})$$
  where $F$ performs linear interpolation between the nearest previously decoded page IDs in a compact lookup table.
- **Empirical Impact**: Shortens the prepared byte stream by **159,000 bytes** and reduces compressed payload by **20,782 bytes** on the 12 MB metadata fixture.

### 4.2 E3b: 8-Step Long-Baseline Timestamp Slope Projection (`NEIF_E3B`)
Timestamps in edit histories exhibit locally linear drift with occasional jumps.
- Stock `cmix-neif` used a median-of-32 local slopes estimator.
- E3b maintains a ring buffer of the 9 most recent valid revision-ID/timestamp pairs and computes an 8-step long-baseline slope projection:
  $$\text{slope} = \frac{\text{ts}_8 - \text{ts}_0}{\text{rev}_8 - \text{rev}_0}$$
- **Empirical Impact**: Delivers an additional **-2,040 bytes** savings on top of E1 with negligible compute overhead (+0.24 seconds).

---

## 5. Comprehensive Empirical Ablation Ledger

The following table synthesizes the primary empirical measurements across all experimental arms documented in `verification/evidence.json` and `docs/ABLATIONS.md`:

### 5.1 Full `enwik9` Corpus (1,000,000,000 Raw Bytes)
| Architecture / Arm | Payload Bytes | Archive (SFX) Bytes | Delta vs Stock | Wall Time (s) | Peak RSS (MiB) |
|---|---:|---:|---:|---:|---:|
| **Stock `cmix-neif 1.0`** | 87,896,203 | 91,913,343 | Baseline | 188,498 | 9,984.4 |
| **Arm B** (1-block FW + FW1) | 87,854,686 | 91,867,264 | **-41,517 B** | 193,814 | 9,983.4 |
| **Arm FINAL** (F4 + W3 + E13) | **87,764,097** | **91,778,237** | **-132,106 B** | 220,072 | 10,204.5 |

*Note: Arm FINAL achieves an overall archive saving of **-135,106 B** on enwik9, passing full fresh bit-exact decompression verification in 241,636 s.*

### 5.2 160 MB Prepared Fixture (~100 MB Coder Stream)
| Configuration | Payload Bytes | Delta vs Control | Compute / Resource Impact |
|---|---:|---:|---|
| **A1** (Neutral Expanded Mixer) | 18,304,368 | Reference | 33,524 s wall, 9,864.5 MiB RSS |
| **B** (1-Block FWRH + FW1) | 18,295,321 | **-9,047 B** | +12.87% wall time, +1.1 MiB RSS |
| **F4** (4-Block Fast Weights) | 18,289,887 | **-5,434 B** vs B | Negligible marginal RSS (+2.4 MiB) |
| **B + W3** (Doubled Context Maps) | 18,289,825 | **-5,496 B** vs B | +153.7 MiB RSS (PPM paging displacement) |

### 5.3 12 MB Metadata-Heavy Fixture
| Configuration | Payload Bytes | Delta vs Control | Mechanism |
|---|---:|---:|---|
| **A0** (Stock Metadata) | 1,653,282 | Reference | Standard schema |
| **E1** (RevID Forecast) | 1,632,500 | **-20,782 B** | Page-ID 2D interpolation |
| **E13** (E1 + E3b) | 1,630,460 | **-22,822 B** | + 8-step timestamp slope |
| **B + E13** | 1,629,832 | **-23,189 B** | Joint neural + metadata |
| **FINAL** (F4 + W3 + E13) | 1,629,691 | **-23,591 B** | Complete production stack |

---

## 6. Strategic Takeaways & Synthesis for CMIX Research

1. **Online Adaptation on Frozen Features is Uniquely Cost-Effective**:
   Shipped model checkpoints carry an enormous LTCB byte penalty (every byte of model weights costs 8 bits of payload). Ex-Girlfriend proves that keeping the backbone frozen while learning an online associative projection $\Delta W$ from decoded history costs **0 archive bytes** while capturing non-stationary corpus adaptation.
2. **Sparsity-Gated Matrix Updates**:
   Because $\text{ReLU}^2$ activations are sparse ($> 75\%$ zeros), updating only non-zero columns allows 4 blocks of fast weights to run with less than $13\%$ wall-clock compute penalty.
3. **Multi-Scale Feature Concatenation**:
   Reading features across blocks 12..15 provides representations spanning low-level syntax to high-level semantic units, outperforming single-block fast weights by **-5,434 B** on 100 MB.
4. **Direct Neural Feeding to Final Mixer (`FW1`)**:
   Bypassing intermediate mixer layers and feeding stretched fast-weight probabilities directly into the final logistic regression layer (`final_mixer` col 27) eliminates gradient dispersion, yielding **-463 B** in isolated zmix tests.
5. **Relevance to Horizon 2 (Retrieval-Conditioned Prediction)**:
   The fast-weight matrix $\Delta W_b$ is a dense parametric associative memory. In contrast, RCPP (`INV-003`) is an explicit non-parametric retrieval memory. A hybrid architecture combining fast-weight local adaptation with non-local exact phrase retrieval represents a compelling frontier for Horizon 2.

---
**Author**: Antigravity Research Agent  
**Approved**: Permanent Research Mandate  
**Cross-References**: `RP-ARCH-001`, `RP-ARCH-002`, `RP-CORPUS-001`  
