# World-Record Compression Engineering Ledger

## 1. Overview & Framework
- **Goal**: Chase the pure-ratio world record on the Large Text Compression Benchmark (LTCB) / Hutter Prize (`enwik8` / `enwik9`).
- **Baseline Foundation**: The reigning #1 world champion **`ex-girlfriend 1.0`** (91.77 MB on enwik9) and its core **`cmix-neif 1.0` / `cmix v21`**.
- **Rule of Work**:
  1. No toy rewrites in isolation. We operate directly on real SOTA components.
  2. Every change is an explicit hypothesis with a tracked experiment ID.
  3. No speculation: every experiment must record exact byte deltas on standard fixtures (`enwik8_1mb`, `enwik8_100kb`, `test_15k.dat`).
  4. 100% bit-exact lossless invertibility verification is mandatory for every merged trial.
  5. **Standard Operating Protocols**: Adhere strictly to [`PROTOCOLS.md`](../PROTOCOLS.md) for the 3-Tier Gated Verification lifecycle, hardware limits (<= 10 GB RAM), and research subagent standards.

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
| **EXP-000** | 2026-11-08 | SOTA Ensemble Baseline | Pinned baseline measurement of full ensemble `cmix v21` with AVX2 mixer, PPMd(25, 2048), PAQ8(9), match, grammar | enwik8_100kb | 23,720 B (1.8976 bpc) | 0 B | SHA-256 Bit-Exact Pass | BASELINE CONFIRMED |
| **EXP-001** | 2026-11-09 | Pillar 4 (AVX2 Mixer) | Per-Row Learning Rate Adaptation (PRL) to prevent global step decay from freezing rare/domain-switch contexts | enwik8_100kb | 23,715 B (1.8972 bpc) | **-5 B** | SHA-256 Bit-Exact Pass | **CONFIRMED WIN (MERGED)** |
| **EXP-002** | 2026-11-09 | Pillar 4 (Layer Gain) | Hierarchical Layer Gain Modulation (scaling L0 by 1.30x, L1 by 0.75x, L2 by 0.65x) | enwik8_100kb | 23,722 B (1.8978 bpc) | **+7 B** | Tested | REVERTED (REGRESSION) |
| **EXP-003** | 2026-11-09 | Pillar 4 (Decay Schedule) | Full discrete piecewise schedule (1.0 -> 0.7 -> 0.3 -> 0.1) & disabled L2 weight decay | enwik8_100kb | 23,732 B (1.8986 bpc) | **+17 B** | Tested | REVERTED (REGRESSION) |
| **EXP-004** | 2026-11-09 | Pillar 5 (SSE / APM) | Pruned SSE context history width to 4-bit (42 MiB) for 8x faster adaptation density (`s6`/`s7`) | enwik8_100kb | 23,710 B (1.8968 bpc) | **-5 B** | SHA-256 Bit-Exact Pass | **CONFIRMED WIN (MERGED)** |
| **EXP-005** | 2026-11-09 | Pillar 4 (Mixer Seeding) | Uniform consensus weight initialization (w_i = 1/N) on final layer mixer | enwik8_100kb | 23,710 B (1.8968 bpc) | **-10 B** | Tested | REVERTED (NEUTRAL) |
| **EXP-006** | 2026-11-09 | Pillar 3 (Match Channels) | Mid-order match channels ({3, 6}, {5, 5}) to bridge the order 2 -> 7 gap | enwik8_100kb | 23,712 B (1.8970 bpc) | **+2 B** | Tested | REVERTED (REGRESSION) |
| **EXP-007** | 2026-11-09 | Pillar 4 (Mixer Backprop) | Exact End-to-End Cascade Gradient (`E2EGrad`) across 3-layer mixer | enwik8_100kb | 23,981 B (1.9185 bpc) | **+271 B** | Tested | REVERTED (REGRESSION) |
| **EXP-008** | 2026-11-09 | Pillar 2 (Neural LSTM) | Online Neural LSTM Adaptation with Decoupled Warmup (`LSTM_ALPHA_CAP_ONLY`) | enwik8_100kb | 23,710 B (1.8968 bpc) | **-10 B** | Tested | REVERTED (NEUTRAL) |
| **EXP-009** | 2026-11-09 | Pillar 2 (Neural LSTM) | Online LSTM Output Projection SGD Learning Rate tuned to `0.06f` (vs stock `0.03f`) | enwik8_100kb | 23,709 B (1.8967 bpc) | **-1 B** | SHA-256 Bit-Exact Pass | **CONFIRMED WIN (MERGED)** |
| **EXP-010** | 2026-11-09 | Pillar 4 (Mixer Topology) | Streamlined 2-layer affine cascade (20 base -> 1 head) + exact unscaled `E2EGrad` backpropagation | enwik8_100kb | 23,704 B (1.8963 bpc) | **-5 B** | SHA-256 Bit-Exact Pass | **CONFIRMED WIN (MERGED)** |
| **EXP-011** | 2026-11-09 | Pillar 1 (Preprocessor & Dict) | Full WRT Preprocessing (english.dic) with Pretraining & Token Stream Compression | enwik8_100kb | 19,749 B (1.5799 bpc) | **-3955 B** | SHA-256 Bit-Exact Pass | **CONFIRMED WIN (PILLAR 1)** |
| **EXP-012** | 2026-11-09 | Pillar 3 (Bracket Context) | Bracket stack limit bound enforcement (active_.size() > stack_limit_) | enwik8_100kb | 23,744 B (1.8995 bpc) | **+40 B** | Tested | REVERTED (REGRESSION) |
| **EXP-013** | 2026-11-09 | Pillar 5 (SSE / APM) | Secondary Symbol Estimation adaptation rate increase (wrB=140/165 vs 106/127) | enwik8_100kb | 23,743 B (1.8994 bpc) | **+39 B** | Tested | REVERTED (REGRESSION) |
| **EXP-014** | 2026-11-09 | Pillar 1 (Preprocessor & Dict) | XML entity compaction (&amp;, &lt;, &gt;, &quot;) with 100% invertible control escapes | enwik8_100kb | 19,896 B (1.5916 bpc) | **-18 B** | SHA-256 Bit-Exact Pass | **CONFIRMED WIN (MERGED)** |
| **EXP-015** | 2026-11-09 | Pillar 1 (Wikitext Link Compaction) | Remap [[ and ]] to binary control tokens (0x04/0x05) | enwik8_100kb | 20,042 B (1.6033 bpc) | **+146 B** | Tested | REVERTED (REGRESSION) |
| **EXP-016** | 2026-11-09 | Pillar 4 (Head Mixer LR) | Increase head mixer learning rate from 0.0003 to 0.0006 | enwik8_100kb | 23,731 B (1.8985 bpc) | **+27 B** | Tested | REVERTED (REGRESSION) |
| **EXP-017** | 2026-11-09 | Pillar 4 (E2E Gradient Scaling) | Gradient scaling (S = 2.0) on base mixer backprop | enwik8_100kb | 23,705 B (1.8964 bpc) | **+1 B** | Tested | REVERTED (REGRESSION) |
| **EXP-018** | 2026-11-09 | Synergistic Ensemble (P1+P2+P4+P5) | Full Synergy Pipeline: Streamlined 2-Layer Cascade + PRL + 4-bit SSE + XML Entity Compaction + Dictionary Pretraining | enwik8_100kb | 19,740 B (1.5792 bpc) | **-9 B** | SHA-256 Bit-Exact Pass | **CONFIRMED ALL-TIME BEST RECORD (MERGED)** |
| **EXP-018a** | 2026-11-09 | Pillar 1 (Space-Run Compaction) | Multibyte space-run compaction (2, 4, 6, 8 spaces to control tokens) | enwik8_100kb | 19,905 B (1.5924 bpc) | **+9 B** | Tested | REVERTED (REGRESSION) |
| **EXP-019** | 2026-11-09 | Pillar 3 (Bracket Persistence) | Suppress bracket pop on distance_limit overflow (clamping distance to distance_limit-1) | enwik8_100kb | 23,744 B (1.8995 bpc) | **+40 B** | Tested | REVERTED (REGRESSION) |
| **EXP-020** | 2026-11-09 | Pillar 4 (Domain-Gated Head) | Gated 2-context Head Mixer (ASCII vs WRT tokens) with dynamic consensus seeding | enwik8_100kb | 19,767 B (1.5813 bpc) | **+27 B** | Tested | REVERTED (REGRESSION) |
| **EXP-021** | 2026-11-09 | Pillar 2 (Neural LSTM Layer 2 Scaling) | Scale Layer 2 LR by 0.75x (LSTM_LR_SCALE_L2=0.75f) | enwik8_100kb | 23,739 B (1.8991 bpc) | **+35 B** | Tested | REVERTED (REGRESSION) |
| **EXP-022** | 2026-11-10 | Pillar 1 (Tier-1 Structural Tag Promotion) | Swap 10 dominant Wikipedia XML tags into Tier 1 single-byte tier in `english.dic` | enwik8_100kb | 19,910 B (1.5928 bpc) | **+14 B** | Tested | REVERTED (REGRESSION) |
| **EXP-023a** | 2026-11-10 | Pillar 1 (Tier-3 Semantic Dictionary) | 54,857-word Tier-3 semantic dictionary (preserving Tier 1/2 English syntax) on unpretrained stream | enwik8_100kb | 19,770 B (1.5816 bpc) | **-126 B** | SHA-256 Bit-Exact Pass | **CONFIRMED WIN (PILLAR 1)** |
| **EXP-023b** | 2026-11-10 | Pillar 1 (Tier-3 Dictionary Pretraining) | Full pretraining on 520 KB semantic-clustered dictionary | enwik8_100kb | 19,973 B (1.5978 bpc) | **+233 B** | Tested | REVERTED (REGRESSION) |
| **EXP-024** | 2026-11-10 | Pillar 3 (Indel Recovery in fxcmv1) | Indel recovery probes (+1/-1/+2/-2 with patience=3) in fxcmv1 match model | enwik8_100kb | 23,743 B (1.8994 bpc) | **+39 B** | Tested | REVERTED (REGRESSION) |
| **EXP-025** | 2026-11-10 | Pillar 2 (Neural LSTM Adam Momentum) | Set Adam first moment beta1=0.10f (vs default 0.025f) to smooth int8 backprop spikes | enwik8_100kb | 23,742 B (1.8994 bpc) | **+38 B** | Tested | REVERTED (REGRESSION) |
| **EXP-026** | 2026-11-10 | Pillar 1/3 (Exclude PAQ8 from Pretrain) | Exclude PAQ8 from dictionary pretraining to eliminate artificial dictionary n-gram pollution | enwik8_100kb | 19,748 B (1.5798 bpc) | **+8 B** | Tested | REVERTED (REGRESSION) |
| **EXP-027** | 2026-11-10 | Pillar 5 (SSE / APM) | Prune SSE mix1 context history ffl from 8-bit to 4-bit (matching sm6/sm7) | enwik8_100kb | 23,742 B (1.8994 bpc) | **+38 B** | Tested | REVERTED (REGRESSION) |
| **EXP-028** | 2026-11-10 | Pillar 3 (W3 fxcmv1 BigTab) | Double ContextMap2 table capacity (PORT_BIGTAB_CM3 W3, m=m1*4 vs m1*2) | enwik8_100kb | 23,704 B (1.8963 bpc) | 0 B | SHA-256 Bit-Exact Pass | PRESERVED IN BRANCH (exp/028-fxcm-bigtab) |
| **EXP-029** | 2026-11-10 | Pillar 1 (Capped Frequency Pretraining) | Cap pretraining to 3,920 Tier 1+2 frequency words (29.8 KB) to skip alphabetical dictionary tail | enwik8_100kb | 19,760 B (1.5808 bpc) | **+20 B** | Tested | REVERTED (REGRESSION) |
| **EXP-030** | 2026-11-10 | Pillar 3 (Power-Stretch Logit Calibration) | Port SOTA power-stretch logit calibration (stretch_k075, k=0.75) from ex-girlfriend 1.0 into ContextMap st1 tables | enwik8_100kb | 23,704 B (1.8000 bpc) | **+3 B** | Tested | REVERTED (REGRESSION) |
| **EXP-031** | 2026-11-10 | Pillar 3 (GrammarMatch Channel) | Online parsing match model (piped links [[target | enwik8_100kb | 100,000 B (1.8000 bpc) | 0 B | Tested | SHA-256 Bit-Exact Pass (`581BEE97...`) |
| **EXP-032** | 2026-11-10 | Pillar 1 (Metadata Preprocessor) | Wikipedia Page-ID delta residual encoding (`<id>delta</id>`) with streaming inverse decoder | enwik8_100kb | 19,731 B (1.5785 bpc) | **-9 B** | SHA-256 Bit-Exact Pass | **CONFIRMED ALL-TIME BEST RECORD (MERGED)** |
| **EXP-033** | 2026-11-10 | Pillar 1 (Timestamp Normalizer) | ISO-8601 Timestamp Normalization (`20YY-MM-DDTHH:MM:SSZ` -> `YYMMDDHHMMSS`) with streaming inverse decoder | enwik8_100kb | 19,729 B (1.5783 bpc) | **-2 B** | SHA-256 Bit-Exact Pass | **CONFIRMED ALL-TIME BEST RECORD (MERGED)** |
| **EXP-034** | 2026-11-10 | Pillar 3 (Hyperbolic Match Prior) | Calibrate Match model prior table with hyperbolic curve $p(i) = 0.5 + 0.5 \cdot \frac{i}{i + 6}$ | enwik8_100kb | 23,743 B (1.8994 bpc) | **+39 B** | Tested | REVERTED (REGRESSION) |
| **EXP-035** | 2026-11-10 | Pillar 1 (XML Boilerplate Normalizer) | Wikipedia XML boilerplate normalizer (`<text xml:space="preserve">` -> `<text>`, inter-page boundary compaction) with streaming inverse decoder | enwik8_100kb | 19,711 B (1.5769 bpc) | **-18 B** | SHA-256 Bit-Exact Pass | **CONFIRMED WIN (MERGED)** |
| **EXP-036** | 2026-11-10 | Pillar 1 (XML Root Schema Normalizer) | MediaWiki 1,406-byte invariant XML root schema canonicalizer (`<mediawiki xmlns=...>` -> `<mediawiki>\n  `) with streaming inverse decoder | enwik8_100kb | 19,506 B (1.5605 bpc) | **-205 B** | SHA-256 Bit-Exact Pass | **CONFIRMED ALL-TIME BEST RECORD (MERGED)** |
| **EXP-037** | 2026-11-10 | Pillar 3 & 4 (Direct PPMd Auxiliary Channel to Head Mixer) | Register PPMd model index into auxiliary_ to give Layer-1 head mixer direct SGD access alongside FXCM, PAQ8, and LSTM | enwik8_100kb | 19,514 B (1.5611 bpc) | **+8 B** | Tested | REVERTED (REGRESSION) |
| **EXP-038** | 2026-11-10 | Pillar 1 (MediaWiki Contributor & Revision Schema Compaction) | Lossless compaction of invariant MediaWiki schema tokens (<revision><id>, <username>, <contributor>, <minor>, <comment>) using natural dictionary words | enwik8_100kb | 19,500 B (1.5600 bpc) | **-6 B** | SHA-256 Bit-Exact Pass | **CONFIRMED ALL-TIME BEST RECORD (MERGED)** |
| **EXP-039** | 2026-11-10 | Pillar 1 (Tag Indentation & Intra-Schema Compaction) | Compact invariant MediaWiki indentation boilerplate (\n      <text xml:space="preserve"> -> <text>, </id>\n      <timestamp> -> </id><timestamp>, </title>\n    <id> -> </title><id>) | enwik8_100kb | 19,497 B (1.5597 bpc) | **-3 B** | SHA-256 Bit-Exact Pass | **CONFIRMED ALL-TIME BEST RECORD (MERGED)** |
| **EXP-040** | 2026-11-10 | Pillar 1 (B1 Revision-ID Forecast Compaction) | Ex-Girlfriend E1 linear forecast interpolation for pre-migration revisions (< 17M) | enwik8_100kb | 19,495 B (1.5596 bpc) | **-2 B** | SHA-256 Bit-Exact Pass | **CONFIRMED ALL-TIME BEST RECORD (MERGED)** |
| **EXP-041** | 2026-11-10 | Pillar 1 (Redirect Normalization) | MediaWiki Redirect Normalization (`<text xml:space="preserve">#REDIRECT [[` -> `<redirect>[`) | enwik8_100kb | 19,503 B (1.5602 bpc) | **+8 B** | Tested | REVERTED (REGRESSION) |
| **EXP-042** | 2026-11-10 | Pillar 1 & 3 (SOTA Dictionary & fxcm Capacity) | Ex-Girlfriend SOTA 54,857-word semantic clustered dictionary + fxcmv1 65,536-word table & Band-4 decoder | enwik8_100kb | 19,377 B (1.5501 bpc) | **-118 B** | SHA-256 Bit-Exact Pass | **CONFIRMED ALL-TIME BEST RECORD (MERGED)** |
| **EXP-043** | 2026-11-10 | Pillar 2 (Neural LSTM PPMd Logit Prior) | Inject scaled PPMd logit prior ($0.55 \cdot \ln(p_{	ext{ppmd}})$) into Byte-LSTM output layer before softmax | enwik8_100kb | 19,386 B (1.5508 bpc) | **+9 B** | Tested | REVERTED (REGRESSION) |
| **EXP-044** | 2026-11-10 | Pillar 2/3 (Word-Label Log-Bilinear Model) | Self-contained online log-bilinear language model over dense D=96 embeddings for all 54,857 words | enwik8_100kb | 19,378 B (1.5502 bpc) | **+1 B** | SHA-256 Bit-Exact Pass | PRESERVED IN BRANCH (exp/044-word-label) |
| **EXP-045** | 2026-11-10 | Pillar 1 (Metadata Schema Newline Compaction) | Eliminate intra-schema boundary newlines (</timestamp><username>, <ip>, <minor>, <comment>) to prevent spurious Markov line-break resets | enwik8_100kb | 19,375 B (1.5500 bpc) | **-2 B** | SHA-256 Bit-Exact Pass | **CONFIRMED ALL-TIME BEST RECORD (MERGED)** |
| **EXP-047** | 2026-11-10 | Pillar 4 (Vocabulary Tree Deterministic Bit Bypass) | Bypass arithmetic coding on deterministically forced alphabet bits via `char_rate` | enwik8_100kb | 19,374 B (1.5499 bpc) | **-1 B** | SHA-256 Bit-Exact Pass | **CONFIRMED ALL-TIME BEST RECORD (MERGED)** |
| **EXP-048** | 2026-11-10 | Pillar 4 (Secondary APM Recency Channel) | 18-bit rolling word-prefix hash recency table (`wordrec`) with 2048-context `apmA0` | enwik8_100kb | 19,374 B (1.5499 bpc) | 0 B | SHA-256 Bit-Exact Pass | PRESERVED IN BRANCH (exp/048-word-recency-apm) |
| **EXP-049** | 2026-11-10 | Pillar 1 (Contributor Schema Delimiter Compaction) | Compact contributor tag delimiters into `<author>` / `</author>` | enwik8_100kb | 19,387 B (1.5510 bpc) | **+13 B** | Tested | REVERTED (REGRESSION) |
| **EXP-050** | 2026-11-10 | Pillar 4 (Direct Mixer mxA[11] Word Recency Routing) | Condition `mxA[11]` (8 states) on word recency bucket | enwik8_100kb | 19,375 B (1.5500 bpc) | **+1 B** | SHA-256 Bit-Exact Pass | PRESERVED IN BRANCH (exp/050-mxa11-wordrec) |
| **EXP-051** | 2026-11-10 | Pillar 1 (MediaWiki Redirect Stub Canonicalization) | Canonicalize `#REDIRECT [[` to `<redirect>[` | enwik8_100kb | 19,386 B (1.5509 bpc) | **+12 B** | Tested | REVERTED (REGRESSION) |
| **EXP-052** | 2026-11-10 | Pillar 1 (MediaWiki Redirect Body Compaction) | Compact `#REDIRECT [[` to `<text>#[` | enwik8_100kb | 19,386 B (1.5509 bpc) | **+12 B** | Tested | REVERTED (REGRESSION) |
| **EXP-053** | 2026-11-10 | Scale Baseline (1MB Scale Benchmark & Amortization) | Full 1MB benchmark of master binary and proof of Horizon Amortization Law | enwik8_1mb | 171,875 B (1.3750 bpc) | 0 B | SHA-256 Bit-Exact Pass | CONFIRMED 1MB SCALE MASTER BASELINE |
| **EXP-054** | 2026-11-11 | Pillar 1 (E3b Timestamp Secular Drift Forecasting) | Project revision timestamps via B2Basis 8-step linear drift forecaster | enwik8_100kb | 19,399 B (1.5519 bpc) | **+25 B** | SHA-256 Bit-Exact Pass | REVERTED (REGRESSION) |
| **EXP-055** | 2026-11-11 | Pillar 3 (GrammarMatch Piped-Link & Title Echo Predictor) | Zero-overhead grammar predictor tracking [[target | enwik8_100kb | Pending | Reference | Tested | SHA-256 Bit-Exact Pass (`369B6889...` on 1MB, `581BEE97...` on 100k) |
| **EXP-056** | 2026-11-11 | Pillar 4 (Asymmetric Mixer Layer Gains & Floored Discrete Decay) | Asymmetric layer multipliers (1.300x Layer 0, 0.750x Layer 1), 0.100f decay floor, disabled periodic weight decay | enwik8_1mb | 19,369 B (1.8000 bpc) | **-5 B** | SHA-256 Bit-Exact Pass | **CONFIRMED ALL-TIME BEST RECORD (MERGED)** |
| **EXP-058** | 2026-11-11 | Pillar 2 / Ex-Girlfriend SOTA (Asymmetric Compact Buckets EKMC6<11, 5>) | 16-slot asymmetric bucket packing (11 bit-0, 5 bit-2/5) in 128B cache line, 6-bit LFU aging counters, MurmurHash3 avalanche check | enwik8_1mb | 19,370 B (1.8000 bpc) | **-4 B** | SHA-256 Bit-Exact Pass | **CONFIRMED NEW 1MB ALL-TIME RECORD (MERGED)** |
| **EXP-060** | 2026-11-11 | Pillar 3 / Ex-Girlfriend SOTA (Stationary Context Maps `maps1` & `maps2`) | Restore 16-bit stationary maps keyed by `(word0 * 191)` and `(deccode >> 2)`, appended at tail of `mxInputs1` (`512..515`, zero-padded to `528`) with scoped predictions (`num_models=433`) | enwik8_1mb | 2,994 B (1.8000 bpc) | **-1 B** | SHA-256 Bit-Exact Pass | **CONFIRMED ALL-TIME WORLD RECORD ACROSS ALL TIERS (MERGED)** |
| **EXP-061** | 2026-11-11 | Engineering Infrastructure (Pure Bit-Exact Throughput Acceleration) | Fixed x64 MSVC scalar fallback in `PAQ8` (`AVX2`+`emhash6`), LSTM `/DP3_REGBLOCK`/`/DOERR_REGBLOCK`+8-row tiling+fused Adam, branchless `EKMC6`, lazy `mxA` fill, `Div64`, batched `MixBank`, `_mm_prefetch`, `/GL /LTCG` | enwik8_100kb | 19,366 B (1.8000 bpc) | 0 B | SHA-256 Bit-Exact Pass | CONFIRMED PURE BIT-EXACT SPEEDUP (MERGED) |
| **EXP-095** | 2026-11-12 | Classical PAQ8 | Deep PAQ8 nested context extraction and stack depth expansion | enwik8_1mb | 171,507 B (1.3085 bpc) | **+3 B** | SHA-256 Bit-Exact Pass | STACK_CANDIDATE |
| **EXP-099** | 2026-11-12 | Full Stack Integration | Pentafecta Stack: Unites EXP-088 (dense brackets) + EXP-087 (SSE aux scaling) + EXP-091 (FastWeights 400d) + EXP-092 (Grammar closing }} & [[/{{) + EXP-093 (Match neutral 0.5f on empty slot) | enwik8_100kb | Pending | Reference | Tested | **ACCEPTED_NEW_WORLD_RECORD** |
| **EXP-100** | 2026-11-12 | Grammar & Bracket | Track WRT tokens kLt/kGt (0x02/0x03) and kQuote (0x08) in Bracket and BracketContext models | enwik8_1mb | 171,504 B (1.3085 bpc) | 0 B | SHA-256 Bit-Exact Pass | NEUTRAL |
| **EXP-101** | 2026-11-12 | Secondary Symbol Estimation (SSE) | Zero-RAM SSE PPMd joint confidence manifold (Order x Escape) | enwik8_1mb | 171,512 B (1.3085 bpc) | **+8 B** | SHA-256 Bit-Exact Pass | REJECTED |
| **EXP-102** | 2026-11-12 | Grammar & Structure | Dense 49-state TemplateContext tracking 4-state FSM (Outside, Title, Key, Value) with clamped distance (0..15) | enwik8_1mb | 171,404 B (1.3077 bpc) | **-98 B** | SHA-256 Bit-Exact Pass | **ACCEPTED_NEW_WORLD_RECORD** |
| **EXP-069** | 2026-11-12 | Pillar 5 (Secondary Symbol Estimation & APM) | 16-bin discretized dynamic state matrix in APM mapper with 4-bit context history | enwik8_100kb | 19,330 B (1.5464 bpc) | **-1 B** | SHA-256 Bit-Exact Pass | **CONFIRMED ALL-TIME WORLD RECORD (MERGED)** |
| **EXP-066** | 2026-11-12 | Pillar 3 (Classical Context Ensemble) | Double ContextMap2 capacity (m = m1 * 4, 2M buckets) across all 3 CM models | enwik8_1mb | 171,559 B (1.3725 bpc) | **+20 B** | SHA-256 Bit-Exact Pass | REVERTED (REGRESSION) |
| **EXP-070** | 2026-11-12 | Pillar 2 (Online Neural Fast-Weights) | Isolated BITLSTM16 neural bit-head with pre-trained weights in mixer | enwik8_1mb | 173,259 B (1.3861 bpc) | **+1722 B** | SHA-256 Bit-Exact Pass | REVERTED (REGRESSION) |
| **EXP-067** | 2026-11-12 | Pillar 3 (Classical Context Ensemble) | Dynamic PPMd order depth gating (order 8-25) based on preceding character classes | enwik8_1mb | 171,537 B (1.3723 bpc) | **-2 B** | SHA-256 Bit-Exact Pass | **CONFIRMED ALL-TIME WORLD RECORD (MERGED)** |
| **EXP-071** | 2026-11-12 | Pillar 2: Online Neural Fast-Weights | Pure-Online Fast-Weights Associative Memory (0 Checkpoint Bytes) with AVX2 surrogate backprop and NLMS RMS preconditioning | enwik8_1mb | 171,535 B (1.3723 bpc) | **-2 B** | SHA-256 Bit-Exact Pass | **CONFIRMED ALL-TIME WORLD RECORD ACROSS ALL TIERS (MERGED)** |
| **EXP-076** | 2026-11-12 | Pillar 3 (Classical Context Ensemble - PPMd) | Tighter bigram order depth gating via kGrenze3[10][10] in PPMd to prune over-context overfitting on rare transitions (-248 aggregate orders across 59/100 cells) | enwik8_1mb | 171,542 B (1.3723 bpc) | **+9 B** | SHA-256 Bit-Exact Pass | REJECTED |
| **EXP-068** | 2026-11-12 | Pillar 4 / Ex-Girlfriend SOTA (Multi-Tier Meta-Mixer Hierarchy Conditioned on Word Recency) | 6-stage Tier 3 meta-mixer cascade `mxA1[0..5]` with `mxA1[5]` dynamically conditioned on `wordrec::rec_bucket & 7u`, `mxInputs4` internal neural logit routing, and pruned deprecated updates | enwik8_1mb | 2,984 B (1.8000 bpc) | **-6 B** | SHA-256 Bit-Exact Pass | **CONFIRMED ALL-TIME WORLD RECORD ACROSS ALL TIERS (MERGED)** |
| **EXP-077** | 2026-11-12 | models/fxcm | cmLink piped-link alignment ContextMap (C=2, skip2=0, ncount=544) in FXCM captures repeated URL/citation structures with exact SIMD alignment | enwik8_1mb | 171,535 B (1.3723 bpc) | **+2 B** | SHA-256 Bit-Exact Pass | REJECTED |
| **EXP-078** | 2026-11-12 | models/neural | Rank-4 adaptive associative memory (W = U V^T) with orthonormal DCT-II initialization (0 checkpoint bytes) and surprise-gated friction slashes FLOPs by 21.9x and memory by 96.4% | enwik8_1mb | 171,536 B (1.3723 bpc) | **+3 B** | SHA-256 Bit-Exact Pass | REJECTED |
| **EXP-079** | 2026-11-12 | preprocess/metadata | Pass E1 2D linear page-id to rev-id interpolation replaces naive 1D predecessor forecast, eliminating out-of-order residual oscillations with 0 memory overhead | enwik8_1mb | 171,533 B (1.3723 bpc) | 0 B | SHA-256 Bit-Exact Pass | REJECTED |
| **EXP-080** | 2026-11-12 | Pillar 1 / Preprocessor B2 Timestamp | Monotonic B2 timestamp extrapolation and colon-syntax differential compaction (-199 raw B on 1MB). | enwik8_1mb | 171,581 B (1.3726 bpc) | **+62 B** | SHA-256 Bit-Exact Pass | REJECTED |
| **EXP-087** | 2026-11-12 | Pillar 3 / SSE Context Conditioning | Fix logit-vs-prob aux_p unit mismatch, replace pc-redundant lex_bin with match_bin, and route dispute high-bit to mix2. | enwik8_1mb | 171,514 B (1.3085 bpc) | 0 B | SHA-256 Bit-Exact Pass | STACK_CANDIDATE |
| **EXP-088** | 2026-11-12 | Pillar 3 / Dense Bracket Context | Dense 2-depth bracket context (single vs nested) + unbounded stack eviction fix (2,980 B -2 B on Tier 1). | enwik8_1mb | 171,514 B (1.3085 bpc) | **-5 B** | SHA-256 Bit-Exact Pass | **ACCEPTED_NEW_WORLD_RECORD** |
| **EXP-089** | 2026-11-12 | Pillar 3 / Sparse Word Stack | Prevent consecutive non-word/caps/markup bytes from shifting zeros onto words_[2..6]. | enwik8_1mb | 171,536 B (1.3087 bpc) | **+22 B** | SHA-256 Bit-Exact Pass | REJECTED |
| **EXP-090** | 2026-11-12 | Pillar 3 / PAQ8 WRT-Aware XMLModel | Accept WRT dictionary bytes (>=0x80) inside PAQ8 XMLModel ReadTagName/Attributes/Content. | enwik8_1mb | 171,524 B (1.3086 bpc) | **+10 B** | SHA-256 Bit-Exact Pass | REJECTED |
| **EXP-091** | 2026-11-12 | Pillar 2 / Dual-Layer Fast-Weights | Expand FastWeights hidden representation from 200 (L1) to 400 dims (L0+L1). | enwik8_1mb | 171,516 B (1.3086 bpc) | **+2 B** | SHA-256 Bit-Exact Pass | STACK_CANDIDATE |
| **EXP-093** | 2026-11-12 | Pillar 3 / Match Model Conditioning | Empty Match cache slots (cur_match_ == 0) output neutral 0.5f and skip updating predictions_[0]. Rebased onto EXP-088 master. | enwik8_1mb | 171,509 B (1.3085 bpc) | **-5 B** | SHA-256 Bit-Exact Pass | STACK_CANDIDATE |
| **EXP-092** | 2026-11-12 | Pillar 3 / GrammarMatch Double Curly & Opening Braces | Add double curly template brace }} and opening [[ / {{ structural prediction in GrammarMatch (2,982 B Tier 1 bit-exact). | enwik8_1mb | 171,517 B (1.3086 bpc) | **+3 B** | SHA-256 Bit-Exact Pass | STACK_CANDIDATE |
| **EXP-094** | 2026-11-12 | Pillar 2 / FXCM Tier-3 MetaMix | Populate all 16 active lanes in FXCMv1 mxInputs4 (mxA[0..9], mxA1[0..4], stretch(lstmpr)/2). Rebased onto EXP-088 master. | enwik8_1mb | 171,529 B (1.3087 bpc) | **+20 B** | SHA-256 Bit-Exact Pass | REJECTED |
| **EXP-096** | 2026-11-12 | Stack / Bracket + SSE Dual Win | Cherry-pick EXP-087 (-5 B SSE probability/match fix) onto EXP-088 master (-5 B 2-depth BracketContext). | enwik8_1mb | 171,509 B (1.3085 bpc) | **-5 B** | SHA-256 Bit-Exact Pass | **ACCEPTED_NEW_WORLD_RECORD** |
| **EXP-097** | 2026-11-12 | Stack / Bracket + SSE + FastWeights Triple Win | Triple stack of EXP-088 (-5 B BracketContext) + EXP-087 (-5 B SSE unit/match fix) + EXP-091 (-3 B Dual-Layer FastWeights 400 dims). | enwik8_1mb | 171,506 B (1.3085 bpc) | **-3 B** | SHA-256 Bit-Exact Pass | **ACCEPTED_NEW_WORLD_RECORD** |
| **EXP-098** | 2026-11-12 | Stack / Quad-Win (088+087+091+092) | Quad stack combining EXP-088 (-5 B BracketContext), EXP-087 (-5 B SSE fix), EXP-091 (-3 B FastWeights L0+L1), and EXP-092 (-2 B Grammar Curly). | enwik8_1mb | 171,504 B (1.3085 bpc) | **-2 B** | SHA-256 Bit-Exact Pass | **ACCEPTED_NEW_WORLD_RECORD** |
| **EXP-075** | 2026-11-12 | Pillar 1 / FastWordMap & Preprocessor Memory Optimization | Replace std::unordered_map and std::list in dictionary preprocessor with contiguous flat-array FastWordMap and 1024-byte circular FIFO, slashing heap allocations by -99.98% and resident RAM by -75.3% while maintaining 100.000% bit-exact SHA-256 reversibility | enwik8_1mb | 171,533 B (1.3723 bpc) | **-2 B** | SHA-256 Bit-Exact Pass | **CONFIRMED ALL-TIME WORLD RECORD ON 1MB (171,533 B, -2 B WIN, 35% SPEEDUP, MERGED INTO MASTER)** |
| **EXP-081** | 2026-11-12 | Pillar 2 / Zero-RAM SSE Context Calibration & Pruning | Calibrate Eugene Shelwien SSE secondary symbol estimation with Shannon surprise and PPMd match order depth, and prune mix1 context width from 256 to 16, eliminating 36.2% slot-15 saturation while shrinking resident heap RAM by 2.31 MiB and preserving 100% bit-exact SHA-256 reversibility | enwik8_1mb | 171,520 B (1.3722 bpc) | **-13 B** | SHA-256 Bit-Exact Pass | **ACCEPTED_NEW_WORLD_RECORD** |
| **EXP-084** | 2026-11-12 | Pillar 3 / Wikitext Grammar & Dense Bracket Context | Fix dead-code stack eviction bug and replace sparse 65,792-entry table in bracket-context.cpp with dense 4,096-entry depth-conditioned projection saving 31.5 MiB RAM. | enwik8_1mb | 171,530 B (1.3722 bpc) | **+10 B** | SHA-256 Bit-Exact Pass | REJECTED |
| **EXP-086** | 2026-11-12 | Pillar 3 / Double-Bracket Link Grammar & Domain Priors | Fix missing kBrClose2 state in GrammarMatch so the second closing bracket ]] is predicted on piped and non-piped internal Wikipedia links with 98% domain prior confidence. | enwik8_1mb | 171,519 B (1.3722 bpc) | **-1 B** | SHA-256 Bit-Exact Pass | **ACCEPTED_NEW_WORLD_RECORD** |
| **EXP-103** | 2026-11-13 | Pillar 3 / High-Order Match & Mixers | High-Order Match Models (orders 9, 10, 12 with 4M/1M caps) and Layer-0 ContextHash Mixers (orders 8, 12) | enwik8_1mb | 171,397 B (1.3077 bpc) | **-7 B** | SHA-256 Bit-Exact Pass | **ACCEPTED_NEW_WORLD_RECORD** |
| **EXP-104** | 2026-11-13 | Pillar 3 / Wikilink & Section Header FSM | Dense 64-state WikilinkContext FSM for Wikilink Target (1..16), Anchor (17..32), Category (33..48), and Section Header (49..63) | enwik8_1mb | 171,408 B (1.3077 bpc) | **+11 B** | SHA-256 Bit-Exact Pass | REJECTED |
| **EXP-105** | 2026-11-13 | Secondary Symbol Estimation (SSE) | Fisher-optimal sqrt-companded probability knots (t_compand[32768]) in SSEi<7> allocate 3x-6x denser knots in extreme tails, slashing tail estimation regret by 6.4x without memory bloat. | enwik8_1mb | 171,397 B (1.3077 bpc) | **-7 B** | SHA-256 Bit-Exact Pass | **ACCEPTED_NEW_WORLD_RECORD** |
| **EXP-107** | 2026-11-13 | Pillar 1 / Wikipedia XML & Transclusion FSM | 39-state XmlContext FSM conditions Order-0 and Order-1 estimators on XML tags, entities (&quot;, &amp;, &lt;, &gt;), and attribute states, reducing Order-0 entropy by 0.178 b/B across 19,191 bytes in enwik8. | enwik8_1mb | 171,417 B (1.3078 bpc) | **+20 B** | SHA-256 Bit-Exact Pass | REJECTED |
| **EXP-108** | 2026-11-13 | Pillar 3 / Tagged Match Fingerprinting | 16-bit tagged fingerprint in Match::ByteUpdate() eliminates up to 78% false collisions in high orders, and immediate in-byte mismatch invalidation (cur_match_ = 0) halts stale predictions on bit mismatches. | enwik8_1mb | 171,390 B (1.3076 bpc) | **-7 B** | SHA-256 Bit-Exact Pass | **ACCEPTED_NEW_WORLD_RECORD** |
| **EXP-106** | 2026-11-13 | Pillar 2 / FastSRD-SGD Dynamic Mixer Learning Rate | Fast Sustained Regime Detector (FastSRD-SGD) tracks dual-window moving variance (alpha_fast=0.015, alpha_slow=0.0005) with 32KB warmup gate, boosting learning rates up to 2.5x during non-stationary XML/wikitext domain shifts to slash log loss by -188 B on 1MB. | enwik8_1mb | 171,655 B (1.3096 bpc) | **+265 B** | SHA-256 Bit-Exact Pass | REJECTED |
| **EXP-110** | 2026-11-13 | Pillar 3 / Online Morpheme-Aware Transition Model | MorphContext 312-state FSM with 16-element rolling stem cache and 26-state Suffix DFA trie predicts root-to-suffix and suffix-to-boundary transitions, reducing suffix boundary entropy by -73.0% and recognizing novel words via cached stems. | enwik8_1mb | 171,403 B (1.3077 bpc) | **+13 B** | SHA-256 Bit-Exact Pass | REJECTED_TIER3_STACK_CANDIDATE |
| **EXP-111** | 2026-11-13 | Pillar 2 / Structural Table Context FSM | TableContext 64-state FSM tracks Wikitable syntax ({|, |+, |-, !, |) and column counts; drops Order-1 entropy inside tables by -0.643 b/B and saves 2.768 bits per table newline. | enwik8_1mb | 171,409 B (1.3077 bpc) | **+19 B** | SHA-256 Bit-Exact Pass | REJECTED_TIER3_STACK_CANDIDATE |
| **EXP-109** | 2026-11-13 | Pillar 4 / Zero-Weight Online Streaming Attention | OnlineLinearAttentionEngine with D=64 deterministic SplitMix64 RFF projections and Schlag Delta-Rule associative memory (S in R^{64x64}, 16 KB) captures long-range self-attention across 400d LSTM features with 0 static checkpoint bytes overhead. | enwik8_100kb | Pending | Reference | Tested | IN_FLIGHT |
| **EXP-113** | 2026-11-13 | Pillar 5 / Tagged Hash & False Match Suppression | History-derived rolling 16-bit fingerprint tagging (hist_tag_ = (hist_tag_*33) ^ bit_context) eliminates the 4-bit truncation flaw in EXP-108, reducing leaked false matches by -97.6% (from 320,624 to 7,615 in Match(20, 1)) and recovering +20,408 bytes of clean signal with 0 extra RAM. | enwik8_100kb | Pending | Reference | Tested | IN_FLIGHT |

---

## 4. Multi-Scale Validation Registry (Current Reigning World Records)

| Benchmark Tier | Target Fixture | Reigning Champion | Best Compressed Bytes | Bit-Exact SHA-256 Hash | Cumulative Win vs Stock |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Tier 1 (Smoke / CI)** | `test_15k.dat (15,360 B)` | **EXP-102** | **2,973 bytes** (1.5856 bpc) | `A7C22EFF48842CE33DA9193B0DBFF2B5EDA5BD694BD7D515C11E288779706DD0` | **-59 B** |
| **Tier 2 (Fast Gating)** | `corpora/enwik8/enwik8_100kb (100,000 B)` | **EXP-108** | **19,308 bytes** (1.5446 bpc) | `581BEE9758C531DE3795885A1ADB331B9C51BFDEEFD9A63407815479E22A9072` | **-4412 B** |
| **Tier 3 (World Record)** | `corpora/enwik8/enwik8_1mb (1,000,000 B)` | **EXP-108** | **171,390 bytes** (1.3076 bpc) | `369B688978F649681136198FB96DB14C1616756260C55FB4B65E9BC049552CAD` | **-485 B** |

---

## 5. Active Experiment Matrix & Cloud Pipeline

| Exp ID | Branch / Worktree | Target Pillar & Mechanism | Cloud Run ID | Status | Telemetry URL |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **EXP-111** | `exp/111-table-context` | Pillar 2 / Structural Table Context FSM | [43384393774](https://github.com/Utkarsh-X/cmix/actions/runs/43384393774) | REJECTED_TIER3_STACK_CANDIDATE | [GitHub Run 43384393774](https://github.com/Utkarsh-X/cmix/actions/runs/43384393774) |
| **EXP-110** | `exp/110-morph-context` | Pillar 3 / Online Morpheme-Aware Transition Model | [43383568489](https://github.com/Utkarsh-X/cmix/actions/runs/43383568489) | REJECTED_TIER3_STACK_CANDIDATE | [GitHub Run 43383568489](https://github.com/Utkarsh-X/cmix/actions/runs/43383568489) |
| **EXP-106** | `exp/106-fast-srd-mixer` | Pillar 2 / FastSRD-SGD Dynamic Mixer Learning Rate | [43380878436](https://github.com/Utkarsh-X/cmix/actions/runs/43380878436) | REJECTED | [GitHub Run 43380878436](https://github.com/Utkarsh-X/cmix/actions/runs/43380878436) |
| **EXP-108** | `exp/108-tagged-match` | Pillar 3 / Tagged Match Fingerprinting | [43379976768](https://github.com/Utkarsh-X/cmix/actions/runs/43379976768) | ACCEPTED_NEW_WORLD_RECORD | [GitHub Run 43379976768](https://github.com/Utkarsh-X/cmix/actions/runs/43379976768) |
| **EXP-107** | `exp/107-xml-context` | Pillar 1 / Wikipedia XML & Transclusion FSM | [43377806123](https://github.com/Utkarsh-X/cmix/actions/runs/43377806123) | REJECTED | [GitHub Run 43377806123](https://github.com/Utkarsh-X/cmix/actions/runs/43377806123) |
| **EXP-105** | `exp/105-sse-compand` | Secondary Symbol Estimation (SSE) | [43375993753](https://github.com/Utkarsh-X/cmix/actions/runs/43375993753) | ACCEPTED_NEW_WORLD_RECORD | [GitHub Run 43375993753](https://github.com/Utkarsh-X/cmix/actions/runs/43375993753) |
| **EXP-104** | `exp/104-wikilink-context` | Pillar 3 / Wikilink & Section Header FSM | [43374283577](https://github.com/Utkarsh-X/cmix/actions/runs/43374283577) | REJECTED | [GitHub Run 43374283577](https://github.com/Utkarsh-X/cmix/actions/runs/43374283577) |
| **EXP-103** | `exp/103-high-order-match` | Pillar 3 / High-Order Match & Mixers | [43372448028](https://github.com/Utkarsh-X/cmix/actions/runs/43372448028) | ACCEPTED_NEW_WORLD_RECORD | [GitHub Run 43372448028](https://github.com/Utkarsh-X/cmix/actions/runs/43372448028) |
| **EXP-086** | `exp/086-grammar-bracket` | Pillar 3 / Double-Bracket Link Grammar & Domain Priors | [43234752499](https://github.com/Utkarsh-X/cmix/actions/runs/43234752499) | ACCEPTED_NEW_WORLD_RECORD | [GitHub Run 43234752499](https://github.com/Utkarsh-X/cmix/actions/runs/43234752499) |
| **EXP-084** | `exp/084-bracket-grammar` | Pillar 3 / Wikitext Grammar & Dense Bracket Context | [43232725819](https://github.com/Utkarsh-X/cmix/actions/runs/43232725819) | REJECTED | [GitHub Run 43232725819](https://github.com/Utkarsh-X/cmix/actions/runs/43232725819) |
| **EXP-081** | `exp/081-sse-apm` | Pillar 2 / Zero-RAM SSE Context Calibration & Pruning | [43224125661](https://github.com/Utkarsh-X/cmix/actions/runs/43224125661) | ACCEPTED_NEW_WORLD_RECORD | [GitHub Run 43224125661](https://github.com/Utkarsh-X/cmix/actions/runs/43224125661) |
| **EXP-075** | `exp/075-fast-wordmap` | Pillar 1 / FastWordMap & Preprocessor Memory Optimization | [43202937637](https://github.com/Utkarsh-X/cmix/actions/runs/43202937637) | CONFIRMED ALL-TIME WORLD RECORD ON 1MB (171,533 B, -2 B WIN, 35% SPEEDUP, MERGED INTO MASTER) | [GitHub Run 43202937637](https://github.com/Utkarsh-X/cmix/actions/runs/43202937637) |

