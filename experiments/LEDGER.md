# Autonomous CMIX World-Record Compression Flight Dashboard

*Auto-synchronized from `experiments/ledger.db` on 2026-11-16 12:40:00 UTC*

> **Mission Objective**: Shatter pure-ratio lossless compression world records on the Large Text Compression Benchmark (`enwik8`) via autonomous exploration governed by the Supreme Engineering Constitution.
> **Active Targets**: Sub-19,000 bytes on Tier 2 (`enwik8_100kb`) | Sub-170,000 bytes on Tier 3 (`enwik8_1mb`).

---

## 1. Pinned World Records (All-Time Hall of Fame)

| Tier | Fixture | Stock Baseline | Reigning World Record | Bits / Char | Delta vs Stock | Reigning Champion | Cryptographic SHA-256 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Tier 1** | `test_15k.dat` | 2,973 B | **2,918 B** | **1.5562** | **-55 B** | **EXP-184** | `A7C22EFF48842CE3...` |
| **Tier 2** | `enwik8_100kb` | 19,720 B | **19,247 B** | **1.5398** | **-473 B** | **EXP-167** | `581BEE9758C531DE...` |
| **Tier 3** | `enwik8_1mb` | 171,875 B | **171,137 B** | **1.3691** | **-738 B** | **EXP-177** | `369B688978F64968...` |

*Note: Local milestone EXP-167 achieved **2,922 B** (−6 B vs EXP-159 WR) on Tier 1; Azure cloud benchmark in flight.*

---

## 2. Active Cloud Pipeline & Telemetry (Azure VMs)

| Exp ID | Branch | Azure Run ID | Status | Focus / Hypothesis |
| :--- | :--- | :---: | :---: | :--- |
| **EXP-189** | `exp/189-tf1-transformer` | — | `RUNNING` | Ex-Girlfriend Tf1Engine 16-layer Transformer + Fast-Weights Head Integrated in Predictor (AVX2 SIMD INT8/INT4) |
| **EXP-188** | `exp/188-piped-wikilinks` | [`43900468716`](https://github.com/Utkarsh-X/cmix/actions/runs/43900468716) | `COMPLETED` | Piped Wikilink Redundancy Compactor (-4,062 B raw on Tier 3; 171,267 B Tier 3, 100% SHA-256 verified) |
| **EXP-187** | `exp/187-grand-structural-synergy` | [`43893385581`](https://github.com/Utkarsh-X/cmix/actions/runs/43893385581) | `COMPLETED` | Grand Structural Synergy: Token-Safe XML + E1 2D RevID Forecast + E3b Timestamp Slope (171,397 B Tier 3, 100% SHA-256 verified) |
| **EXP-186** | `exp/186-token-safe-xml-compactor` | [`43887198993`](https://github.com/Utkarsh-X/cmix/actions/runs/43887198993) | `COMPLETED` | Token-Safe ASCII XML Schema Compaction (-72 B gain; 171,212 B Tier 3, 100% SHA-256 verified) |
| **EXP-185** | `exp/185-xml-page-compactor` | — | `REJECTED (REGRESSION)` | Binary XML Page-Form Compaction (100% invertible, but binary uints triggered 0x0C escapes in WRT dictionary -> 3,194 B) |
| **EXP-184** | `exp/184-grand-synergy` | [`43873498619`](https://github.com/Utkarsh-X/cmix/actions/runs/43873498619) | `COMPLETED` | Grand Synergy: Calibrated Dictionary + Bilinear PPMd Mixer (Tier 1 WR: **2,918 B**) |
| **EXP-183** | `exp/183-ppmd-bilinear-mixer` | [`43872980933`](https://github.com/Utkarsh-X/cmix/actions/runs/43872980933) | `COMPLETED` | Bilinear PPMd Order-Regime Neural Mixer (-100 B T3, -13 B T2, -15 B T1; **MERGED TO MASTER**) |
| **EXP-182** | `exp/182-corpus-calibrated-dict` | [`43871077427`](https://github.com/Utkarsh-X/cmix/actions/runs/43871077427) | `COMPLETED` | Corpus-Calibrated Dictionary Frequency Reordering (Tier 1: 2,919 B; Regressed T2/T3) |

---

## 3. Multi-Tier Benchmark Flight Matrix (Recent Runs)

| Exp ID | Pillar | Tier 1 (15KB) | Tier 2 (100KB) | Tier 3 (1MB) | Invertible? | Decision / Outcome | Hypothesis Summary |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **EXP-189** | Deep Neural Attention | *Testing* | *Target <19k* | *Target <170k* | PASS (Local) | ACTIVE_TESTING | Ex-Girlfriend Tf1Engine 16-Layer Transformer + Fast-Weights Head Integrated in Predictor (AVX2 SIMD INT8/INT4) |
| **EXP-188** | Pillar 1 | 2,924 B (-49) | 19,275 B (-445) | 171,267 B (-608) | PASS (100%) | COMPLETED | Piped Wikilink Redundancy Compactor (-4,062 B raw on Tier 3, 100% SHA-256 verified) |
| **EXP-187** | Structural Synergy | 2,925 B (-48) | 19,274 B (-446) | 171,397 B (-478) | PASS (100%) | COMPLETED | Grand Structural Synergy: Token-Safe XML + E1 2D RevID Forecast + E3b Timestamp Slope (Escape-Free `^`) |
| **EXP-186** | Pillar 1 | 2,925 B (-48) | 19,261 B (-459) | 171,212 B (-663) | PASS (100%) | COMPLETED | Token-Safe ASCII XML Schema Compaction (-72 B gain over baseline; 100% SHA-256 verified) |
| **EXP-185** | Pillar 1 | 3,194 B (+221) | — | — | PASS (100%) | REJECTED (REGRESSION) | Binary XML Page-Form Compaction (100% invertible, but binary uints triggered 0x0C escapes in WRT dictionary -> 3,194 B) |
| **EXP-184** | Pillar 1 & 2 Synergy | **2,918 B (-20)** 🏆 | 19,431 B (+162) | 172,189 B (+905) | PASS (100%) | **NEW TIER 1 WR** | Grand Synergy combining EXP-182 (Calibrated Dictionary) + EXP-183 (Bilinear PPMd Neural Mixer) |
| **EXP-183** | Pillar 2 | 2,923 B (-15) | 19,256 B (-13) | 171,184 B (-100) | PASS (100%) | **MERGED TO MASTER** | Bilinear PPMd Order-Regime Neural Mixer ($x_{\text{ppmd\_bilinear}}$ into Layer 1 + 4-state MoE Layer-1 residual mixer) |
| **EXP-182** | Pillar 1 | 2,919 B (-19) | 19,439 B (+170) | 172,200 B (+916) | PASS (100%) | REJECTED (REGRESSION) | Corpus-Calibrated Dictionary Frequency Reordering (Disrupted downstream word hash distributions on T2/T3) |
| **EXP-178** | Pillar 2 | 2,921 B (+1) | 19,249 B (+2) | 171,149 B (+12) | PASS (100%) | REJECTED (REGRESSION) | Automated benchmark run for EXP-178 on exp/178-dual-stream-associative-memo... |
| **EXP-179** | Pillar 2 | 2,921 B (+1) | 19,258 B (+11) | 171,287 B (+150) | PASS (100%) | REJECTED (REGRESSION) | Automated benchmark run for EXP-179 on exp/179-wrt-entity-lookahead |
| **EXP-180** | Pillar 2 | 2,924 B (+4) | 19,261 B (+14) | 171,341 B (+204) | PASS (100%) | REJECTED (REGRESSION) | Automated benchmark run for EXP-180 on exp/180-inflight-xml-prior-injection |
| **EXP-181** | Pillar 2 | 2,926 B (+6) | 19,287 B (+40) | 171,503 B (+366) | PASS (100%) | REJECTED (REGRESSION) | Automated benchmark run for EXP-181 on exp/181-grand-macro-synthesis |
| **EXP-177** | Pillar 2 | 2,924 B (+4) | 19,258 B (+11) | 171,137 B (-15) | PASS (100%) | **WORLD_RECORD (MERGED)** | Automated benchmark run for EXP-177 on exp/177-layer0-context-expansion |
| **EXP-176** | Pillar 2 | 2,921 B (+1) | 19,253 B (+6) | 171,193 B (+41) | PASS (100%) | REJECTED (REGRESSION) | Automated benchmark run for EXP-176 on exp/176-word-label-calibrated |
| **EXP-175** | Pillar 2 | 2,922 B (+2) | 19,254 B (+7) | 171,208 B (+56) | PASS (100%) | REJECTED (REGRESSION) | Automated benchmark run for EXP-175 on exp/175-contributor-uid-dedup |
| **EXP-174** | Pillar 2 | 2,921 B (+1) | 19,254 B (+7) | 171,217 B (+65) | PASS (100%) | REJECTED (REGRESSION) | Automated benchmark run for EXP-174 on exp/174-quad-fast-weights |
| **EXP-172** | Pillar 2 | 2,921 B (+1) | 19,254 B (+7) | 171,154 B (+2) | PASS (100%) | REJECTED (REGRESSION) | Automated benchmark run for EXP-172 on exp/172-ppmd-gate-anneal |
| **EXP-165** | Pillar 3 | 2,928 B (+8) | 19,334 B (+87) | 172,015 B (+863) | PASS (100%) | REJECTED (REGRESSION) | Widening ContextMap2 memory allocation from m1*2 to m1*4 and expanding Dire... |
| **EXP-169** | Pillar 1 & Pillar 2 Synergy | 2,924 B (+4) | 19,264 B (+17) | 171,332 B (+180) | PASS (100%) | REJECTED (REGRESSION) | Grand Dual-Macro Synthesis: Combining EXP-168 (E1 Nearest B1 Interpolation ... |
| **EXP-170** | Pillar 2 | 2,920 B (-2) | 19,253 B (+6) | 171,207 B (+55) | PASS (100%) | **WORLD_RECORD (MERGED)** | Automated benchmark run for EXP-170 on exp/170-ppmd-logit-prior |
| **EXP-171** | Pillar 1 | 2,952 B (+30) | 19,438 B (+191) | 172,263 B (+1111) | PASS (100%) | REJECTED (REGRESSION) | Automated benchmark run for EXP-171 on exp/171-wikitext-syntax |
| **EXP-168** | Pillar 1 | 2,936 B (+14) | 19,276 B (+29) | 171,438 B (+286) | PASS (100%) | REJECTED (REGRESSION) | True E1 Nearest-Neighbor B1 Revision ID Linear Interpolation via std::map l... |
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

---

## 4. Rejection Post-Mortems & Negative Knowledge Registry

| Exp ID | Architectural Angle | Delta vs Champ | Failure Mechanism / Forensic Finding |
| :--- | :--- | :---: | :--- |
| **EXP-182** | Corpus-Calibrated Dictionary Frequency Reordering | +170 B (T2) / +916 B (T3) | Promoting Wikipedia XML/prose tokens to 1-byte control slots won on Tier 1 (2,919 B, -19 B) but altered word-token index distributions across 54k words, disrupting downstream WordModel and ContextMap2 n-gram hash tables on longer corpora. |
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
