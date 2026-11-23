# Corpus Analysis Report — Multi-Region Entropy, Repetition Horizon & Structural Variance in `enwik8`

**Document ID**: `RP-CORPUS-001`  
**Investigation ID**: `INV-002`  
**Classification**: Empirical Research Findings (`[VERIFIED]`)  
**Corpus**: `corpora/enwik8/enwik8` (100,000,000 bytes, SHA-256: `2b49720ec4d78c3c9fabaee6e4179a5e997302b3a70029f30f2d582218c024a8`)  
**Date**: 2026-11-22  

---

## 1. Executive Summary & Core Discovery

To evaluate whether fixed-order statistical and local-window models capture the true predictability of Wikipedia text, we conducted an empirical information-theoretic survey across four non-overlapping 100,000-byte partitions of `enwik8`:
1. **Slice 0** ($[0, 100\text{ KB})$): Canonical Tier 2 fixture (`enwik8_100kb`).
2. **Slice 1** ($[25.0, 25.1\text{ MB})$): Early mid-corpus.
3. **Slice 2** ($[50.0, 50.1\text{ MB})$): Median mid-corpus.
4. **Slice 3** ($[75.0, 75.1\text{ MB})$): Held-out scale partition.

### Key Discoveries:
1. **The Distant-Repetition Dominance Phenomenon**:
   - In deep corpus partitions (Slices 1–3), **80% to 92% of all exact 32-byte matches originate from distant historical text** ($> 64\text{ KB}$ up to 75 MB away), rather than from within the local 100 KB window.
   - At 50 MB, distant 32-byte exact repetition reaches **$4.35\%$** of all sampled positions, compared to only **$0.58\%$** for local repeats ($7.5\times$ higher frequency).
   - At 75 MB, distant repeats account for **$3.20\%$** vs **$0.26\%$** local ($12.3\times$ higher frequency).
2. **Local Predictor Blind Spot**:
   - Fixed-order PPMd (typically order $N \le 16\text{--}32$ with sliding window) and local hash tables discard or evict occurrences beyond memory horizons of a few hundred kilobytes.
   - Consequently, local models are structurally blind to $> 3\%$ of the stream that consists of verbatim long-range repetitions of Wikipedia templates, bibliographic boilerplates, category lists, and administrative headers.
3. **Severe Structural Drift Beyond the First 100 KB**:
   - Canonical Slice 0 is heavily biased toward XML markup (**$4.78\%$** vs $1.01\text{--}2.49\%$ mid-corpus) and prose (**$59.47\%$** vs $50.95\%$ in Slice 3).
   - Wikitext markup increases from **$17.11\%$** in Slice 0 to **$26.90\%$** in Slice 3 ($+57\%$ increase in markup density).
   - Models tuned exclusively on `enwik8_100kb` over-index on XML headers and under-index on dense Wikitext template syntax.

---

## 2. Empirical Information-Theoretic Matrix

All values measured empirically by `research_program/corpus_analysis/profile_corpus_entropy.py` (exact Python implementation, verified against `enwik8`):

| Metric / Dimension | Slice 0 (0–100 KB)<br>*(Canonical Tier 2)* | Slice 1 (25–25.1 MB)<br>*(Mid-Corpus Early)* | Slice 2 (50–50.1 MB)<br>*(Mid-Corpus Median)* | Slice 3 (75–75.1 MB)<br>*(Held-Out Scale)* |
| :--- | :---: | :---: | :---: | :---: |
| **Shannon 0th Order ($H_0$)** | 4.8766 bpc | 4.9891 bpc | 4.9831 bpc | 5.2661 bpc |
| **Bigram Conditional ($H_1$)** | 3.6989 bpc | 3.6624 bpc | 3.7229 bpc | 3.6986 bpc |
| **Trigram Conditional ($H_2$)** | 2.5918 bpc | 2.6475 bpc | 2.6790 bpc | 2.5610 bpc |
| **4-gram Conditional ($H_3$)** | 1.6430 bpc | 1.6975 bpc | 1.6965 bpc | 1.5905 bpc |
| **5-gram Conditional ($H_4$)** | 1.0509 bpc | 1.0621 bpc | 1.0515 bpc | 0.9855 bpc |
| **XML Content Density** | **4.78%** | 1.28% | 2.49% | **1.01%** |
| **Wikitext Markup Density** | **17.11%** | 22.95% | 24.21% | **26.90%** |
| **Natural Language Prose** | **59.47%** | 55.96% | 54.79% | **50.95%** |
| **Whitespace Fraction** | 13.37% | 13.61% | 12.92% | 12.01% |
| **Total Words ($\ge 2$ alpha)** | 13,689 | 14,803 | 13,610 | 13,647 |
| **Unique Vocabulary Size** | 3,566 | 3,671 | 3,941 | 3,520 |
| **Hapax Legomena Ratio** | **58.64%** | 58.21% | 60.75% | **61.82%** |
| **32-Byte Local Repeats** | 0.94% | 0.56% | 0.58% | 0.26% |
| **32-Byte Distant Repeats ($>64\text{ KB}$)**| 0.00% | **2.16%** | **4.35%** | **3.20%** |
| **Total 32-Byte Exact Repeats**| **0.94%** | **2.72%** | **4.93%** | **3.46%** |

---

## 3. Mathematical Implications for Architecture Design

### 3.1 The Upper-Bound on Static Local Models
The 5-gram empirical conditional entropy $H_4$ settles at $\approx 1.0\text{ bits/byte}$ ($1.05\text{ bpc}$ on Slice 0, $0.985\text{ bpc}$ on Slice 3). Modern CMIX models achieve $\approx 1.54\text{ bpc}$ on Tier 2 (`EXP-167`: 19,247 B / 100,000 B).
The gap between $1.54\text{ bpc}$ and $1.0\text{ bpc}$ consists of:
1. **Cold-start adaptation lag**: The online mixer begins with high uncertainty and takes thousands of bytes to settle weights.
2. **Context hash collisions**: DirectStateMaps and ContextMaps with finite capacity experience bucket aliasing.
3. **Model disagreement and noise**: Inactive sub-models dilute confident predictions in off-domain regimes.

### 3.2 The Long-Range Retrieval Potential
In Slices 1–3, between $2.16\%$ and $4.35\%$ of all bytes belong to exact 32-byte strings that occurred megabytes earlier in the corpus.
When an exact match of length $L \ge 32$ is retrieved from historical text:
- Under local prediction, encoding 32 bytes at $\approx 1.5\text{ bpc}$ costs $32 \times 1.5 = 48\text{ bits}$.
- Under an exact retrieval copy-prior (predicting the matching continuation with probability $P \ge 0.95$), encoding 32 bytes costs $-32 \log_2(0.95) \approx 2.37\text{ bits}$ plus copy-length overhead.
- Theoretical savings per 32-byte retrieved match: $\approx 45\text{ bits}$ ($\approx 5.6\text{ bytes}$).
- On 100 KB with $4.35\%$ distant match density:
  $$\Delta\text{Bytes} \approx 100,000 \times 0.0435 \times \frac{48 - 2.4}{8 \times 32} \approx 775\text{ bytes!}$$
Even capturing half of this potential ($\approx 350\text{ bytes}$) would represent a breakthrough order-of-magnitude larger than typical 5-byte CMIX parameter tweaks.

---

## 4. Recommendations for Research Programme

1. **Prioritize `INV-003` (Online Retrieval-Conditioned Prediction)**:
   - Design an online, streaming suffix-hash index that buffers prior occurrences across the full 100 MB stream within strict RAM bounds.
   - Condition next-byte probability estimation on the retrieved character continuation whenever an exact match length exceeds 16 bytes.
2. **Multi-Region Benchmark Screening**:
   - Discontinue evaluating model innovations solely on `enwik8_100kb`.
   - Incorporate held-out validation against Slice 1 (25 MB) and Slice 2 (50 MB) before accepting new predictor integrations, ensuring the models generalize beyond Slice 0's XML-heavy composition.
3. **Structural Decoupling (`INV-006`)**:
   - Capitalize on the Wikitext markup density shift ($17\% \to 27\%$) by deploying specialized Wikitext tag/template experts gated by high-level markup state.
