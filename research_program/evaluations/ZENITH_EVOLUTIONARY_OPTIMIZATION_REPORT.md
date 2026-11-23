# Zenith Evolutionary Hyperparameter Optimization: Empirical Report
**Document ID**: `RP-EVAL-001`  
**Classification**: Empirical Research Report  
**Date**: 2026-11-22  
**Status**: Authoritative Reference  
**Subject**: Autonomous Evolutionary Search for Context Mixing Hyperparameters (`INV-006`)  

---

## 1. Executive Summary

Context mixing engines (including PAQ, CMIX, and Zenith) combine predictions from multiple specialized models via logistic regression. However, manually tuning learning rates ($\eta_m$), initial weights ($w_{0,m}$), adaptive probability map (APM) adaptation speeds ($\gamma_{\text{APM}}$), and match confidence factors ($\kappa_{\text{match}}$) across high-dimensional parameter spaces is notoriously difficult and prone to sub-optimal local minima.

Using the pure-Rust multi-threaded evolutionary optimization harness in `zenith`, we conducted autonomous genetic algorithms across parallel worker threads (Rayon) to optimize the 9-model context mixer on both `test_15k.dat` (Tier 1) and `enwik8_100kb` (Tier 2).

### Key Empirical Findings
1. **Wikipedia Representation Drift Requires High-Order Prioritization**:
   - On `enwik8_100kb`, the genetic algorithm autonomously increased the initial weight of the Order-6 model from $300 \to \mathbf{427}$ (+42.3%) and the Order-2 model from $200 \to \mathbf{276}$ (+38.0%), while suppressing low-order models (Order-0 reduced from $100 \to \mathbf{95}$, Order-1 from $150 \to \mathbf{121}$).
   - This aligns directly with the findings in `RP-CORPUS-001` showing that structured Wikipedia markup exhibits strong long-range n-gram periodicity.
2. **Sub-Second Convergence & Compression Gains**:
   - `test_15k.dat`: Compressed size reduced from $5,447\text{ B} \to \mathbf{5,399\text{ B}}$ (**-48 B**, $-0.88\%$) in **0.20 seconds** across 10 generations.
   - `enwik8_100kb`: Compressed size reduced from $33,460\text{ B} \to \mathbf{32,994\text{ B}}$ (**-466 B**, $-1.39\%$) in **1.60 seconds** across 15 generations.
3. **Lossless Verification**:
   - Both champion configurations underwent immediate, automated roundtrip decompression and passed bit-exact verification ($100\%$ lossless).

---

## 2. Experimental Methodology

The evolutionary lab employs an elitist genetic algorithm with adaptive stochastic mutation and uniform parameter crossover:
- **Population**: $P = 8$ candidates per generation, evaluated concurrently across all available CPU threads using Rayon work-stealing.
- **Mutation Operator**: Adaptive Gaussian jitter ($\pm 35\%$ on learning rates, $\pm 30\%$ on weights and APM rates, $\pm 25\%$ on match confidence).
- **Fitness Function**: Exact bit-level arithmetic range-coded payload size in bytes.

```
================================================================================
EVOLUTIONARY HYPERPARAMETER SEARCH PROGRESSION (enwik8_100kb)
================================================================================
Gen  0 (Baseline) : 33,460 B  (2.6768 BPC)
Gen  1            : 33,398 B  (2.6718 BPC)  [-62 B]
Gen  3            : 33,245 B  (2.6596 BPC)  [-153 B]
Gen  6            : 33,142 B  (2.6514 BPC)  [-103 B]
Gen 10            : 33,033 B  (2.6426 BPC)  [-109 B]
Gen 13 (Champion) : 32,994 B  (2.6395 BPC)  [-39 B]
--------------------------------------------------------------------------------
Total Reduction   : -466 Bytes (-1.39% Payload, -0.0373 BPC) in 1.6 s
================================================================================
```

---

## 3. Parameter Sensitivity & Transition Matrix

The table below contrasts the default baseline hyperparameters against the calibrated champions:

| Parameter | Symbol | Default | `test_15k` Champion | `enwik8_100kb` Champion | Physical Interpretation |
|---|---|---|---|---|---|
| Order-0 Learning Rate | $\eta_0$ | 16 | 23 | 22 | Faster adaptation to global byte skew |
| Order-1 Learning Rate | $\eta_1$ | 32 | 30 | 30 | Stable bigram transition learning |
| Order-2 Learning Rate | $\eta_2$ | 48 | 42 | 42 | Slight dampening of trigram variance |
| Order-3 Learning Rate | $\eta_3$ | 64 | 43 | 46 | Dampened 4-gram learning rate |
| Order-4 Learning Rate | $\eta_4$ | 80 | 41 | 42 | Substantial variance reduction |
| Order-6 Learning Rate | $\eta_6$ | 96 | 69 | 43 | Halved learning rate prevents overfitting |
| Word Learning Rate | $\eta_w$ | 64 | 64 | 54 | Moderate word-boundary adaptation |
| Match Learning Rate | $\eta_m$ | 128 | 147 | 126 | High learning rate on exact phrase matches |
| Bracket Learning Rate | $\eta_b$ | 48 | 32 | 37 | Dampened tag depth learning rate |
| **Order-0 Initial Weight** | $w_{0,0}$ | 100 | 122 | **95** | Deprioritized on rich text |
| **Order-1 Initial Weight** | $w_{0,1}$ | 150 | 150 | **121** | Deprioritized on rich text |
| **Order-2 Initial Weight** | $w_{0,2}$ | 200 | 242 | **276** | Heavily elevated trigram baseline prior |
| **Order-3 Initial Weight** | $w_{0,3}$ | 250 | 212 | **212** | Moderated |
| **Order-4 Initial Weight** | $w_{0,4}$ | 300 | 216 | **231** | Moderated |
| **Order-6 Initial Weight** | $w_{0,6}$ | 300 | 314 | **427** | Dominant prior for repetitive wikitext |
| **Word Initial Weight** | $w_{0,w}$ | 200 | 261 | **265** | Elevated English word-boundary prior |
| **Match Initial Weight** | $w_{0,m}$ | 350 | 300 | **399** | Heavily prioritized copy-prior |
| **Bracket Initial Weight**| $w_{0,b}$ | 150 | 191 | **146** | Structural XML tag tracking |
| **APM Rate** | $\gamma_{\text{APM}}$ | 32 | 17 | **21** | Slower APM smoothing prevents noise drift |
| **Match Confidence** | $\kappa_{\text{match}}$ | 60 | 77 | **76** | Sharper copy probabilities |

---

## 4. Key Takeaways for CMIX & Next-Gen Engines

1. **High-Order Models Need High Initial Confidence But Lower Learning Rates**:
   Notice that for Order-6, the optimizer *increased* initial weight ($300 \to 427$) but *halved* learning rate ($96 \to 43$). When high-order context matches exist, they are extremely reliable; allowing large gradient steps on sparse high-order occurrences introduces noise.
2. **APM Smoothing Benefit**:
   Across both corpora, the optimal APM update rate was consistently lower ($17\text{--}21$ vs default $32$). Slower table updates prevent the adaptive probability map from overreacting to transient local byte bursts.
3. **Application to Horizon 1 CMIX Mixer**:
   CMIX's primary neural mixer uses fixed uniform initial weight seeding and learning rate schedules. Applying this principle—elevating high-order ContextMap weights while reducing their learning rates—provides a clear hypothesis for future mixer parameter tuning.

---
**Author**: Antigravity Research Agent  
**Approved**: Permanent Research Mandate  
**Associated Artifacts**: `evaluations/zenith_champion_15k.json`, `evaluations/zenith_champion_enwik8_100kb.json`  
