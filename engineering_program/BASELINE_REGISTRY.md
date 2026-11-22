# Authoritative Baseline Registry

**Document ID**: `ENG-BASELINES-001`  
**Maintained By**: Primary Engineering Agent  
**Last Verified**: 2026-11-22  
**Status**: Authoritative & Reconciled  

---

## 1. Per-Tier Authoritative Champions

| Tier | Corpus / Fixture | Uncompressed Size | Fixture SHA-256 | Champion Experiment | Commit SHA | Compressed Size | Bitstream SHA-256 | Restored Match |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :---: |
| **Tier 1** | `test_15k.dat` | 15,360 bytes | `6e8c222384918ce4da6cdcf52ba332402eb41baae310c17efa2f162ab0b8bfe5` | **EXP-184** (Grand Synergy) | `256ea12` | **2,918 bytes** | Verified | Exact (100%) |
| **Tier 2** | `enwik8_100kb` | 100,000 bytes | `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` | **ENG-002** (Mixer LR 0.850f) | `6882ac0` | **19,244 bytes** | `81db9a166c2616f103ff2932f6d57c3d40be2608abeb69d9510cdd4479f5c1c5` | Exact (100%) |
| **Tier 3** | `enwik8_1mb` | 1,048,576 bytes | `6a633f245dfdc0bf694f94c47daa26b50e3f320392f8a4bde376efe233b938d7` | **EXP-177** (Layer0 Expansion) | `cd6e35f` | **171,137 bytes** | Verified | Exact (100%) |
| **Tier 4** | `enwik8` | 104,857,600 bytes | Hutter Prize Standard | Reference Baseline | — | TBD | TBD | Pending |

---

## 2. Experimental Control Baselines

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
- **Status**: AUDITED. The paired observer marker (`obs_table_captured`) has architectural lifecycle coupling with `worcxt`. Delegated to Research Agent under `INV-001` (`obs_worcxt` clean architecture) before engineering hardening.

---

## 3. Fixture and Toolchain Specifications

### Target Test Fixtures
- **Tier 1**: `E:\compress\tests\fixtures\test_15k.dat`
- **Tier 2**: `E:\compress\tests\fixtures\enwik8_100kb`
- **Tier 3**: `E:\compress\tests\fixtures\enwik8_1mb`
- **Full Corpus**: `E:\compress\data\enwik8` (100 MB)

### Standard Compiler Environment
- **Toolchain**: Microsoft Visual C++ 2022 (x64 Build Tools)
- **Standard Optimization Flags**: `/O2 /Oi /Ot /GL /Gy /arch:AVX2 /fp:fast /DNDEBUG /std:c++17`
- **Linker Flags**: `/LTCG /OPT:REF /OPT:ICF`
- **Standard Build Command**: `python build_msvc.py [--disable-cmsen | --enable-cmsen]`
