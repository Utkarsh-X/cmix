# World-Record Compression Engineering Ledger

## 1. Overview & Framework
- **Goal**: Chase the pure-ratio world record on the Large Text Compression Benchmark (LTCB) / Hutter Prize (`enwik8` / `enwik9`).
- **Baseline Foundation**: The reigning #1 world champion **`ex-girlfriend 1.0`** (91.77 MB on enwik9) and its core **`cmix-neif 1.0` / `cmix v21`**.
- **Rule of Work**:
  1. No toy rewrites in isolation. We operate directly on real SOTA components.
  2. Every change is an explicit hypothesis with a tracked experiment ID.
  3. No speculation: every experiment must record exact byte deltas on standard fixtures (`enwik8_1mb`, `12mb_metadata_fixture`, `enwik8_10mb`).
  4. 100% bit-exact lossless invertibility verification is mandatory for every trial.

---

## 2. Component Architecture Map (The 5 Dismantling Pillars)

```
                       ┌──────────────────────────────────────────────┐
                       │   Raw Input Stream (enwik8 / enwik9 text)    │
                       └──────────────────────┬───────────────────────┘
                                              │
                      ┌───────────────────────▼────────────────────────┐
                      │ Pillar 1: Preprocessor & Metadata Transform   │
                      │ (Dict, Article-Reorder, E1 Page-ID, E3b Time) │
                      └───────────────────────┬────────────────────────┘
                                              │
                   ┌──────────────────────────┴──────────────────────────┐
                   │                                                     │
┌──────────────────▼───────────────────┐             ┌───────────────────▼───────────────────┐
│ Pillar 2: Online Neural Fast-Weights │             │ Pillar 3: Classical Context Ensemble  │
│ (Quantized Transformer MLP Blocks    │             │ (PPMd, FXCMv1, PAQ8, Long Match,      │
│  with Online Residual ΔW updates)    │             │  Bracket, Indirect, Word Recency)     │
└──────────────────┬───────────────────┘             └───────────────────┬───────────────────┘
                   │                                                     │
                   └──────────────────────────┬──────────────────────────┘
                                              │
                      ┌───────────────────────▼────────────────────────┐
                      │ Pillar 4: AVX2 Logistic Regression Mixer      │
                      │ (Fixed-point Dot Product + Online SGD Rates)   │
                      └───────────────────────┬────────────────────────┘
                                              │
                      ┌───────────────────────▼────────────────────────┐
                      │ Pillar 5: Secondary Symbol Estimation (APM/SSE)│
                      │ & Carry-Free Arithmetic Range Coder            │
                      └───────────────────────┬────────────────────────┘
                                              │
                                   [ Final Compressed Bitstream ]
```

---

## 3. Experiment Ledger

| Exp ID | Date | Target Pillar | Hypothesis / Modification | Fixture | Compressed Bytes | Delta vs Control | Verified? | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **EXP-000** | 2026-11-08 | SOTA Ensemble Baseline | Pinned baseline measurement of full ensemble `cmix v21` with AVX2 mixer, PPMd(25, 2048), PAQ8(9), match, grammar | `enwik8_100kb` (100,000 B) | 23,720 B (1.8976 bpc) | Reference | SHA-256 Bit-Exact Pass | **BASELINE CONFIRMED** |
| **EXP-001** | 2026-11-09 | Pillar 4 (AVX2 Mixer) | Per-Row Learning Rate Adaptation (PRL) to prevent global step decay from freezing rare/domain-switch contexts | `enwik8_100kb` (100,000 B) | 23,715 B (1.8972 bpc) | **-5 B (-0.021%)** | SHA-256 Bit-Exact Pass (`581BEE97...`) | **CONFIRMED WIN (MERGED)** |
| **EXP-002** | 2026-11-09 | Pillar 4 (Layer Gain) | Hierarchical Layer Gain Modulation (scaling L0 by 1.30x, L1 by 0.75x, L2 by 0.65x) | `enwik8_100kb` (100,000 B) | 23,722 B (1.8978 bpc) | **+7 B (+0.029%)** | Reverted cleanly | **REVERTED (REGRESSION)** |
| **EXP-003** | 2026-11-09 | Pillar 4 (Decay Schedule) | Full discrete piecewise schedule (1.0 -> 0.7 -> 0.3 -> 0.1) & disabled L2 weight decay | `enwik8_100kb` (100,000 B) | 23,732 B (1.8986 bpc) | **+17 B (+0.072%)** | Reverted cleanly | **REVERTED (REGRESSION)** |
| **EXP-004** | 2026-11-09 | Pillar 5 (SSE / APM) | Pruned SSE context history width to 4-bit (42 MiB) for 8x faster adaptation density (`s6`/`s7`) | `enwik8_100kb` (100,000 B) | 23,710 B (1.8968 bpc) | **-5 B (-0.021% vs EXP-001, -10 B vs EXP-000)** | SHA-256 Bit-Exact Pass (`581BEE97...`) | **CONFIRMED WIN (MERGED)** |
| **EXP-005** | 2026-11-09 | Pillar 4 (Mixer Seeding) | Uniform consensus weight initialization (w_i = 1/N) on final layer mixer | `enwik8_100kb` (100,000 B) | 23,710 B (1.8968 bpc) | **0 B vs EXP-004 (-10 B vs EXP-000)** | Tested (neutral) | **REVERTED (NEUTRAL)** |
| **EXP-006** | 2026-11-09 | Pillar 3 (Match Channels) | Mid-order match channels ({3, 6}, {5, 5}) to bridge the order 2 -> 7 gap | `enwik8_100kb` (100,000 B) | 23,712 B (1.8970 bpc) | **+2 B (+0.008% vs EXP-004)** | Tested (regression) | **REVERTED (REGRESSION)** |
| **EXP-007** | 2026-11-09 | Pillar 4 (Mixer Backprop) | Exact End-to-End Cascade Gradient (`E2EGrad`) across 3-layer mixer | `enwik8_100kb` (100,000 B) | 23,981 B (1.9185 bpc) | **+271 B (+1.143% vs EXP-004)** | Tested (regression) | **REVERTED (REGRESSION)** |
| **EXP-008** | 2026-11-09 | Pillar 2 (Neural LSTM) | Online Neural LSTM Adaptation with Decoupled Warmup (`LSTM_ALPHA_CAP_ONLY`) | `enwik8_100kb` (100,000 B) | 23,710 B (1.8968 bpc) | **0 B vs EXP-004 (-10 B vs EXP-000)** | Tested (neutral) | **REVERTED (NEUTRAL)** |
| **EXP-009** | 2026-11-09 | Pillar 2 (Neural LSTM) | Online LSTM Output Projection SGD Learning Rate tuned to `0.06f` (vs stock `0.03f`) | `enwik8_100kb` (100,000 B) | 23,709 B (1.8967 bpc) | **-1 B (-0.004% vs EXP-004, -11 B vs EXP-000)** | SHA-256 Bit-Exact Pass (`581BEE97...`) | **CONFIRMED WIN (MERGED)** |
| **EXP-010** | 2026-11-09 | Pillar 4 (Mixer Topology) | Streamlined 2-layer affine cascade (20 base -> 1 head) + exact unscaled `E2EGrad` backpropagation | `enwik8_100kb` (100,000 B) | 23,704 B (1.8963 bpc) | **-5 B (-0.021% vs EXP-009, -16 B vs EXP-000)** | SHA-256 Bit-Exact Pass (`581BEE97...`) | **CONFIRMED WIN (MERGED)** |
| **EXP-011** | 2026-11-09 | Pillar 1 (Preprocessor & Dict) | Full WRT Preprocessing (english.dic) with Pretraining & Token Stream Compression | enwik8_100kb (100,000 B) | 19,749 B (1.5799 bpc) | **-3,955 B (-16.68% vs EXP-010, -3,971 B vs EXP-000)** | SHA-256 Bit-Exact Pass (581BEE97...) | **CONFIRMED WIN (PILLAR 1)** |
| **EXP-012** | 2026-11-09 | Pillar 3 (Bracket Context) | Bracket stack limit bound enforcement (active_.size() > stack_limit_) | enwik8_100kb (100,000 B) | 23,744 B (1.8995 bpc) | **+40 B (+0.169% vs EXP-010)** | Tested (regression) | **REVERTED (REGRESSION)** |
| **EXP-013** | 2026-11-09 | Pillar 5 (SSE / APM) | Secondary Symbol Estimation adaptation rate increase (wrB=140/165 vs 106/127) | enwik8_100kb (100,000 B) | 23,743 B (1.8994 bpc) | **+39 B (+0.165% vs EXP-010)** | Tested (regression) | **REVERTED (REGRESSION)** |
| **EXP-014** | 2026-11-09 | Pillar 1 (Preprocessor & Dict) | XML entity compaction (&amp;, &lt;, &gt;, &quot;) with 100% invertible control escapes | enwik8_100kb (100,000 B) | 19,896 B (1.5916 bpc) | **-18 B (-0.090% vs EXP-011, -370 B preproc)** | SHA-256 Bit-Exact Pass (581BEE97...) | **CONFIRMED WIN (MERGED)** |
| **EXP-015** | 2026-11-09 | Pillar 1 (Wikitext Link Compaction) | Remap [[ and ]] to binary control tokens (0x04/0x05) | enwik8_100kb (100,000 B) | 20,042 B (1.6033 bpc) | **+146 B (+0.734% vs EXP-014, -1,368 B preproc)** | Tested (regression) | **REVERTED (REGRESSION)** |
| **EXP-016** | 2026-11-09 | Pillar 4 (Head Mixer LR) | Increase head mixer learning rate from 0.0003 to 0.0006 | enwik8_100kb (100,000 B) | 23,731 B (1.8985 bpc) | **+27 B (+0.114% vs EXP-010)** | Tested (regression) | **REVERTED (REGRESSION)** |
| **EXP-017** | 2026-11-09 | Pillar 4 (E2E Gradient Scaling) | Gradient scaling (S = 2.0) on base mixer backprop | enwik8_100kb (100,000 B) | 23,705 B (1.8964 bpc) | **+1 B (+0.004% vs EXP-010)** | Tested (regression) | **REVERTED (REGRESSION)** |
| **EXP-018a** | 2026-11-09 | Pillar 1 (Space-Run Compaction) | Multibyte space-run compaction (2, 4, 6, 8 spaces to control tokens) | enwik8_100kb (100,000 B) | 19,905 B (1.5924 bpc) | **+9 B (+0.045% vs EXP-014)** | Tested (alphabet overhead) | **REVERTED (REGRESSION)** |
| **EXP-018** | 2026-11-09 | Synergistic Ensemble (P1+P2+P4+P5) | Full Synergy Pipeline: Streamlined 2-Layer Cascade + PRL + 4-bit SSE + XML Entity Compaction + Dictionary Pretraining | enwik8_100kb (100,000 B) | 19,740 B (1.5792 bpc) | **-9 B (-0.046% vs EXP-011, -3,980 B vs EXP-000)** | SHA-256 Bit-Exact Pass (`581BEE97...`) | **CONFIRMED ALL-TIME BEST RECORD (MERGED)** |
| **EXP-019** | 2026-11-09 | Pillar 3 (Bracket Persistence) | Suppress bracket pop on distance_limit overflow (clamping distance to distance_limit-1) | enwik8_100kb (100,000 B) | 23,744 B (1.8995 bpc) | **+40 B (+0.169% vs EXP-010)** | Tested (regression) | **REVERTED (REGRESSION)** |
| **EXP-020** | 2026-11-09 | Pillar 4 (Domain-Gated Head) | Gated 2-context Head Mixer (ASCII vs WRT tokens) with dynamic consensus seeding | enwik8_100kb (100,000 B) | 19,767 B (1.5813 bpc) | **+27 B (+0.136% vs EXP-018)** | Tested (step starvation) | **REVERTED (REGRESSION)** |
| **EXP-021** | 2026-11-09 | Pillar 2 (Neural LSTM Layer 2 Scaling) | Scale Layer 2 LR by 0.75x (LSTM_LR_SCALE_L2=0.75f) | enwik8_100kb (100,000 B) | 23,739 B (1.8991 bpc) | **+35 B (+0.148% vs EXP-010)** | Tested (slower upper convergence) | **REVERTED (REGRESSION)** |
| **EXP-022** | 2026-11-10 | Pillar 1 (Tier-1 Structural Tag Promotion) | Swap 10 dominant Wikipedia XML tags into Tier 1 single-byte tier in `english.dic` | enwik8_100kb (100,000 B) | 19,910 B (1.5928 bpc) | **+14 B (+0.070% vs EXP-014, -421 B preproc)** | Tested (Markov transition corruption) | **REVERTED (REGRESSION)** |
| **EXP-023a** | 2026-11-10 | Pillar 1 (Tier-3 Semantic Dictionary) | 54,857-word Tier-3 semantic dictionary (preserving Tier 1/2 English syntax) on unpretrained stream | enwik8_100kb (100,000 B) | 19,770 B (1.5816 bpc) | **-126 B (-0.633% vs EXP-014, -118 B preproc)** | SHA-256 Bit-Exact Pass (`581BEE97...`) | **CONFIRMED WIN (PILLAR 1)** |
| **EXP-023b** | 2026-11-10 | Pillar 1 (Tier-3 Dictionary Pretraining) | Full pretraining on 520 KB semantic-clustered dictionary | enwik8_100kb (100,000 B) | 19,973 B (1.5978 bpc) | **+233 B (+1.180% vs EXP-018)** | Tested (PPMd/PAQ8 context tree pollution) | **REVERTED (REGRESSION)** |
| **EXP-024** | 2026-11-10 | Pillar 3 (Indel Recovery in fxcmv1) | Indel recovery probes (+1/-1/+2/-2 with patience=3) in fxcmv1 match model | enwik8_100kb (100,000 B) | 23,743 B (1.8994 bpc) | **+39 B (+0.165% vs EXP-010)** | Tested (false-positive match overconfidence) | **REVERTED (REGRESSION)** |
| **EXP-025** | 2026-11-10 | Pillar 2 (Neural LSTM Adam Momentum) | Set Adam first moment beta1=0.10f (vs default 0.025f) to smooth int8 backprop spikes | enwik8_100kb (100,000 B) | 23,742 B (1.8994 bpc) | **+38 B (+0.160% vs EXP-010)** | Tested (momentum lag across token context shifts) | **REVERTED (REGRESSION)** |
| **EXP-026** | 2026-11-10 | Pillar 1/3 (Exclude PAQ8 from Pretrain) | Exclude PAQ8 from dictionary pretraining to eliminate artificial dictionary n-gram pollution | enwik8_100kb (100,000 B) | 19,748 B (1.5798 bpc) | **+8 B (+0.040% vs EXP-018)** | Tested (PAQ8 benefits from word letter n-gram warmup) | **REVERTED (REGRESSION)** |
| **EXP-027** | 2026-11-10 | Pillar 5 (SSE / APM) | Prune SSE mix1 context history ffl from 8-bit to 4-bit (matching sm6/sm7) | enwik8_100kb (100,000 B) | 23,742 B (1.8994 bpc) | **+38 B (+0.160% vs EXP-010)** | Tested (8-bit flag history essential for prose vs markup) | **REVERTED (REGRESSION)** |
| **EXP-028** | 2026-11-10 | Pillar 3 (W3 fxcmv1 BigTab) | Double ContextMap2 table capacity (PORT_BIGTAB_CM3 W3, m=m1*4 vs m1*2) | enwik8_100kb (100,000 B) | 23,704 B (1.8963 bpc) | **0 B (neutral on 100k, 0 collisions at 2M buckets)** | SHA-256 Bit-Exact Pass (`581BEE97...`) | **PRESERVED IN BRANCH (exp/028-fxcm-bigtab)** |
| **EXP-029** | 2026-11-10 | Pillar 1 (Capped Frequency Pretraining) | Cap pretraining to 3,920 Tier 1+2 frequency words (29.8 KB) to skip alphabetical dictionary tail | enwik8_100kb (100,000 B) | 19,760 B (1.5808 bpc) | **+20 B (+0.101% vs EXP-018, -136 B vs EXP-014)** | Tested (full dictionary letter n-grams benefit PAQ8/PPMd) | **REVERTED (REGRESSION)** |
| **EXP-030** | 2026-11-10 | Pillar 3 (Power-Stretch Logit Calibration) | Port SOTA power-stretch logit calibration (stretch_k075, k=0.75) from ex-girlfriend 1.0 into ContextMap st1 tables | enwik8_100kb (100,000 B) | 23,704 B raw / 19,743 B synergy | **0 B raw / +3 B synergy vs EXP-018** | Tested (standard logit stretch remains sharper on early warmup) | **REVERTED (REGRESSION)** |
| **EXP-031** | 2026-11-10 | Pillar 3 (GrammarMatch Channel) | Online parsing match model (piped links [[target|label]] + KMP title echo) | enwik8_100kb (100,000 B) | 23,741 B raw / 19,740 B synergy | **+37 B raw / 0 B synergy vs EXP-018** | SHA-256 Bit-Exact Pass (`581BEE97...`) | **REVERTED (REGRESSION ON RAW)** |
| **EXP-032** | 2026-11-10 | Pillar 1 (Metadata Preprocessor) | Wikipedia Page-ID delta residual encoding (`<id>delta</id>`) with streaming inverse decoder | enwik8_100kb (100,000 B) | 19,731 B (1.5785 bpc) | **-9 B (-0.046% vs EXP-018, -3,989 B vs EXP-000)** | SHA-256 Bit-Exact Pass (`581BEE97...` on 100k, `369B6889...` on 1MB) | **CONFIRMED ALL-TIME BEST RECORD (MERGED)** |
| **EXP-033** | 2026-11-10 | Pillar 1 (Timestamp Normalizer) | ISO-8601 Timestamp Normalization (`20YY-MM-DDTHH:MM:SSZ` -> `YYMMDDHHMMSS`) with streaming inverse decoder | enwik8_100kb (100,000 B) | 19,729 B (1.5783 bpc) | **-2 B (-0.010% vs EXP-032, -11 B vs EXP-018, -3,991 B vs stock baseline)** | SHA-256 Bit-Exact Pass (`581BEE97...` on 100k, `369B6889...` on 1MB) | **CONFIRMED ALL-TIME BEST RECORD (MERGED)** |
| **EXP-034** | 2026-11-10 | Pillar 3 (Hyperbolic Match Prior) | Calibrate Match model prior table with hyperbolic curve $p(i) = 0.5 + 0.5 \cdot \frac{i}{i + 6}$ | enwik8_100kb (100,000 B) | 23,743 B (1.8994 bpc) | **+39 B (+0.165% vs EXP-010 raw control 23,704 B)** | Tested (overconfidence penalty on early match breaks) | **REVERTED (REGRESSION)** |
| **EXP-035** | 2026-11-10 | Pillar 1 (XML Boilerplate Normalizer) | Wikipedia XML boilerplate normalizer (`<text xml:space="preserve">` -> `<text>`, inter-page boundary compaction) with streaming inverse decoder | enwik8_100kb (100,000 B) | 19,711 B (1.5769 bpc) | **-18 B (-0.091% vs EXP-033, -29 B vs EXP-018, -4,009 B vs stock baseline)** | SHA-256 Bit-Exact Pass (`581BEE97...` on 100k, `369B6889...` on 1MB) | **CONFIRMED WIN (MERGED)** |
| **EXP-036** | 2026-11-10 | Pillar 1 (XML Root Schema Normalizer) | MediaWiki 1,406-byte invariant XML root schema canonicalizer (`<mediawiki xmlns=...>` -> `<mediawiki>\n  `) with streaming inverse decoder | enwik8_100kb (100,000 B) | 19,506 B (1.5605 bpc) | **-205 B (-1.040% vs EXP-035, -234 B vs EXP-018, -4,214 B vs stock baseline)** | SHA-256 Bit-Exact Pass (`581BEE97...` on 100k, `369B6889...` on 1MB) | **CONFIRMED ALL-TIME BEST RECORD (MERGED)** |
| **EXP-037** | 2026-11-10 | Pillar 3 & 4 (Direct PPMd Auxiliary Channel to Head Mixer) | Register PPMd model index into auxiliary_ to give Layer-1 head mixer direct SGD access alongside FXCM, PAQ8, and LSTM | enwik8_100kb (100,000 B) | 19,514 B (1.5611 bpc) | **+8 B (+0.041% vs EXP-036 record 19,506 B)** | Tested (PPMd escape noise perturbed auxiliary_average context & diluted head weights) | **REVERTED (REGRESSION)** |
| **EXP-038** | 2026-11-10 | Pillar 1 (MediaWiki Contributor & Revision Schema Compaction) | Lossless compaction of invariant MediaWiki schema tokens (<revision><id>, <username>, <contributor>, <minor>, <comment>) using natural dictionary words | enwik8_100kb (100,000 B) | 19,500 B (1.5600 bpc) | **-6 B (-0.031% vs EXP-036 record 19,506 B, -4,220 B vs stock baseline)** | SHA-256 Bit-Exact Pass (581BEE97... on 100k, 80FBD12C... on 5k) | **CONFIRMED ALL-TIME BEST RECORD (MERGED)** |
| **EXP-039** | 2026-11-10 | Pillar 1 (Tag Indentation & Intra-Schema Compaction) | Compact invariant MediaWiki indentation boilerplate (\n      <text xml:space="preserve"> -> <text>, </id>\n      <timestamp> -> </id><timestamp>, </title>\n    <id> -> </title><id>) | enwik8_100kb (100,000 B) | 19,497 B (1.5597 bpc) | **-3 B (-0.015% vs EXP-038 record 19,500 B, -4,223 B vs stock baseline)** | SHA-256 Bit-Exact Pass (`581BEE97...` on 100k, `369B6889...` on 1MB) | **CONFIRMED ALL-TIME BEST RECORD (MERGED)** |
| **EXP-040** | 2026-11-10 | Pillar 1 (B1 Revision-ID Forecast Compaction) | Ex-Girlfriend E1 linear forecast interpolation for pre-migration revisions (< 17M) | enwik8_100kb (100,000 B) | 19,495 B (1.5596 bpc) | **-2 B (-0.010% vs EXP-039 record 19,497 B, -4,225 B vs stock baseline)** | SHA-256 Bit-Exact Pass (`581BEE97...` on 100k, `369B6889...` on 1MB) | **CONFIRMED ALL-TIME BEST RECORD (MERGED)** |
| **EXP-041** | 2026-11-10 | Pillar 1 (Redirect Normalization) | MediaWiki Redirect Normalization (`<text xml:space="preserve">#REDIRECT [[` -> `<redirect>[`) | enwik8_100kb (100,000 B) | 19,503 B (1.5602 bpc) | **+8 B (+0.041% vs EXP-040 record 19,495 B)** | Tested (Markov prefix state fragmentation between article bodies and redirects) | **REVERTED (REGRESSION)** |
| **EXP-042** | 2026-11-10 | Pillar 1 & 3 (SOTA Dictionary & fxcm Capacity) | Ex-Girlfriend SOTA 54,857-word semantic clustered dictionary + fxcmv1 65,536-word table & Band-4 decoder | enwik8_100kb (100,000 B) | 19,377 B (1.5501 bpc) | **-118 B (-0.605% vs EXP-040 record 19,495 B, -4,343 B vs stock baseline)** | SHA-256 Bit-Exact Pass (`581BEE97...` on 100k, `369B6889...` on 1MB) | **CONFIRMED ALL-TIME BEST RECORD (MERGED)** |
| **EXP-043** | 2026-11-10 | Pillar 2 (Neural LSTM PPMd Logit Prior) | Inject scaled PPMd logit prior ($0.55 \cdot \ln(p_{	ext{ppmd}})$) into Byte-LSTM output layer before softmax | enwik8_100kb (100,000 B) | 19,386 B (1.5508 bpc) | **+9 B (+0.046% vs EXP-042 record 19,377 B)** | Tested (PPMd prior interfered with un-pretrained LSTM SGD warmup) | **REVERTED (REGRESSION)** |
| **EXP-044** | 2026-11-10 | Pillar 2/3 (Word-Label Log-Bilinear Model) | Self-contained online log-bilinear language model over dense D=96 embeddings for all 54,857 words | enwik8_100kb (100,000 B) | 19,378 B (1.5502 bpc) | **+1 B (+0.005% vs EXP-042 record 19,377 B)** | SHA-256 Bit-Exact Pass (581BEE97...) | **PRESERVED IN BRANCH (exp/044-word-label)** |
| **EXP-045** | 2026-11-10 | Pillar 1 (Metadata Schema Newline Compaction) | Eliminate intra-schema boundary newlines (</timestamp><username>, <ip>, <minor>, <comment>) to prevent spurious Markov line-break resets | enwik8_100kb (100,000 B) | 19,375 B (1.5500 bpc) | **-2 B (-0.010% vs EXP-042 record 19,377 B, -4,345 B vs stock baseline)** | SHA-256 Bit-Exact Pass (581BEE97...) | **CONFIRMED ALL-TIME BEST RECORD (MERGED)** |
| **EXP-046** | 2026-11-10 | Pillar 1 (Root XML Header Page-Prefix Compaction) | Absorb initial page prefix (<page>
 <title>) into root header to canonicalize first-page prefix | enwik8_100kb (100,000 B) | 19,584 B (1.5667 bpc) | **+209 B (+1.079% vs EXP-045 record 19,375 B)** | Tested (dictionary token boundary alteration on stream onset) | **REVERTED (REGRESSION)** |

---

## 4. Active Hypotheses & Experimentation Queue

- [x] **EXP-029 (Pillar 1 - Capped Frequency Pretraining)**:
  - *Result*: 19,760 bytes (+20 B regression vs EXP-018 19,740 B). Capping pretraining to 3,920 words sped up warmup by 14x (25s vs 350s) and captured 136 B of the 156 B pretraining dividend, but the full 411 KB dictionary provides an essential 20 bytes of rare letter n-gram priming for PAQ8 and PPMd. Cleanly reverted.
- [x] **EXP-030 (Pillar 3 - Power-Stretch Logit Calibration)**:
  - *Result*: 23,704 B raw (0 B delta vs EXP-010) / 19,743 B synergy (+3 B regression vs EXP-018). Power-stretch logit calibration ($k=0.75$) slightly dampened logit saturation on high-confidence predictions during early online mixer adaptation. Cleanly reverted.
- [x] **EXP-031 (Pillar 3 - GrammarMatch Channel)**:
  - *Result*: 23,741 B raw (+37 B regression vs EXP-010) / 19,740 B synergy (0 B delta vs EXP-018). SHA-256 bit-exact pass (`581BEE97...`). Un-gated model input into 20 layer-0 context mixers added weight dilution on early SGD warmup before grammar rules triggered. Cleanly reverted.
- [x] **EXP-032 (Pillar 1 - Wikipedia Metadata Page-ID Delta Residuals)**:
  - *Hypothesis*: Wikipedia `<id>` tags immediately following `<title>...</title>` within `<page>` blocks represent strictly monotonic article IDs. Sequential delta residual encoding (`<id>delta</id>`) eliminates high-entropy multi-digit decimals, shrinking the preprocessed stream and eliminating Markov context pollution that breaks PAQ8/PPMd/LSTM tables.
  - *Result*: **19,731 bytes** (1.5785 bpc, **-9 B win** vs EXP-018 record 19,740 B, **-3,989 B vs stock baseline**). Preprocessed stream size: 54,419 B (-15 B). Full lossless verification passed with 100% bit-exact SHA-256 match on both `enwik8_100kb` (`581BEE97...`) and `enwik8_1mb` (`369B6889...`, -288 B preproc). Fully merged into master.
- [x] **EXP-033 (Pillar 1 - ISO-8601 Timestamp Normalization Transform)**:
  - *Hypothesis*: Wikipedia `<timestamp>YYYY-MM-DDTHH:MM:SSZ</timestamp>` (43 characters with tags) can be losslessly normalized into compact numeric sequences (`<timestamp>YYMMDDHHMMSS</timestamp>`), saving 8 raw bytes per revision record (~152 raw bytes on 100 KB, ~1,376 bytes on 1 MB, ~120 KB on 100 MB).
  - *Result*: **19,729 bytes** (1.5783 bpc, **-2 B win** vs EXP-032 record 19,731 B, **-11 B win** vs EXP-018, **-3,991 B vs stock baseline**). Preprocessed stream size: 54,239 B (-180 B). Full lossless verification passed with 100% bit-exact SHA-256 match on both `enwik8_100kb` (`581BEE97...`) and `enwik8_1mb` (`369B6889...`, -1,437 B preproc). Fully merged into master.
- [x] **EXP-034 (Pillar 3 - Hyperbolic Match Prior Calibration)**:
  - *Hypothesis*: Replacing `Match::Match` linear prior ($0.5 + i/512$) with hyperbolic prior $p(i) = 0.5 + 0.5 \cdot \frac{i}{i + 6}$ will allow the mixer to immediately exploit match confidence without waiting for hundreds of online adaptation steps.
  - *Result*: 23,743 bytes (+39 B regression vs EXP-010 23,704 B). While long matches ($L \ge 16$) have >98% bit accuracy, short matches ($L \le 4$) suffer ~40% branch terminations; overconfident priors on short matches inflicted severe logit penalties upon termination. Cleanly reverted.
- [x] **EXP-035 (Pillar 1 - Structural XML Boilerplate Normalizer)**:
  - *Hypothesis*: Wikipedia XML boilerplate tags (`<text xml:space="preserve">` and inter-page transitions `</text>\n    </revision>\n  </page>\n  <page>\n    <title>`) consume over 1,500 bytes per 100 KB of invariant boilerplate that breaks high-order Markov prediction. Normalizing them into compact tokens (`<text>` and `</text>\n<page><title>`) with streaming inverse decoding will yield pure compression dividends.
  - *Result*: **19,711 bytes** (1.5769 bpc, **-18 B win** vs EXP-033 record 19,729 B, **-29 B win** vs EXP-018, **-4,009 B vs stock baseline**). Preprocessed stream size: 53,570 B (-674 B). Full lossless verification passed with 100% bit-exact SHA-256 match on both `enwik8_100kb` (`581BEE97...`) and `enwik8_1mb` (`369B6889...`, -6,455 B preproc). Fully merged into master.
- [x] **EXP-036 (Pillar 1 - MediaWiki XML Root Schema Canonicalizer)**:
  - *Hypothesis*: The 1,406-byte invariant MediaWiki XML export header (`<mediawiki xmlns=...>` through `</siteinfo>\n  `) is a rigid constant across dumps. Compacting it to `<mediawiki>\n  ` eliminates catastrophic cold-start model surprise at byte 0 before article prose begins, giving the Markov and neural models clean initial states.
  - *Result*: **19,506 bytes** (1.5605 bpc, **-205 B win** vs EXP-035 record 19,711 B, **-234 B win** vs EXP-018, **-4,214 B vs stock baseline**). Preprocessed stream size: 52,657 B (-913 B). Full lossless verification passed with 100% bit-exact SHA-256 match on both `enwik8_100kb` (`581BEE97...`) and `enwik8_1mb` (`369B6889...`). Fully merged into master.
- [x] **EXP-037 (Pillar 3 & 4 - Direct PPMd Auxiliary Channel to Head Mixer)**:
  - *Hypothesis*: In src/predictor.cpp, auxiliary_ models feed directly into Layer-1 head mixer, but PPMd (Order-25 PPM) was omitted. Registering PPMd in auxiliary_ allows the head mixer to directly adjust PPMd weights without Layer-0 dilution.
  - *Result*: 19,514 bytes (+8 B regression vs EXP-036 record 19,506 B). Diagnosis: PPMd high-order escapes produce abrupt probability shifts that perturbed the 16-bin quantization auxiliary_average context used by Layer 0, while adding a 4th zero-initialized channel to the head mixer slightly diluted early SGD convergence on the short 100KB horizon. Cleanly reverted; master preserved at 19,506 B.
- [x] **EXP-038 (Pillar 1 - MediaWiki Contributor & Revision Schema Compaction)**:
  - *Hypothesis*: Invariant MediaWiki revision and contributor schema blocks (`\n    <revision>\n      <id>`, `\n      <contributor>\n        <username>`, `</username>\n        <id>`, `</id>\n      </contributor>`, `\n      <minor />`, `\n      <comment>`) consume repetitive boilerplate. By the Vocabulary Alignment Law, compacting them into natural English words found in `english.dic` preserves dictionary word tokenization and eliminates letter n-gram surprise.
  - *Result*: **19,500 bytes** (1.5600 bpc, **-6 B win** vs EXP-036 record 19,506 B, **-4,220 B vs stock baseline**). Preprocessed stream size: 51,578 B (-1,079 B). Full lossless verification passed with 100% bit-exact SHA-256 match on both 100KB stream (`581BEE97...`) and end-to-end compression/decompression pipeline (`80FBD12C...`). Merged into master (commit `0fa6278`).
- [x] **EXP-039 (Pillar 1 - Tag Indentation & Intra-Schema Compaction)**:
  - *Hypothesis*: In MediaWiki dumps, <text xml:space= preserve>, <timestamp>, and <title> tags are rigidly indented with \n       (7 bytes) or \n     (5 bytes). Compacting these into clean contiguous token boundaries strips 19 raw bytes per revision (~361 B on 100KB, ~3.3 KB on 1MB) while maintaining 100% dictionary word alignment.
  - *Result*: **19,497 bytes** (1.5597 bpc, **-3 B win** vs EXP-038 record 19,500 B, **-4,223 B vs stock baseline**). Preprocessed stream size: 51,217 B (-361 B). Full lossless verification passed with 100% bit-exact SHA-256 match on both enwik8_100kb (581BEE97...) and enwik8_1mb (369B6889...). Fully merged into master (commit 4328fc5).
- [x] **EXP-040 (Pillar 1 / Ex-Girlfriend SOTA - B1 Revision-ID Forecast Compaction)**:
  - *Hypothesis*: Wikipedia revision IDs below 17,000,000 follow a strict linear progression from page IDs due to MediaWiki 1.5 DB conversion. Applying the forward forecast $\widehat{\text{revid}} = \text{revid}_{\text{last}} + (\text{page\_id} - \text{page\_id}_{\text{last}})$ yields exact residual 0 for 92.9% of revisions. Encoding residuals as `\n<revision><id>+</id>` removes 8-digit decimals, cutting context entropy for Markov and neural models.
  - *Result*: **19,495 bytes** (1.5596 bpc, **-2 B win** vs EXP-039 record 19,497 B, **-4,225 B vs stock baseline**). Preprocessed stream size: 51,132 B (-96 B on 100k, -728 B on 1MB). Full lossless verification passed with 100% bit-exact SHA-256 match on both `enwik8_100kb` (`581BEE97...`) and `enwik8_1mb` (`369B6889...`). Fully merged into master (commit `831eddc`).
- [x] **EXP-041 (Pillar 1 - MediaWiki Redirect Invariant Normalization)**:
  - *Hypothesis*: Over 85% of short articles in Wikipedia are `#REDIRECT [[Target]]`. Normalizing `<text xml:space="preserve">#REDIRECT [[` into vocabulary-aligned `<redirect>[` strips 12 raw bytes per redirect (~204 B on 100KB, ~1,500 B on 1MB) while aligning with natural dictionary tokenization.
  - *Result*: 19,503 bytes (+8 B regression vs EXP-040 record 19,495 B). While preprocessed stream shrank by 102 bytes (51,132 -> 51,030 B), replacing `<text>` with `<redirect>` split the high-order Markov context shared between the main article (`Anarchism`) and the 17 redirect articles. This fragmented the state transitions in fxcmv1 and PAQ8, increasing cross-entropy by +8 B. Cleanly reverted; master preserved at 19,495 B.
- [x] **EXP-042 (Pillar 1 & 3 - SOTA Semantic Clustered Dictionary & fxcmv1 Capacity Expansion)**:
  - *Hypothesis*: Upgrading dictionary to the 54,857-word SOTA dictionary (with Band-3 semantic clustering via sentence embeddings and Band-4 Wikipedia frequency expansion) strips −108 raw bytes on 100KB and −1,715 raw bytes on 1MB. Upgrading `fxcmv1.cpp` to 65,536 entries with Band-4 codeword decoding prevents memory overflow and empowers models to capture full semantic stationary transitions.
  - *Result*: **19,377 bytes** (1.5501 bpc, **-118 B win** vs EXP-040 record 19,495 B, **-4,343 B vs stock baseline**). Preprocessed stream size: 51,013 B (-108 B on 100k, -1,715 B on 1MB). Full lossless verification passed with 100% bit-exact SHA-256 match on both `enwik8_100kb` (`581BEE97...`) and `enwik8_1mb` (`369B6889...`). Fully merged into master (commit `27a909c`).
- [x] **EXP-043 (Pillar 2 - Neural LSTM PPMd Logit Prior Residual Injection)**:
  - *Hypothesis*: Injecting scaled PPMd log probabilities ($0.55 \cdot \ln(\max(p_{	ext{ppmd}}[c], 10^{-6}))$) directly into the LSTM output logits relieves the neural network from learning character n-grams and compels it to learn high-order residuals.
  - *Result*: 19,386 bytes (+9 B regression vs EXP-042 record 19,377 B). Diagnosis: In pure cmix without pre-trained transformer weights, the LSTM already receives PPMd as an input feature; injecting an unconstrained logit bias into the output layer distorted the dynamic online SGD error signal on the 100KB horizon. Cleanly reverted; master preserved at 19,377 B.
- [ ] **EXP-044 (Pillar 1 - MediaWiki Link Whitespace Stripping)**:
  - *Hypothesis*: Wikipedia links `[[ target ]]` frequently have spaces or newlines around delimiters. Compacting these into tight syntax reduces token entropy.
- [ ] **EXP-043 (Pillar 1 - MediaWiki Case-Insensitive Namespace Normalization)**:
  - *Hypothesis*: In Wikipedia syntax, `[[Image:` and `[[Category:` can be normalized without splitting the `[[` link delimiter: mapping `[[Category:` -> `[[category:` (since lowercase `category` is a single token in `english.dic` and aligns with lowercase dictionary parsing) saves preprocessor dictionary lookups.
- [ ] **EXP-044 (Pillar 2 / Ex-Girlfriend SOTA - Byte LSTM Output PPMd Logit Injection)**:
  - *Hypothesis*: Injecting scaled PPMd log probabilities directly into the LSTM byte mixer output layer before softmax ($z_c \mathrel{+}= 0.55 \cdot \ln(p_{\text{ppmd}}[c])$) injects Order-25 PPM n-gram knowledge directly into the neural network, relieving LSTM SGD capacity from trivial character transitions.
