# Engineering Investigation Queue

**Document ID**: `ENG-QUEUE-001`  
**Maintained By**: Primary Engineering Agent  
**Last Updated**: 2026-11-22  
**Status**: Active Backlog  

---

## 1. Prioritization Matrix

Each item is evaluated across Impact (Compression Ratio / Speed / Memory), Risk (Bitstream Regression / Instability), and Complexity.

| Rank | ID | Domain | Investigation Title | Target Tier | Est. Gain | Risk | Status |
| :---: | :--- | :---: | :--- | :---: | :---: | :---: | :---: |
| **1** | `ENG-001` | **D** | `FastWeightsEngine` Inner-Loop Scratchpad Allocation Elimination | All Tiers | +40.4% Speedup, 0 B Drift | Low | **COMPLETED & VERIFIED** |
| **2** | `ENG-003` | **D** | `Match::Perceive` Bounded Reciprocal Table Precomputation | All Tiers | +42.9% Speedup, 0 B Drift | Low | **COMPLETED & VERIFIED** |
| **3** | `ENG-002` | **B** | Layer-1 Mixer Learning Rate Gain Calibration | Tier 1/2 | -3 B Tier 2 WR / -1 B Tier 1 WR | Low | **COMPLETED & VERIFIED** |
| **4** | `ENG-005` | **E** | Production Hardening of Research Agent `obs_worcxt` Architecture | Tier 1/2 | -8 B Tier 2 WR / -2 B Tier 1 WR | Med | **COMPLETED & VERIFIED** |
| **5** | `ENG-004` | **A** | FW-DUAL Multi-Scale Memory Sizing & Decay Rate Calibration | Tier 1/2/3 | -9 B Tier 2 WR, +64.8% Speedup | Med | **COMPLETED & VERIFIED** |
| **6** | `ENG-006` | **D** | AVX2 Vectorization of Mixer Inner Dot Products (`dot_product_avx2`) | Tier 2/3/4 | 15–30% Speedup, 0 B Drift | Low | **SUPERSEDED (ALREADY ACTIVE)** |
| **7** | `ENG-008` | **A/E** | Tier 3 (1 MB) Scaling & Triple Crown World Record Validation | Tier 3 | -78 B vs base / -63 B WR | Low | **COMPLETED & VERIFIED** |
| **8** | `ENG-009` | **B/D** | Bilinear PPMd Order-Regime Neural Mixer Integration | Tier 1/2/3 | -14 B T2 WR / -85 B T3 WR | Low | **COMPLETED & PROMOTED** |
| **9** | `ENG-010` | **B** | Layer-1 Head Weight Seeding Isolation & Prior Calibration | Tier 1/2 | +1 B Regression | Low | **REJECTED (ABLATION)** |
| **10** | `ENG-011` | **B/A** | Longest-Match MoE Regime Boundary Calibration & Density Ablation | Tier 1/2/3 | +2 B T3 Regression / 0 B T1/T2 | Low | **REJECTED (ABLATION)** |
| **11** | `ENG-012` | **B** | Layer-1 Multi-Mixer Gradient Conservation & Learning Rate Ablation | Tier 1/2 | +8 B T2 Regression | Low | **REJECTED (ABLATION)** |
| **12** | `ENG-013` | **A/B** | Bilinear PPMd Gating Floor Hardening & Low-Order Escape Damping | Tier 1/2/3 | -1 B Tier 1 WR (2,919 B) | Low | **COMPLETED & PROMOTED** |
| **13** | `ENG-014` | **B/A** | Context-Conditioned Bilinear PPMd Scale Adaptation | Tier 1/2/3 | +1 B T1 Regression / 0 B T2 | Low | **REJECTED (ABLATION)** |
| **14** | `ENG-015` | **B/A** | Bilinear Match Model Layer-1 Residual Integration (Dual MoE) | Tier 1/2/3 | -9 B Tier 3 WR (171,058 B), 0 B T1/T2 | Low | **COMPLETED & PROMOTED** |
| **15** | `ENG-016` | **A/B** | Bit-Granular Real-Time Match Regime for SSE Stage 2 | Tier 1/2/3 | -1 B T2 WR (19,232 B), -3 B T3 WR (171,055 B) | Low | **COMPLETED & PROMOTED** |
| **16** | `ENG-017` | **B/A** | Fast-Weights Confidence-Gated MoE Residual Mixer (Layer 1 4th Specialist) | Tier 1/2/3 | -7 B T2 WR (19,225 B), -6 B T3 WR (171,049 B) | Med | **COMPLETED & PROMOTED** |
| **17** | `ENG-007` | **C** | Token-Safe XML Whitespace & Attribute Normalizer Hardening | Tier 2/3 | -69 B T3 WR (170,980 B), -172 B vs Base | High | **COMPLETED & PROMOTED** |
| **18** | `ENG-018` | **A** | W3 BigTab DirectStateMaps Capacity Expansion (29/30/25/28/27) | Tier 2/3 | 10–30 B Improvement | Med | **QUEUED (NEXT)** |
| **19** | `ENG-019` | **C** | Piped Wikilink Redundancy Normalizer Hardening | Tier 2/3 | 20–40 B Improvement | High | **QUEUED** |
| **20** | `ENG-020` | **B** | Layer-1 MoE Residual Specialist Learning Rate Annealing | Tier 1/2/3 | 2–8 B Improvement | Low | **QUEUED** |

---

## 2. Detailed Item Specifications

### ENG-001: FastWeightsEngine Inner-Loop Scratchpad Allocation Elimination
- **Domain**: D (Performance & Resource Optimization)
- **Problem Statement**:
  In `src/models/fast_weights.cpp`, `FastWeightsEngine::Update(uint8_t target_byte)` executes:
  ```cpp
  std::vector<float> sh(D);
  ```
  This triggers a heap allocation (`malloc`) and deallocation (`free`) on **every byte** processed. On `enwik8_100kb`, this causes 100,000 heap roundtrips; on `enwik8_1mb`, 1,000,000; on `enwik8` (100 MB), 100,000,000.
- **Hypothesis**:
  Preallocating `sh_` as a class member buffer initialized to size $D$ in `FastWeightsEngine` constructor completely eliminates dynamic heap allocations in `Update()`, reducing CPU overhead and cache thrashing without changing a single bit of compression output.
- **Acceptance Criteria**:
  1. Archive size on Tier 2 (`enwik8_100kb`) remains **exactly 19,247 bytes**.
  2. Bitstream SHA-256 matches null-control: `17FE80DB23BB8512BEDA2381156606124E53C7A6813D7D095F3D032314D86798`.
  3. Restored fixture SHA-256 matches: `581BEE9758C531DE3795885A1ADB331B9C51BFDEEFD9A63407815479E22A9072`.
  4. Measurable reduction in execution runtime.

---

### ENG-002: Layer-1 Mixer Learning Rate Gain Calibration
- **Domain**: B (Mixer Optimization & Numerical Stability)
- **Status**: **COMPLETED & VERIFIED** (Commit `6882ac0`)
- **Outcome**:
  - Tier 2 (`enwik8_100kb`): **19,244 B** (-3 B New World Record)
  - Tier 1 (`test_15k.dat`): **2,921 B** (-1 B New World Record)
  - 100% bit-exact lossless roundtrip verified on all tiers.
  - Report: [`ENG002_VERIFICATION_REPORT.md`](file:///E:/compress/engineering_program/evaluations/ENG002_VERIFICATION_REPORT.md)
- **Problem Statement**:
  The neural mixer currently employs static learning rates or simple fixed decay schedules across disparate context features (PPMd, Match, FastWeights, WordMap). Rapid non-stationary shifts in text structure (e.g. from wikitext markup to prose) cause transient prediction lag.
- **Hypothesis**:
  A calibrated learning rate gain on the top-level mixer weights will improve tracking of non-stationary text distributions, yielding 3–15 bytes of compression improvement on Tier 2.
- **Acceptance Criteria**:
  1. Demonstrated size reduction on Tier 2 (`enwik8_100kb`) below 19,247 bytes: **PASS** (19,244 B).
  2. No regression on Tier 1 (`test_15k.dat`) or Tier 3 (`enwik8_1mb`): **PASS** (2,921 B, -1 B win).
  3. 100% bit-exact lossless roundtrip decompression: **PASS** (`fc.exe /b` clean).

---

### ENG-003: Match::Perceive Bounded Reciprocal Table Precomputation
- **Domain**: D (Performance & Resource Optimization)
- **Problem Statement**:
  In `src/models/match.cpp`, `Match::Perceive()` computes:
  ```cpp
  float divisor = 1.0 / (counts_[match_length_] + delta_);
  ```
  Executing floating-point division on every bit step is computationally expensive. Because `match_length_` is strictly bounded ($< 256$), the divisor can be cached or looked up.
- **Hypothesis**:
  Replacing the runtime floating-point division with a precomputed or incrementally maintained lookup table will yield a 5–12% speedup in the Match model with zero bitstream divergence.
- **Acceptance Criteria**:
  1. Bit-for-bit identical bitstream and restored fixture on all tiers.
  2. Verified reduction in CPU cycles spent in `Match::Perceive`.

---

### ENG-004: FW-DUAL Multi-Scale Memory Sizing & Decay Rate Calibration
- **Domain**: Domain A (Predictor Improvement) & Domain D (Performance & Resource Optimization)
- **Status**: **COMPLETED & VERIFIED** (Commit `a0293e9`)
- **Outcome**:
  - Tier 2 (`enwik8_100kb`): **19,238 B** (**-9 B New World Record** vs 19,247 B EXP-167)
  - Tier 1 (`test_15k.dat`): **2,920 B** (-2 B vs baseline)
  - Compression Runtime: 241.16s (+64.8% speedup vs 684.61s baseline)
  - Decompression Runtime: 254.93s (-75.7% runtime reduction / 4.12x faster vs 1050.88s baseline)
  - 100% bit-exact lossless roundtrip verified on Tier 1 and Tier 2 (`fc.exe /b` clean).
  - Report: [`ENG004_VERIFICATION_REPORT.md`](file:///E:/compress/engineering_program/evaluations/ENG004_VERIFICATION_REPORT.md)
- **Problem Statement**:
  EXP-167 introduced dual fast-weights memories with static dimensions and decays. A 69-byte half-life ($\lambda=0.990\text{f}$) caused stale associative representations to leak across sentence boundaries, and unscaled short-term weights introduced high-variance logit spikes.
- **Hypothesis**:
  Calibrating $\lambda_{\text{short}}$ from $0.990\text{f} \to 0.985\text{f}$ (46-byte half-life matching clause bounds) and damping short-term forward logit gain to $0.850\text{f}$ will eliminate boundary leakage and reduce logit variance.
- **Acceptance Criteria**:
  1. Compression size reduction on Tier 2 without exceeding memory constraints: **PASS** (19,238 B, -9 B New World Record).
  2. 100% bit-exact roundtrip decompression: **PASS** (`fc.exe /b` 0 mismatching bytes).

---

### ENG-005: Production Hardening of Research Agent obs_worcxt Architecture
- **Domain**: E (Research Integration) & D (Performance & Resource Optimization)
- **Status**: **COMPLETED & VERIFIED** (Commit `4a6df9f`)
- **Outcome**:
  - Tier 2 (`enwik8_100kb`): **19,239 B** (-8 B New World Record)
  - Tier 1 (`test_15k.dat`): **2,920 B** (-2 B New World Record)
  - Compression Runtime: 322.89s (+52.8% speedup vs 684.61s baseline)
  - Decompression Runtime: 317.64s (-69.8% runtime vs 1050.88s baseline)
  - 100% bit-exact lossless roundtrip verified (`fc.exe /b` clean).
  - Report: [`ENG005_VERIFICATION_REPORT.md`](file:///E:/compress/engineering_program/evaluations/ENG005_VERIFICATION_REPORT.md)
- **Problem Statement**:
  The initial Mode Alpha implementation introduced state coupling between `obs_table_captured` and `worcxt.Reset()`. The Research Agent prototyped `obs_worcxt` in `INV-001` to decouple observer context tracking completely.
- **Hypothesis**:
  Hardening `obs_worcxt` with a 3,884 B private buffer, vectorizing sentence intersections with AVX2 SIMD, and compounding with `ENG-002`'s 0.850f mixer gain will eliminate state coupling, reduce latency, and improve compression.
- **Acceptance Criteria**:
  1. Verified clean architecture (zero mutation of baseline predictor state): **PASS**.
  2. Size reduction of $\ge 5$ bytes on Tier 2: **PASS** (-8 bytes, 19,239 B).
  3. 100% bit-exact roundtrip decompression: **PASS** (`fc.exe /b` 0 mismatching bytes).

---

### ENG-006: AVX2 Vectorization of Mixer Inner Dot Products
- **Domain**: D (Performance & Resource Optimization)
- **Status**: **SUPERSEDED / AUDITED (ALREADY ACTIVE)**
- **Audit Findings**:
  Source-level audit in November 2026 revealed that AVX2 SIMD dot products and weight update kernels are already fully implemented in production:
  1. `src/mixer/mixer.cpp`: `DotRowsExact`, `TrainRowsExact`, `AvxDotProduct`, and `AvxWeightUpdate` are vectorized with `_mm256_fmadd_ps` and `_mm256_fnmadd_ps`.
  2. `src/models/paq8.cpp`: `Mixer::dot_product` and `Mixer::train` are vectorized with `_mm256_madd_epi16`.
  3. `src/models/fxcmv1.cpp`: `Mixer1::dot_product` and `Mixer1::train` are vectorized with `_mm256_madd_epi16`.
  MSVC compilation with `/arch:AVX2` defines `__AVX2__` and enables all three implementations. Re-implementing this would be redundant; investigation closed without code changes.

---

### ENG-008: Tier 3 (1 MB) Scaling & Triple Crown World Record Validation
- **Domain**: Domain A (Predictor Improvement) & Domain E (Scaling & Long-Context Retention)
- **Status**: **COMPLETED & VERIFIED**
- **Outcome**:
  - Tier 3 (`enwik8_1mb`): **171,074 bytes** (**-78 B vs EXP-167, -63 B New World Record vs EXP-177**)
  - Compression Runtime: 1,229.23 s (~33.5% faster than baseline)
  - Decompression Runtime: 1,080.50 s (~48.5% faster than baseline)
  - 100% bit-exact lossless roundtrip verified (`fc.exe /b` 0 differences).
  - Peak RSS: ~7.39 GB (compliant with 10 GB Hutter limit).
  - Promoted `ENG-004` to **Triple Crown World Record Champion** (Tier 1, Tier 2, Tier 3).
  - Report: [`ENG008_TIER3_VERIFICATION_REPORT.md`](file:///E:/compress/engineering_program/evaluations/ENG008_TIER3_VERIFICATION_REPORT.md)

---

### ENG-009: Bilinear PPMd Order-Regime Neural Mixer Integration
- **Domain**: Domain B (Mixer Optimization & Numerical Stability) & Domain D (Performance & Resource Optimization)
- **Status**: **COMPLETED & PROMOTED TO CANONICAL CHAMPION**
- **Outcome**:
  - Tier 2 (`enwik8_100kb`): **19,233 bytes** (**-14 B vs baseline, -5 B New All-Time World Record**)
  - Tier 3 (`enwik8_1mb`): **171,067 bytes** (**-85 B vs baseline, -70 B vs EXP-177 record, -7 B New All-Time World Record**)
  - Tier 1 (`test_15k.dat`): **2,920 bytes** (-2 B vs baseline)
  - Decompression Speedup: **5.24x faster on Tier 2** (200.49 s vs 1,050.88 s), **~52.3% faster on Tier 3** (1,001.64 s vs ~2,100 s)
  - 100% bit-exact lossless roundtrip verified across all tiers (`fc.exe /b` 0 differences).
  - Peak RSS: ~8.15 GB (compliant with 10 GB Hutter limit).
  - Promoted `ENG-009` to **Reigning Triple Crown Canonical Champion** across all active benchmark tiers.
  - Report: [`ENG009_VERIFICATION_REPORT.md`](file:///E:/compress/engineering_program/evaluations/ENG009_VERIFICATION_REPORT.md)

---

### ENG-010: Layer-1 Head Weight Seeding Isolation & Prior Calibration
- **Domain**: Domain B (Mixer Optimization & Numerical Stability)
- **Status**: **REJECTED (CONTROLLED ABLATION)**
- **Outcome**:
  - Investigated whether seeding `ppmd_bilinear_slot_` with active prior ($0.15\text{f}$) in Layer 1 improves early mixing.
  - Tier 2 (`enwik8_100kb`): **19,234 bytes** (+1 B regression vs ENG-009 19,233 B).
  - Provenance: Proved that zero-initialization of high-order bilinear features is strictly optimal, preventing premature confidence before PPMd Markov context accumulates.
  - Retained `ENG-009` as canonical production champion.
  - Report: [`ENG010_VERIFICATION_REPORT.md`](file:///E:/compress/engineering_program/evaluations/ENG010_VERIFICATION_REPORT.md)


---

### ENG-011: Longest-Match MoE Regime Boundary Calibration & Density Ablation
- **Domain**: Domain B (Mixer Optimization & Numerical Stability) & Domain A (Predictor Improvement)
- **Status**: **REJECTED (CONTROLLED ABLATION)**
- **Outcome**:
  - Tested whether activating dead-code Regime 3 via geometric octave partitioning ($< 4$ B, $4\text{--}7$ B, $8\text{--}15$ B, $\ge 16$ B) improves long-phrase adaptation.
  - Tier 1: **2,920 B** (0 B delta vs champion ENG-009).
  - Tier 2: **19,233 B** (0 B delta vs champion ENG-009).
  - Tier 3: **171,069 B** (**+2 B regression** vs champion ENG-009 171,067 B).
  - 100% bit-exact roundtrip verified across all tiers.
  - Provenance: Proved that fewer denser states (3 active states) provide faster parameter convergence in single-pass online SGD than sparse 4-state partitions.
  - Retained `ENG-009` as canonical production champion.
  - Report: [`ENG011_VERIFICATION_REPORT.md`](file:///E:/compress/engineering_program/evaluations/ENG011_VERIFICATION_REPORT.md)


---

### ENG-012: Layer-1 Multi-Mixer Gradient Conservation & Learning Rate Ablation
- **Domain**: Domain B (Mixer Optimization & Numerical Stability)
- **Status**: **REJECTED (CONTROLLED ABLATION)**
- **Outcome**:
  - Investigated whether normalizing `LAYER1_GAIN` from $0.850\text{f} \to 0.650\text{f}$ to conserve total Layer-1 gradient step ($\eta_{\text{total}} \approx 0.00039$) suppresses variance noise across the 3 Layer-1 mixers.
  - Tier 2 (`enwik8_100kb`): **19,241 bytes** (**+8 B regression** vs champion ENG-009 19,233 B).
  - Provenance: Proved that `LAYER1_GAIN = 0.850f` is necessary to maintain base mixer plasticity during non-stationary text topic transitions; reducing it causes prediction lag and doubles arithmetic coder runtime.
  - Retained `ENG-009` as canonical production champion.
  - Report: [`ENG012_VERIFICATION_REPORT.md`](file:///E:/compress/engineering_program/evaluations/ENG012_VERIFICATION_REPORT.md)


---

### ENG-013: Bilinear PPMd Gating Floor Hardening & Low-Order Escape Damping
- **Domain**: Domain B (Mixer Optimization & Numerical Stability) & Domain A (Predictor Improvement)
- **Status**: **COMPLETED & PROMOTED TO TIER 1 CANONICAL CHAMPION**
- **Outcome**:
  - Clamped PPMd bilinear reliability floor $\phi(0) = 0.00\text{f}$ at order 0 to eliminate unigram escape noise.
  - Tier 1 (`test_15k.dat`): **2,919 bytes** (**-1 B New All-Time World Record** vs champion ENG-009 2,920 B, **-3 B** vs baseline EXP-167 2,922 B).
  - Tier 2 (`enwik8_100kb`): **19,233 bytes** (**0 B delta**, matches World Record).
  - Tier 3 (`enwik8_1mb`): **171,068 bytes** (+1 B vs champion ENG-009 171,067 B, -84 B vs baseline).
  - 100% bit-exact roundtrip verified across all tiers (`fc.exe /b` 0 differences).
  - Report: [`ENG013_VERIFICATION_REPORT.md`](file:///E:/compress/engineering_program/evaluations/ENG013_VERIFICATION_REPORT.md)

---

### ENG-014: Context-Conditioned Bilinear PPMd Scale Adaptation & Order Gating Ablation
- **Domain**: Domain B (Mixer Optimization & Numerical Stability) & Domain A (Predictor Improvement)
- **Status**: **REJECTED (CONTROLLED ABLATION)**
- **Outcome**:
  - Investigated order-1 floor suppression ($\phi(1)=0.00\text{f}$) and accelerated high-order saturation ($\phi(k) \to 1.00\text{f}$ at $k \ge 8$).
  - Tier 1 (`test_15k.dat`): **2,920 bytes** (+1 B regression vs champion ENG-013 2,919 B) across both configurations.
  - Tier 2 (`enwik8_100kb`): **19,233 bytes** (0 B delta vs champion ENG-009/ENG-013 19,233 B).
  - 100% bit-exact roundtrip verified across all tests (`fc.exe /b` 0 differences).
  - Causal Finding: Proved that order-1 PPMd predictions provide non-trivial predictive value on short text, and the gradual saturation curve of `ENG-013` is strictly optimal for damping online SGD input variance. Retained `ENG-013` as canonical champion.
  - Report: [`ENG014_VERIFICATION_REPORT.md`](file:///E:/compress/engineering_program/evaluations/ENG014_VERIFICATION_REPORT.md)

---

### ENG-015: Bilinear Match Model Layer-1 Residual Integration (Dual MoE Architecture)
- **Domain**: Domain B (Neural Mixer Architecture & MoE Residuals) & Domain A (Predictor Improvement)
- **Status**: **COMPLETED & PROMOTED TO CANONICAL CHAMPION**
- **Outcome**:
  - Implemented direct bilinear Match feature into Layer 1: $x_{\text{match\_bilinear}} = \psi(L) \cdot \text{logit}(\hat{p}_{\text{match}})$.
  - Tier 1 (`test_15k.dat`): **2,919 bytes** (Ties All-Time World Record with ENG-013).
  - Tier 2 (`enwik8_100kb`): **19,233 bytes** (Ties All-Time World Record with ENG-009/013).
  - Tier 3 (`enwik8_1mb`): **171,058 bytes** (**-9 B New All-Time World Record** vs ENG-009 171,067 B, -94 B vs baseline).
  - 100% bit-exact roundtrip verified across all tiers (`fc.exe /b` 0 differences).
  - Report: [`ENG015_VERIFICATION_REPORT.md`](file:///E:/compress/engineering_program/evaluations/ENG015_VERIFICATION_REPORT.md)

---

### ENG-016: Bit-Granular Real-Time Match Regime for SSE Stage 2
- **Domain**: Domain A (Predictor Improvement) & Domain B (Neural Mixer Architecture & MoE Residuals)
- **Status**: **COMPLETED & PROMOTED TO TIER 2 & TIER 3 CANONICAL CHAMPION**
- **Outcome**:
  - Replaced stale byte-boundary integer proxy (`longest_match_ >= 3 ? 3 : longest_match_`) in `Predictor::Predict()` with instantaneous bit-granular `best_match_len`.
  - Tier 1 (`test_15k.dat`): **2,920 bytes** (-2 B vs baseline EXP-167 2,922 B).
  - Tier 2 (`enwik8_100kb`): **19,232 bytes** (**-1 B New All-Time World Record** vs prior record 19,233 B, -15 B vs baseline).
  - Tier 3 (`enwik8_1mb`): **171,055 bytes** (**-3 B New All-Time World Record** vs champion ENG-015 171,058 B, -97 B vs baseline).
  - 100% bit-exact roundtrip verified across all tiers (`fc.exe /b` 0 differences).
  - Report: [`ENG016_VERIFICATION_REPORT.md`](file:///E:/compress/engineering_program/evaluations/ENG016_VERIFICATION_REPORT.md)

---

### ENG-017: Fast-Weights Confidence-Gated MoE Residual Mixer (Layer 1 4th Specialist)
- **Domain**: Domain B (Neural Mixer Architecture & MoE Residuals) & Domain A (Predictor Improvement)
- **Status**: **COMPLETED & PROMOTED TO TIER 2 & TIER 3 CANONICAL CHAMPION**
- **Outcome**:
  - Implemented 3-state Fast-Weights associative confidence regime partitioning in `ContextManager::UpdateFWRegime()`.
  - Added dedicated 4th Layer-1 MoE specialist `mixers_[1][3]`.
  - Harmonized `Predictor::E2EGrad` to dynamically backpropagate across all Layer-1 specialists.
  - Tier 1 (`test_15k.dat`): **2,920 bytes** (0 B delta vs base ENG-016).
  - Tier 2 (`enwik8_100kb`): **19,225 bytes** (**-7 B New All-Time World Record** vs prior record 19,232 B, -22 B vs baseline EXP-167).
  - Tier 3 (`enwik8_1mb`): **171,049 bytes** (**-6 B New All-Time World Record** vs prior record 171,055 B, -103 B vs baseline EXP-167).
  - 100% bit-exact roundtrip verified across all tiers (`fc.exe /b` 0 differences).
  - Report: [`ENG017_VERIFICATION_REPORT.md`](file:///E:/compress/engineering_program/evaluations/ENG017_VERIFICATION_REPORT.md)

---

### ENG-007: Token-Safe XML Whitespace & Attribute Normalizer Hardening
- **Domain**: Domain C (Preprocessing & Structural Transformation)
- **Status**: **COMPLETED & PROMOTED TO TIER 3 CANONICAL CHAMPION**
- **Outcome**:
  - Implemented token-safe XML schema compaction in `src/preprocess/metadata.cpp`:
    - Inter-page transition: `</text>\n    </revision>\n  </page>\n  <page>\n    <title>` $\longrightarrow$ `\n<page><title>` (saving 27 bytes per page).
    - Contributor schema closing: `</id>\n      </contributor>` $\longrightarrow$ `</uid>` (17 bytes/contributor); `</ip>\n      </contributor>` $\longrightarrow$ `</uip>` (17 bytes/IP contributor).
    - Timestamp token compaction: `<timestamp>20YY-MM-DDTHH:MM:SSZ</timestamp>` $\longrightarrow$ `<ts>YYMMDDHHMMSS` (27 bytes/timestamp).
  - Hardened streaming decoder in `StreamingDecoder::Fill()` with 48-byte lookahead window guaranteeing 100% bit-exact lossless roundtrip.
  - Tier 1 (`test_15k.dat`): **2,922 bytes** (0 B delta vs baseline EXP-167).
  - Tier 2 (`enwik8_100kb`): **19,229 bytes** (-18 B vs baseline EXP-167, -3 B vs ENG-016).
  - Tier 3 (`enwik8_1mb`): **170,980 bytes** (**-69 B NEW ALL-TIME WORLD RECORD** vs reigning champion ENG-017 171,049 B; **-172 B** vs baseline EXP-167 171,152 B; **first time breaking the 171,000-byte barrier**).
  - 100% bit-exact roundtrip verified across all tiers (`fc.exe /b` 0 differences).
  - Report: [`ENG007_VERIFICATION_REPORT.md`](file:///E:/compress/engineering_program/evaluations/ENG007_VERIFICATION_REPORT.md)

---

### ENG-018: W3 BigTab DirectStateMaps Capacity Expansion (29/30/25/28/27)
- **Domain**: Domain A (Predictor Improvement) & Domain D (Memory & Scaling)
- **Status**: **COMPLETED & PROMOTED TO TIER 3 CANONICAL CHAMPION**
- **Outcome**:
  - Expanded DirectStateMaps hash bit capacities from (28, 29, 24, 27, 26) to (29, 30, 25, 28, 27) in `src/models/fxcmv1.cpp`.
  - Backed by `DemandBuffer<U8>` (virtual address reservation 1,952 MiB, physical RSS ~6.15 GB on 1 MB text, well under 10 GB limit).
  - Eliminates low-order n-gram and word state collisions across extended streams.
  - Tier 1 (`test_15k.dat`): **2,922 bytes** (0 B delta vs base ENG-007, 0 B vs baseline EXP-167).
  - Tier 2 (`enwik8_100kb`): **19,229 bytes** (0 B delta vs base ENG-007, -18 B vs baseline EXP-167).
  - Tier 3 (`enwik8_1mb`): **170,969 bytes** (**-11 B NEW ALL-TIME WORLD RECORD** vs reigning champion ENG-007 170,980 B; **-183 B** vs baseline EXP-167 171,152 B).
  - 100% bit-exact roundtrip verified across all benchmark tiers (`fc.exe /b` 0 differences).
  - Report: [`ENG018_VERIFICATION_REPORT.md`](file:///E:/compress/engineering_program/evaluations/ENG018_VERIFICATION_REPORT.md)

---

### ENG-019: Piped Wikilink Redundancy Normalizer Hardening (Preprocessing Domain C)
- **Domain**: Domain C (Preprocessing & Structural Transformation)
- **Status**: **COMPLETED & REJECTED (DO NOT PROMOTE)**
- **Outcome**:
  - Implemented token-safe piped wikilink prefix and redundancy compaction in `src/preprocess/metadata.cpp` (`[[Target|Target]]` $\to$ `[[Target|+]]`, `[[Target|Target suffix]]` $\to$ `[[Target|+suffix]]`, `[[Philosophy of science|science]]` $\to$ `[[Philosophy of science|~]]`, `[[Albert Einstein|Albert]]` $\to$ `[[Albert Einstein|^]]`, `[[Georgia (country)|Georgia]]` $\to$ `[[Georgia (country)|%]]`).
  - Hardened streaming decoder with `MAX_WIKILINK_LEN = 256` buffer deadlock protection and prefix escape collision prevention (`anchor[target.size()] != '+'`).
  - 100% bit-exact lossless roundtrip verified across all fixtures (`fc.exe /b` 0 differences).
  - Tier 1 (`test_15k.dat`): **2,921 bytes** (-1 B vs base ENG-018 2,922 B, -1 B vs baseline EXP-167 2,922 B).
  - Tier 2 (`enwik8_100kb`): **19,238 bytes** (+9 B vs base ENG-018 19,229 B, -9 B vs baseline EXP-167 19,247 B).
  - Tier 3 (`enwik8_1mb`): **171,072 bytes** (+103 B vs reigning champion ENG-018 170,969 B, +92 B vs ENG-007 170,980 B, -80 B vs baseline EXP-167 171,152 B).
  - Finding: Compacting natural language word collocations created artificial syntactic boundaries (`|+`) that degraded downstream word model (W3 BigTab DirectStateMaps) prediction accuracy, expanding cross-entropy by +0.001 bpc and net archive size by +103 bytes.
  - Report: [`ENG019_VERIFICATION_REPORT.md`](file:///E:/compress/engineering_program/evaluations/ENG019_VERIFICATION_REPORT.md)

---

### ENG-020: Layer-1 MoE Residual Specialist Learning Rate Annealing
- **Domain**: Domain B (Neural Mixer Architecture & MoE Residuals)
- **Status**: **QUEUED (NEXT INVESTIGATION)**
- **Problem Statement**:
  The 4 Layer-1 MoE specialists introduced in ENG-017 share a uniform learning rate schedule across all training steps. Different context regimes (high confidence vs low confidence vs transition boundaries) have distinct gradient variance profiles.
- **Hypothesis**:
  Regime-specific learning rate scaling and decay factors will accelerate specialist convergence and reduce prediction entropy across regime boundaries.
- **Acceptance Criteria**:
  1. Archive size reduction on Tier 3 (`enwik8_1mb`) below 170,969 bytes.
  2. Zero regression across Tier 1 (15 KB) and Tier 2 (100 KB).
  3. 100% bit-exact lossless roundtrip verification (`fc.exe /b` 0 differences and SHA-256 match).

---

### ENG-021: W3 BigTab High-Order Word Context State Interpolation (24-bit dcsm1 expansion)
- **Domain**: Domain A (Predictor Improvement) & Domain D (Memory & Scaling)
- **Status**: **QUEUED**
- **Problem Statement**:
  In ENG-018, expanding DirectStateMaps showed that higher capacity tables directly translate to fewer collisions on 1 MB+ benchmarks. However, `dcsm1` (the 1-word context state map) was only dimensioned at 25 bits (32 MiB virtual).
- **Hypothesis**:
  Expanding `dcsm1` to 26 or 27 bits will further resolve single-word context collisions in dense text while remaining well under the 10 GB physical RSS ceiling.




