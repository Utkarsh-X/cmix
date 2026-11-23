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
| *Tier 1 (Prev)* | `test_15k.dat` | 15,000 bytes | `a7c22eff48842ce33da9193b0dbff2b5eda5bd694bd7d515c11e288779706dd0` | **ENG-009 / ENG-016** | `ab5e592` / `c52acaa` | **2,920 bytes** | `29a5e22b...` / `c025064e...` | Exact (100%) |
| *Tier 1 (Hist)* | `test_15k.dat` | 15,000 bytes | `a7c22eff48842ce33da9193b0dbff2b5eda5bd694bd7d515c11e288779706dd0` | **EXP-184** (Overfit XML Prototype)* | `256ea12` | *2,918 bytes* | Verified | Exact (100%) |
| **Tier 2** | `enwik8_100kb` | 100,000 bytes | `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` | **ENG-016** (Bit-Granular SSE Match) | `c52acaa` | **19,232 bytes** | `241a21be0d1a0e5d89a98aa64e27a640d8654fa54d10b03d8da1c631029e42af` | Exact (100%) |
| *Tier 2 (Prev)* | `enwik8_100kb` | 100,000 bytes | `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` | **ENG-009 / ENG-013 / ENG-015** | `ab5e592` / `101a4c5` / `5f3c737` | **19,233 bytes** | `9a4e4b5e...` / `4a0f4ae6...` | Exact (100%) |
| **Tier 3** | `enwik8_1mb` | 1,000,000 bytes | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` | **ENG-016** (Bit-Granular SSE Match) | `c52acaa` | **171,055 bytes** | `63c80483d3d4a6251ced2d47b63864219143e80f6be2b7b3b18e4164981641a9` | Exact (100%) |
| *Tier 3 (Prev)* | `enwik8_1mb` | 1,000,000 bytes | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` | **ENG-015** (Dual Bilinear MoE PPMd+Match) | `5f3c737` | **171,058 bytes** | `87d431f4a301fa91212968fdc0631714aa3d4fcfa20cbb927ce75d19e28e3915` | Exact (100%) |
| *Tier 3 (Prev2)* | `enwik8_1mb` | 1,000,000 bytes | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` | **ENG-009** (Bilinear PPMd + FW-DUAL) | `ab5e592` | **171,067 bytes** | `5063f9d09a37c81a5214926b47a2b513c69537382c3e9ceab76c8d81a9c10590` | Exact (100%) |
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

### ENG-016 Champion Reference (Bit-Granular Real-Time Match for SSE Stage 2)
- **Branch**: `engineering/016-sse-match-bin`
- **Commit**: `c52acaa`
- **Purpose**: Conditions SSE Stage 2 on instantaneous `best_match_len` instead of stale integer proxy `longest_match_ / 32`, aligned with $\psi(L)$ reliability schedule.
- **Tier 3 Size**: **171,055 bytes** (**-3 B New All-Time World Record vs ENG-015 171,058 B, -97 B vs EXP-167 171,152 B**)
- **Tier 3 Bitstream SHA-256**: `63c80483d3d4a6251ced2d47b63864219143e80f6be2b7b3b18e4164981641a9`
- **Tier 3 Restored SHA-256**: `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` (100% match, `fc.exe /b` 0 diff)
- **Tier 2 Size**: **19,232 bytes** (**-1 B New All-Time World Record vs ENG-015 19,233 B, -15 B vs EXP-167 19,247 B**)
- **Tier 2 Bitstream SHA-256**: `241a21be0d1a0e5d89a98aa64e27a640d8654fa54d10b03d8da1c631029e42af`
- **Tier 2 Restored SHA-256**: `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` (100% match)
- **Tier 1 Size**: **2,920 bytes** (-2 B vs EXP-167)
- **Tier 1 Bitstream SHA-256**: `c025064e2f688511330a35295b5562fd33f9084277403ff29082dfa65c0eddfd`
- **Tier 1 Restored SHA-256**: `a7c22eff48842ce33da9193b0dbff2b5eda5bd694bd7d515c11e288779706dd0` (100% match)
- **Status**: PASSED / CURRENT REIGNING CANONICAL CHAMPION ACROSS TIER 2 AND TIER 3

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
