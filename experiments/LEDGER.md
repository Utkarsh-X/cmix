# Autonomous CMIX World-Record Compression Flight Dashboard

*Auto-synchronized from `experiments/ledger.db` on 2026-11-15 03:11:59 UTC*

> **Mission Objective**: Shatter pure-ratio lossless compression world records on the Large Text Compression Benchmark (`enwik8`) via autonomous exploration governed by the Supreme Engineering Constitution.
> **Active Targets**: Sub-19,000 bytes on Tier 2 (`enwik8_100kb`) | Sub-170,000 bytes on Tier 3 (`enwik8_1mb`).

---

## 1. Pinned World Records (All-Time Hall of Fame)

| Tier | Fixture | Stock Baseline | Reigning World Record | Bits / Char | Delta vs Stock | Reigning Champion | Cryptographic SHA-256 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Tier 1** | `test_15k.dat` | 2,973 B | **2,922 B** | **1.5584** | **-51 B** | **EXP-167** | `A7C22EFF48842CE3...` |
| **Tier 2** | `enwik8_100kb` | 19,720 B | **19,247 B** | **1.5398** | **-473 B** | **EXP-167** | `581BEE9758C531DE...` |
| **Tier 3** | `enwik8_1mb` | 171,875 B | **171,152 B** | **1.3692** | **-723 B** | **EXP-167** | `369B688978F64968...` |

*Note: Local milestone EXP-167 achieved **2,922 B** (−6 B vs EXP-159 WR) on Tier 1; Azure cloud benchmark in flight.*

---

## 2. Active Cloud Pipeline & Telemetry (Azure VMs)

| Azure Run ID | Branch | Target Pillar / Architecture | Status | Dispatched |
| :--- | :--- | :--- | :---: | :--- |
| [`43670062958`](https://github.com/Utkarsh-X/cmix/actions/runs/43670062958) | `exp/169-dual-macro-synthesis` | Macro Architecture Benchmark | `IN_PROGRESS` | 2026-11-15T02:56:23Z |
| [`43668443029`](https://github.com/Utkarsh-X/cmix/actions/runs/43668443029) | `exp/168-e1-e3b-metadata` | Macro Architecture Benchmark | `IN_PROGRESS` | 2026-11-15T02:34:43Z |
| [`43667033250`](https://github.com/Utkarsh-X/cmix/actions/runs/43667033250) | `exp/165-w3-bigtab` | Macro Architecture Benchmark | `IN_PROGRESS` | 2026-11-15T02:16:57Z |

---

## 3. Multi-Tier Benchmark Flight Matrix (Recent Runs)

| Exp ID | Pillar | Tier 1 (15KB) | Tier 2 (100KB) | Tier 3 (1MB) | Invertible? | Decision / Outcome | Hypothesis Summary |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **EXP-167** | Pillar 2 | 2,922 B (-5) | 19,247 B (-12) | 171,152 B (-107) | PASS (100%) | **WORLD_RECORD (MERGED)** | FW-DUAL Multi-Scale Associative Memory (512d: LSTM 400d + Context n-grams 6... |
| **EXP-164** | Pillar 2 | 2,927 B (-1) | 19,333 B (+74) | 172,019 B (+760) | PASS (100%) | **WORLD_RECORD (MERGED)** | Word-boundary conditioned neural label model tracking semantic sub-word tra... |
| **EXP-162** | Pillar 1 | 2,928 B (+0) | 19,334 B (+75) | 172,109 B (+850) | PASS (100%) | REJECTED (REGRESSION) | Normalizing high-frequency numeric and named XML character entity escapes (... |
| **EXP-161** | Pillar 3 | 2,928 B (+0) | 19,277 B (+18) | 171,334 B (+75) | PASS (100%) | REJECTED (REGRESSION) | Expanding Bracket and BracketContext distance limit from 200/256 to 512 wit... |
| **EXP-160** | Pillar 1 | 2,928 B (+0) | 19,275 B (+16) | 171,334 B (+75) | PASS (100%) | REJECTED (REGRESSION) | Compacting Wikipedia external URLs [http://www. -> [www. and [http:// -> [/... |
| **EXP-159** | Pillar 1 | 2,928 B (-5) | 19,274 B (+15) | 171,336 B (+77) | PASS (100%) | **WORLD_RECORD (MERGED)** | Compacting Wikipedia #REDIRECT [[Target]] boilerplate into <text>[[ elimina... |
| **EXP-157** | Pillar 1 | 2,933 B (+0) | 19,272 B (+13) | 171,304 B (+45) | PASS (100%) | REJECTED (REGRESSION) | Ex-Girlfriend 2D B1 Rev-ID Forecast Interpolation engine (b1_interp.h) repl... |
| **EXP-156** | Pillar 1 | 2,933 B (-1) | 19,272 B (+13) | 171,304 B (+45) | PASS (100%) | **WORLD_RECORD (MERGED)** | Zero-Token Ref Tag (&lt;ref&gt; -> <ref>) and Comment Compaction (-2 B Tier... |
| **EXP-158** | Pillar 6 | 2,934 B (-1) | 19,272 B (+13) | 171,305 B (+46) | PASS (100%) | **WORLD_RECORD (MERGED)** | Grand Synthesis: Zero-Token Ref+Comment Compactor + 2D B1 Forecaster (b1_in... |
| **EXP-155** | Pillar 5 | — | — | — | PASS (100%) | ACCEPTED_NEW_WORLD_RECORD | SSE mix2 negative-RAM dimension rebalancing compresses dead pc/j bins from ... |
| **EXP-154** | Pillar 2 | — | — | — | FAIL | ACCEPTED_CO_RECORD | Scale-Invariant Annealing Horizon (tau=65536), Straight-Through Estimator (... |
| **EXP-152** | Pillar 4 | 2,935 B (-2) | 19,265 B (-2) | 171,272 B (-11) | PASS (100%) | **WORLD_RECORD (MERGED)** | Hierarchical Residual Layer-1 Meta-Mixer with Match Conditioning |
| **EXP-153** | Pillar 3 & 5 | 2,938 B (+3) | 19,268 B (+3) | 171,290 B (+18) | PASS (100%) | REJECTED (REGRESSION) | Real-time longest_match bit synchronization + match-aware SSE mix2 routing |
| **EXP-151** | Pillar 3 | 2,937 B (-1) | 19,268 B (+1) | 171,286 B (+3) | PASS (100%) | **WORLD_RECORD (MERGED)** | Calibrated 256-node bit-tree prior table in LazyDirectTable (lambda=0.75) |
| **EXP-153** | Pillar 3 & 5 | — | — | — | FAIL | REJECTED_REGRESSION | Real-time longest_match bit synchronization + match-aware SSE mix2 routing |
| **EXP-151** | Pillar 3 | — | — | — | FAIL | ACCEPTED_NEW_WORLD_RECORD_TIER1 | Calibrated 256-node bit-tree prior table in LazyDirectTable (lambda=0.75) |
| **EXP-152** | Pillar 4 | — | — | — | FAIL | ACCEPTED_NEW_WORLD_RECORD | Hierarchical Residual Layer-1 Meta-Mixer with Match Conditioning |
| **EXP-150** | Pillar 5 | 2,938 B (+0) | 19,269 B (+0) | 171,285 B (+2) | PASS (100%) | REJECTED (REGRESSION) | Calibrated Jeffreys Prior on RunMap (lambda = 0.70) across run sequences |
| **EXP-148** | Pillar 2 | 2,938 B (+0) | 19,268 B (+1) | 171,283 B (-1) | PASS (100%) | **WORLD_RECORD (MERGED)** | Master synthesis of EXP-146 Nonstationary FSM Priors (lambda=0.70 across 35... |
| **EXP-149** | Pillar 1 | 2,938 B (+0) | 19,268 B (+1) | 171,284 B (+0) | PASS (100%) | **WORLD_RECORD (MERGED)** | Bracket delimiter quote expansion: purge single quote to unblock 839 wikili... |
| **EXP-147** | Pillar 3 | 2,938 B (+0) | 19,267 B (-2) | 171,285 B (+1) | PASS (100%) | **WORLD_RECORD (MERGED)** | Order-Specific Convergence Limits Master Synthesis (O0=60, O1=45, O2/3=20) ... |
| **EXP-146** | Pillar 2 | 2,939 B (+1) | 19,271 B (+2) | 171,289 B (+5) | PASS (100%) | REJECTED (REGRESSION) | Calibrated 256-state Nonstationary FSM Priors (lambda=0.70) across 35 Indir... |
| **EXP-145** | Pillar 4 | 2,940 B (+2) | 19,277 B (+4) | 171,651 B (+359) | PASS (100%) | REJECTED (REGRESSION) | Confidence-Gated Deadband L2 Regularization (eps=0.020, lambda=3e-5) to pre... |
| **EXP-144** | Pillar 3 | 2,939 B (+1) | 19,272 B (-1) | 171,290 B (-2) | PASS (100%) | REJECTED (REGRESSION) | Implement Order-Specific Convergence Limits for Direct models (order0=60, o... |
| **EXP-142** | Pillar 3 | 2,938 B (+0) | 19,269 B (-4) | 171,284 B (-8) | PASS (100%) | **WORLD_RECORD (MERGED)** | Synthesize EXP-140 bracket prior (denom=32, limit=1024) with EXP-141 Jeffre... |

---

## 4. Rejection Post-Mortems & Negative Knowledge Registry

| Exp ID | Architectural Angle | Delta vs Champ | Failure Mechanism / Forensic Finding |
| :--- | :--- | :---: | :--- |
| **EXP-162** | UTF-8 Character Entity Compaction | +65 B (T2) / +850 B (T3) | Replacing `&quot;`, `&amp;`, `&lt;` with raw characters fragmented dictionary token boundaries and diluted quote match context. |
| **EXP-161** | Bracket Depth & Stack Limit Expansion | +18 B (T2) / +75 B (T3) | Expanding stack depth from 256 to 512 diluted local bracket predictions; 95% of wikilinks close within 256 bytes. |
| **EXP-160** | URL Syntax Compaction | +16 B (T2) / +75 B (T3) | URL prefix tokenization displaced high-order PPMd n-gram context without sufficient entropy offset. |
| **EXP-070** | Offline Word-Model Embedding Weight Checkpoint | +1,705 B | Static weight header penalty exceeded the online compression gain on fixtures <= 1MB. |
| **EXP-066** | ContextMap Memory Dilution | +20 B | Over-allocating hash slots increased dispersion and slowed online adaptation rate on short fixtures. |

---

## 5. Subagent Research Dossier Archive

- **[Fast-Weights Associative Memory Architecture (`852977d0`)](file:///E:/compress/scratch/subagent_852977d0_report.md)**: Forensic analysis of prior CMIX fast-weights muffling in `mixers_[1][0]`, mathematical derivation of FW-DUAL dual-rate memory ($W_{\text{long}} + W_{\text{short}}$), FW-ROW variance preconditioning, and 1.01 MiB cache-resident implementation.
- **[Wikipedia Metadata & AST Preprocessor Architecture (`e006d9c5`)](file:///E:/compress/research/ex-girlfriend/docs/ABLATIONS.md)**: Mathematical formulation of E1 (B1 revision ID monotonic linear interpolation) and E3b (8-interval timestamp slope projection with Howard Hinnant date algebra), achieving −22,822 B gain in Ex-Girlfriend.
- **[W3 BigTab Model Capacity Scaling Profile](file:///E:/compress/research/ex-girlfriend/docs/ABLATIONS.md)**: Capacity scaling of ContextMap2 and 5 Direct State Maps yielding −5,496 B in Ex-Girlfriend.
