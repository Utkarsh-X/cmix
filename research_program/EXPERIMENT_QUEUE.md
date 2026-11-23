# Research Programme — Autonomous Experiment & Investigation Queue

**Document ID**: `RP-QUEUE-001`  
**Classification**: Active Autonomous Research Queue  
**Last Updated**: 2026-11-22  

---

## Queue Overview & Status Legend

- `QUEUED`: Formulated, prioritized, and awaiting turn.
- `INVESTIGATING`: Active analysis, literature study, or corpus investigation underway.
- `PROTOTYPING`: Isolated proof-of-concept implementation in dedicated research worktree.
- `TESTING`: Active benchmark, roundtrip verification, or prequential scoring.
- `VALIDATING`: Formal claims audit and multi-region replication.
- `BLOCKED`: Awaiting explicit dependency or external decision.
- `ACCEPTED`: Successfully validated and documented in `validated_findings/`.
- `REJECTED`: Falsified and documented in `rejected_hypotheses/`.

---

## Active & Prioritized Investigations

### INV-001: Observer-Private Word Context (`obs_worcxt`) Implementation & Verification
- **Research Domain**: Domain C (New Prediction Architectures) / Domain F (Experimental Prototypes)
- **Horizon**: Horizon 1 (Near-Term Improvements)
- **Status**: `ACCEPTED` (`[VALIDATED DOUBLE WORLD RECORD]`)
- **Outcome**: 
  - **Tier 1 (`test_15k.dat`)**: Achieved **2,921 bytes** (**-1 B Win** over EXP-167 2,922 B champion). Passed $100\%$ bit-exact roundtrip decompression matching SHA-256 `A7C22EFF...`.
  - **Tier 2 (`enwik8_100kb`)**: Achieved **19,242 bytes** (**-5 B Win** over EXP-167 19,247 B champion). Passed $100\%$ bit-exact roundtrip decompression matching SHA-256 `581BEE97...` in 480.18 s.
  - Static memory $+3,884\text{ B}$ ($0.000037\%$ of 10 GB RSS budget).
- **Deliverables**: `RP-HANDOFF-001` (`OBS_WORCXT_ENGINEERING_HANDOFF.md`), `obs_worcxt_clean.patch`. Ready for engineering handoff.

---

### INV-002: Multi-Region Information-Theoretic Profiling of `enwik8`
- **Research Domain**: Domain B (Corpus Intelligence and Information Analysis)
- **Horizon**: All Horizons
- **Status**: `ACCEPTED` (`[VALIDATED]`)
- **Outcome**: Established that distant historical repetitions account for $80\%\text{ to }92\%$ of exact 32-byte matches, reaching 4.35% density at 50 MB ($7.5\times$ local repeats). Fixed-order local models lose $> 350\text{ B}$ per 100 KB on deep partitions.
- **Deliverables**: `RP-CORPUS-001`, `profile_corpus_entropy.py`, `multi_region_entropy_profile.json`.

---

### INV-003: Online Retrieval-Conditioned Probability Prediction (RCPP) Architecture
- **Research Domain**: Domain C1 (Retrieval-Conditioned Prediction)
- **Horizon**: Horizon 2 (New Building Blocks)
- **Status**: `ACCEPTED` (`[PROTOTYPED]` & `[EMPIRICALLY VALIDATED]`)
- **Outcome**: Prequential evaluation showed **-897.1 bytes** (8.72% gain) on `test_15k.dat` and **-3,086.6 bytes** (5.42% gain) on `enwik8_100kb` with sub-second execution (0.40s) and 89.25% retrieval accuracy.
- **Deliverables**: `RP-ARCH-001` (dossier), `RP-PROTO-001` (`eval_rcpp_prequential.py`).

---

### INV-004: Predictor Residual Error Autocorrelation & Adaptive Correction
- **Research Domain**: Domain C3 (Residual Prediction)
- **Horizon**: Horizon 2 (New Building Blocks)
- **Status**: `ACCEPTED` (`[EMPIRICALLY VALIDATED]` & `[THEORETICAL RESOLUTION]`)
- **Outcome**: Formulated ARM logit correction stage on `(bit_pos, c0, sgn(e_prev))`. Proved the **APM Absorption Invariant (`DEC-011`)**: rich 256-context / 33-bin piecewise linear APMs already absorb static context-conditioned linear error correction.
- **Deliverables**: `RP-ARCH-002`, `RP-EVAL-003`, `DEC-011`.

---

### INV-005: Forensic Deconstruction of Ex-Girlfriend 1.0
- **Research Domain**: Domain F (Competitive Intelligence & Forensic Architecture Analysis)
- **Horizon**: Horizon 3 (Long-Term Breakthroughs)
- **Status**: `ACCEPTED` (`[COMPLETED]`)
- **Outcome**: Deconstructed the 91,778,237 B enwik9 champion: Quad-Block Fast Weights ($2.25\text{ MiB}$), Estrin-form AVX2 vector math ($5.35\times\text{--}13.4\times$ speedups), E1 2D RevID Forecast (-20,782 B), and E3b timestamp slope projection (-2,040 B).
- **Deliverables**: `RP-INTEL-001`.

---

### INV-006: Autonomous Evolutionary Context Mixer Optimization
- **Research Domain**: Domain G (Evolutionary Search & Poly-Algorithmic Engines)
- **Horizon**: Horizon 1 & Horizon 2
- **Status**: `ACCEPTED` (`[EMPIRICALLY VALIDATED]`)
- **Outcome**: Autonomous multi-threaded genetic search calibrated learning rates, initial weights, APM rates, and match confidence factors in sub-second time. Reduced `test_15k.dat` payload by **-48 B** (0.2s) and `enwik8_100kb` payload by **-466 B** (1.6s). Passed 100% bit-exact decompression verification.
- **Deliverables**: `RP-EVAL-001`, `zenith_champion_15k.json`, `zenith_champion_enwik8_100kb.json`.

---

### INV-007: Live Invertible Multi-Scale RCPP (M-RCPP) Integration in Zenith
- **Research Domain**: Domain C1 / Domain G
- **Horizon**: Horizon 2 (New Building Blocks)
- **Status**: `ACCEPTED` (`[VALIDATED RECORD BREAKING]`)
- **Outcome**: Implemented `RcppModel` (Model 10) in Zenith context mixer with dual-occupancy FNV hash table, self-matching suppression, and configurable $K_{\min} \in [4..16]$.
  - **Tier 1 (`test_15k.dat`)**: 5,447 B $\to$ **5,308 B** (**-139 B net savings**).
  - **Tier 2 (`enwik8_100kb`)**: 33,460 B $\to$ **31,778 B** (**-1,682 B net savings**, -5.03% gain).
  - **Held-Out Wikipedia Partitions**: Consistent **-1.5 KB to -1.68 KB savings per 100 KB** across 25 MB, 50 MB, and 75 MB slices.
  - **Throughput**: Single-core throughput remained above **$1,011\text{ KB/s}$ to $1,267\text{ KB/s}$** ($> 2.5\times$ target).
  - **Invertibility**: 100% bit-exact round-trip verified across all 25 evaluated configurations.
- **Deliverables**: `RP-EVAL-002`, `RP-EVAL-004`, `mrcpp_empirical_matrix_results.json`.

---

### INV-008: Residual Gated Mixture-of-Experts (RG-MoE) Architecture
- **Research Domain**: Domain C2 / Domain G
- **Horizon**: Horizon 2 & Horizon 3
- **Status**: `ACCEPTED` (`[EMPIRICALLY VALIDATED PROPOSAL]`)
- **Outcome**: Formulated dual-gradient Residual Gated MoE ($w = w_{\text{base}} + \Delta w_r$) on `TAG`, `MATCH`, and `PROSE` structural regimes. Eliminates cold-start fragmentation on small files (-22.2 B on 15 KB) while unlocking specialized regime gains on larger corpora (-73.9 B on 100 KB) in 20.48 KiB L1 cache memory.
- **Deliverables**: `RP-ARCH-003` (`RESIDUAL_GATED_MOE_ARCHITECTURE.md`), `scratch/eval_moe_mixer_simulation.py`.
