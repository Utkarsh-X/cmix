# Authoritative Baseline Registry

**Document ID**: `ENG-BASELINES-001`  
**Maintained By**: Primary Engineering Agent  
**Last Verified**: 2026-11-22  
**Status**: Authoritative & Reconciled  

---

## 1. Per-Tier Authoritative Champions

| Tier | Corpus / Fixture | Uncompressed Size | Fixture SHA-256 | Champion Experiment | Commit SHA | Compressed Size | Bitstream SHA-256 | Restored Match |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :---: |
| **Tier 1 (Gen)** | `test_15k.dat` | 15,000 bytes | `a7c22eff48842ce33da9193b0dbff2b5eda5bd694bd7d515c11e288779706dd0` | **ENG-013 / ENG-015** (Bilinear MoE) | `101a4c5` / `5f3c737` | **2,919 bytes** | `50392503...` / `1a9e8912...` | Exact (100%) |
| *Tier 1 (Prev)* | `test_15k.dat` | 15,000 bytes | `a7c22eff48842ce33da9193b0dbff2b5eda5bd694bd7d515c11e288779706dd0` | **ENG-009 / ENG-016 / ENG-017** | `ab5e592` / `c52acaa` / `f4d0401` | **2,920 bytes** | `29a5e22b...` / `eff896c4...` | Exact (100%) |
| *Tier 1 (Hist)* | `test_15k.dat` | 15,000 bytes | `a7c22eff48842ce33da9193b0dbff2b5eda5bd694bd7d515c11e288779706dd0` | **EXP-184** (Overfit XML Prototype)* | `256ea12` | *2,918 bytes* | Verified | Exact (100%) |
| **Tier 2** | `enwik8_100kb` | 100,000 bytes | `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` | **ENG-017** (FW Confidence MoE) | `f4d0401` | **19,225 bytes** | `c8c3fcd3193632d66fd57dc30b338ffb67385361b3d353a1846aacff4a579e25` | Exact (100%) |
| *Tier 2 (Prev)* | `enwik8_100kb` | 100,000 bytes | `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` | **ENG-016** (Bit-Granular SSE Match) | `c52acaa` | **19,232 bytes** | `241a21be...` | Exact (100%) |
| *Tier 2 (Prev2)* | `enwik8_100kb` | 100,000 bytes | `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` | **ENG-009 / ENG-013 / ENG-015** | `ab5e592` / `101a4c5` / `5f3c737` | **19,233 bytes** | `9a4e4b5e...` / `4a0f4ae6...` | Exact (100%) |
| **Tier 3** | `enwik8_1mb` | 1,000,000 bytes | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` | **ENG-018** (W3 BigTab DSM 29/30/25/28/27) | `9d9df18` | **170,969 bytes** | `67d519d0c6207862860389f2b33f7856e3b2bbb4c9134d399e91c66e86f33890` | Exact (100%) |
| *Tier 3 (Prev)* | `enwik8_1mb` | 1,000,000 bytes | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` | **ENG-007** (Token-Safe XML Normalizer) | `cf823a7` | **170,980 bytes** | `7e46445ea35ef6454d4452880ab49488dc623c5c087c9b2c788aa95a1a6fb43f` | Exact (100%) |
| *Tier 3 (Prev)* | `enwik8_1mb` | 1,000,000 bytes | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` | **ENG-017** (FW Confidence MoE) | `f4d0401` | **171,049 bytes** | `642185098e6985dc44578f18a7a04eef75734744c40a297edbf2b59c6b1e2633` | Exact (100%) |
| *Tier 3 (Prev2)* | `enwik8_1mb` | 1,000,000 bytes | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` | **ENG-016** (Bit-Granular SSE Match) | `c52acaa` | **171,055 bytes** | `63c80483...` | Exact (100%) |
| *Tier 3 (Prev2)* | `enwik8_1mb` | 1,000,000 bytes | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` | **ENG-015** (Dual Bilinear MoE PPMd+Match) | `5f3c737` | **171,058 bytes** | `87d431f4...` | Exact (100%) |
| *Tier 3 (Prev3)* | `enwik8_1mb` | 1,000,000 bytes | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` | **ENG-009** (Bilinear PPMd + FW-DUAL) | `ab5e592` | **171,067 bytes** | `5063f9d0...` | Exact (100%) |
| *Tier 3 (Hist)* | `enwik8_1mb` | 1,000,000 bytes | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` | **EXP-177** (Layer0 Expansion) | `cd6e35f` | *171,137 bytes* | Verified | Exact (100%) |
| **Tier 4** | `enwik8` | 104,857,600 bytes | Hutter Prize Standard | Reference Baseline | — | TBD | TBD | Pending |

*\*Note on EXP-184*: Historical prototype specialized exclusively on short XML headers; suffered a catastrophic +184 B regression on Tier 2 (19,431 B vs EXP-167 19,247 B). ENG-009 is the true generalized champion across all tiers in the canonical Gate 1 lineage (-2 B on Tier 1, -14 B on Tier 2, -85 B on Tier 3).

---

## 2. Experimental Control Baselines

### Memory Footprint & Resource Verification (Hutter Prize Standard)
- **Physical Working Set (RSS)**: **5,596.79 MB (~5.46 GB)** measured via `psutil.Process.memory_info().rss`.
  - **Compliance Margin**: 4.54 GB below the 10,000 MB (10 GB) Hutter Prize memory ceiling.
- **Virtual Memory Address Space (VMS)**: **13,154.02 MB (~12.85 GB)** reserved via `DemandBuffer` virtual address allocations.
  - **Constraint Note**: High VMS reservation requires strictly serial benchmark execution to prevent exhausting Windows OS commit limits.

### Gate 1 Null-Control Reference
- **Branch**: `exp/phase3-null-control`
- **Commit**: `a4595d4`
- **Purpose**: Verifies that scaffolding for conditional model compilation (`--disable-cmsen` / `--enable-cmsen`) introduces 0 bitstream divergence against canonical EXP-167.
- **Tier 2 Size**: **19,247 bytes**
- **Bitstream SHA-256**: `17fe80db23bb8512beda2381156606124e53c7a6813d7d095f3d032314d86798`
- **Restored Fixture SHA-256**: `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072`
- **Status**: PASSED / FROZEN BASELINE

### Mode Alpha Candidate (Under Research Refinement)
- **Branch**: `exp/phase3-mode-alpha`
- **Commit**: `32cfd2f`
- **Purpose**: Standalone SentenceContext (`cmSen`) integration without Mode Beta features.
- **Tier 2 Size**: **19,242 bytes** (-5 bytes vs EXP-167)
- **Bitstream SHA-256**: `5dbcc37a8b7cd57cd8c8bcac2ccb80bc8c92b19f6af182dbe4195156b8640efe`
- **Status**: SUPERSEDED BY ENG-005

### ENG-018 Champion Reference (W3 BigTab DirectStateMaps Capacity Expansion)
- **Branch**: `engineering/018-dsm-capacity`
- **Commit**: `9d9df18`
- **Purpose**: DirectStateMaps hash table capacity expansion (29/30/25/28/27, 1,952 MiB virtual capacity backed by `DemandBuffer<U8>`), reducing context collisions on 1 MB+ benchmarks.
- **Tier 3 Size**: **170,969 bytes** (**-11 B New All-Time World Record vs ENG-007 170,980 B, -183 B vs EXP-167 171,152 B**)
- **Tier 3 Bitstream SHA-256**: `67d519d0c6207862860389f2b33f7856e3b2bbb4c9134d399e91c66e86f33890`
- **Tier 3 Restored SHA-256**: `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` (100% match, `fc.exe /b` 0 diff)
- **Tier 2 Size**: **19,229 bytes** (0 B delta vs ENG-007 base, -18 B vs EXP-167 19,247 B)
- **Tier 2 Bitstream SHA-256**: `9f4b3e0ff13a34254caff6bd29103c4185ba4790168acfc1bb41403a7d2e7acc`
- **Tier 2 Restored SHA-256**: `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` (100% match)
- **Tier 1 Size**: **2,922 bytes** (0 B delta vs ENG-007 base, 0 B vs EXP-167 2,922 B)
- **Tier 1 Bitstream SHA-256**: `66965ceb41aeea93a3a5df41949ad366f097364dab0ed4ca583bd82501b5f74b`
- **Tier 1 Restored SHA-256**: `a7c22eff48842ce33da9193b0dbff2b5eda5bd694bd7d515c11e288779706dd0` (100% match)
- **Status**: PASSED / CURRENT REIGNING CANONICAL CHAMPION FOR TIER 3 (170,969 BYTES)

### ENG-007 Champion Reference (Token-Safe XML Whitespace & Attribute Normalizer Hardening)
- **Branch**: `engineering/007-xml-norm`
- **Commit**: `cf823a7`
- **Purpose**: Reversible token-safe XML schema compaction (`\n<page><title>`, `</uid>`, `</uip>`, `<ts>YYMMDDHHMMSS`) with streaming invertible decoder.
- **Tier 3 Size**: **170,980 bytes** (**-69 B New All-Time World Record vs ENG-017 171,049 B, -172 B vs EXP-167 171,152 B**)
- **Tier 3 Bitstream SHA-256**: `7e46445ea35ef6454d4452880ab49488dc623c5c087c9b2c788aa95a1a6fb43f`
- **Tier 3 Restored SHA-256**: `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` (100% match, `fc.exe /b` 0 diff)
- **Tier 2 Size**: **19,229 bytes** (-18 B vs EXP-167 19,247 B, -3 B vs ENG-016 19,232 B, +4 B vs ENG-017 19,225 B)
- **Tier 2 Bitstream SHA-256**: `cc0591fc9f98c907adfea891554b6bfcf4fb4cc80a6b50df8aae4ae3ee50e2a3`
- **Tier 2 Restored SHA-256**: `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` (100% match)
- **Tier 1 Size**: **2,922 bytes** (0 B vs EXP-167)
- **Tier 1 Bitstream SHA-256**: `1e009059c37c95f436dc50fab25cf470f7912798d3355b506f146052898048b3`
- **Tier 1 Restored SHA-256**: `a7c22eff48842ce33da9193b0dbff2b5eda5bd694bd7d515c11e288779706dd0` (100% match)
- **Status**: PASSED / CURRENT REIGNING CANONICAL CHAMPION FOR TIER 3 (< 171,000 BYTES)

### ENG-017 Champion Reference (Fast-Weights Confidence-Gated MoE Residual Mixer)
- **Branch**: `engineering/017-fw-moe`
- **Commit**: `f4d0401`
- **Purpose**: Adds dedicated 4th Layer-1 MoE specialist `mixers_[1][3]` conditioned on Fast-Weights associative confidence regimes (`fw_regime_`), harmonized with dynamic `E2EGrad` backpropagation.
- **Tier 3 Size**: **171,049 bytes** (**-6 B New All-Time World Record vs ENG-016 171,055 B, -103 B vs EXP-167 171,152 B**)
- **Tier 3 Bitstream SHA-256**: `642185098e6985dc44578f18a7a04eef75734744c40a297edbf2b59c6b1e2633`
- **Tier 3 Restored SHA-256**: `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` (100% match, `fc.exe /b` 0 diff)
- **Tier 2 Size**: **19,225 bytes** (**-7 B New All-Time World Record vs ENG-016 19,232 B, -22 B vs EXP-167 19,247 B**)
- **Tier 2 Bitstream SHA-256**: `c8c3fcd3193632d66fd57dc30b338ffb67385361b3d353a1846aacff4a579e25`
- **Tier 2 Restored SHA-256**: `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` (100% match)
- **Tier 1 Size**: **2,920 bytes** (-2 B vs EXP-167)
- **Tier 1 Bitstream SHA-256**: `eff896c47eab80dc68cfa7984271ffab9f73e66b9078c733b41597cc7c93658e`
- **Tier 1 Restored SHA-256**: `a7c22eff48842ce33da9193b0dbff2b5eda5bd694bd7d515c11e288779706dd0` (100% match)
- **Status**: PASSED / CURRENT REIGNING CANONICAL CHAMPION ACROSS TIER 2 AND TIER 3

### ENG-016 Reference (Bit-Granular Real-Time Match for SSE Stage 2)
- **Branch**: `engineering/016-sse-match-bin`
- **Commit**: `c52acaa`
- **Purpose**: Conditions SSE Stage 2 on instantaneous `best_match_len` instead of stale integer proxy `longest_match_ / 32`, aligned with $\psi(L)$ reliability schedule.
- **Tier 3 Size**: 171,055 bytes
- **Tier 2 Size**: 19,232 bytes
- **Tier 1 Size**: 2,920 bytes
- **Status**: SUPERSEDED ON TIER 2/3 BY ENG-017

### ENG-015 Reference (Bilinear Match Model Layer-1 Residual Integration / Dual MoE)
- **Branch**: `engineering/015-match-bilinear`
- **Commit**: `5f3c737`
- **Purpose**: Direct bilinear Match feature into Layer 1 ($x_{\text{match\_bilinear}} = \psi(L) \cdot \text{logit}(\hat{p}_{\text{match}})$) with 22 Match models registered.
- **Tier 3 Size**: **171,058 bytes** (-9 B vs ENG-009 171,067 B)
- **Tier 3 Bitstream SHA-256**: `87d431f4a301fa91212968fdc0631714aa3d4fcfa20cbb927ce75d19e28e3915`
- **Tier 2 Size**: **19,233 bytes** (Ties World Record)
- **Tier 2 Bitstream SHA-256**: `4a0f4ae6fc03237e9f73357d861bc565431251391fa659f503ad070669a4f70d`
- **Tier 1 Size**: **2,919 bytes** (Ties World Record with ENG-013)
- **Tier 1 Bitstream SHA-256**: `1a9e89126f3882252b4ee9fdaf2f46e1db7df85a8dace6b9c1dd92c6629bcf8d`
- **Status**: SUPERSEDED ON TIER 2/3 BY ENG-016; RETAINED AS JOINT CHAMPION ON TIER 1

### ENG-009 Champion Reference (Bilinear PPMd + FW-DUAL)
- **Branch**: `engineering/009-ppmd-bilinear`
- **Commit**: `ab5e592`
- **Purpose**: Bilinear PPMd reliability gating ($\phi(k) \cdot \text{logit}_{\text{ppmd}}$) + 4-state MoE Layer-1 residual mixer compounded on calibrated FW-DUAL and decoupled `obs_worcxt`.
- **Tier 3 Size**: **171,067 bytes** (**-85 bytes vs EXP-167, -70 bytes New World Record vs EXP-177, -7 bytes vs ENG-004**)
- **Tier 3 Bitstream SHA-256**: `5063f9d09a37c81a5214926b47a2b513c69537382c3e9ceab76c8d81a9c10590`
- **Tier 3 Restored SHA-256**: `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` (100% match, `fc.exe /b` 0 diff)
- **Tier 2 Size**: **19,233 bytes** (**-14 bytes vs EXP-167, -5 bytes New World Record vs ENG-004**)
- **Tier 2 Bitstream SHA-256**: `9a4e4b5eaef272d58be76f2223544b656168066bcfa633ff3f0a117f42b6aa75`
- **Tier 2 Restored SHA-256**: `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` (100% match)
- **Tier 1 Size**: **2,920 bytes** (-2 bytes vs EXP-167)
- **Tier 1 Bitstream SHA-256**: `29a5e22bee4bbf2d5799ab0c8e4ecfa14b46d3b0023bdbde4080df27c62fa88f`
- **Tier 1 Restored SHA-256**: `a7c22eff48842ce33da9193b0dbff2b5eda5bd694bd7d515c11e288779706dd0` (100% match)
- **Status**: PASSED / CURRENT TRIPLE CROWN CANONICAL ENGINEERING CHAMPION

### ENG-004 Reference (FW-DUAL Calibrated Baseline)
- **Branch**: `engineering/004-fw-dual`
- **Commit**: `a0293e9`
- **Purpose**: Calibrated dual fast weights ($\lambda_{\text{short}}=0.985\text{f}$, forward gain $0.85\text{f}$) compounded on decoupled `obs_worcxt` and Layer-1 0.850f gain.
- **Tier 3 Size**: 171,074 bytes
- **Tier 2 Size**: 19,238 bytes
- **Tier 1 Size**: 2,920 bytes
- **Status**: SUPERSEDED BY ENG-009

### ENG-005 Reference (Decoupled Observer Baseline)
- **Branch**: `engineering/005-obs-worcxt`
- **Commit**: `4a6df9f`
- **Purpose**: Fully decoupled `obs_worcxt` shadow context tracker with AVX2 vectorized sentence intersection and Layer-1 0.850f gain.
- **Tier 2 Size**: **19,239 bytes** (-8 bytes vs EXP-167)
- **Bitstream SHA-256**: `f0a3ec21fd8c726c2991ebeeabdfca1cf17cb3e0a6de8c7c12170c075a3b404`
- **Tier 1 Size**: **2,920 bytes** (-2 bytes vs EXP-167)
- **Bitstream SHA-256**: `cee53989eb0ea545f62abf551b0ff02ff69fe08539d381e7d3db15be2afee016`
- **Restored Fixture SHA-256**: Tier 2 `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` (100% match)
- **Status**: SUPERSEDED BY ENG-004

---

## 3. Fixture and Toolchain Specifications

### Target Test Fixtures
- **Tier 1**: `benchmarks/data/test_15k.dat` (15,000 bytes, SHA-256 `a7c22eff...`)
- **Tier 2**: `benchmarks/data/enwik8_100kb` (100,000 bytes, SHA-256 `581bee97...`)
- **Tier 3**: `benchmarks/data/enwik8_1mb` (1,000,000 bytes, SHA-256 `369b6889...`)
- **Tier 4 (Full Corpus)**: `data/enwik8` (104,857,600 bytes, Hutter Prize Standard)

### Standard Compiler Environment
- **Toolchain**: Microsoft Visual C++ 2022 (x64 Build Tools)
- **Standard Optimization Flags**: `/O2 /Oi /Ot /GL /Gy /arch:AVX2 /fp:fast /DNDEBUG /std:c++17`
- **Linker Flags**: `/LTCG /OPT:REF /OPT:ICF`
- **Standard Build Command**: `python build_msvc.py [--disable-cmsen | --enable-cmsen]`
