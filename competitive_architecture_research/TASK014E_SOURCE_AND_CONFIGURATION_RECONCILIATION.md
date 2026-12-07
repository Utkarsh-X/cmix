# TASK014E — Source and Configuration Reconciliation (Phase 1)

**Branch:** `exp/task014e-production-bitlstm-design`  
**Base Commit (`research/neif2-task012-history`):** `ae87d84a15e779ff53a9023c7274f7a7a574ba73`  
**Pinned Upstream (`cmix-neif-2.0`):** `35d1957a5074db802fc134126afc77b76d931761`  
**`master` (untouched):** local `d093f0cae2017a62aaa4c9ba4ca493e16dda8591`, origin `17a3915ea7eb84d735ca46bb0d325f67f53d46c2`

---

## 1. FastWeights Discrepancy Reconciliation

| Configuration | Source-Verified Block Range | `FWK` & Size | Source Evidence |
|---|---|---|---|
| Official `cmix-neif-2.0` (`comp9`) | **Blocks `12..15`** (`layer NL-FWK+b`, `NL=16`) | `FWK = 4` (~3 MiB) | `src/tf1/opt/model_opt.cpp:450, 462` (`static constexpr int FWK = 4;`) |
| R4 Control (`cmix_neural_r4`) | **Blocks `12..15`** | `FWK = 4` (~3 MiB) | `neural_fastweights.patch` keeps `FWK = 4` unchanged in `model_opt.cpp` |
| R4 Persistent (`cmix_neural_r4_bitl_persist`) | **Blocks `12..15`** | `FWK = 4` (~3 MiB) | `neural_bitlstm_persist.patch` does not touch `src/tf1/` |
| Ex-Girlfriend 2.0 (`comp9` / `PORT_CMX_MEAS`) | **Blocks `12..15`** default; **Blocks `4..15`** with `CMX_FW_BLOCKS=4` | `FWK = 4` default; `FWK = 12` (~9 MiB) with `CMX_FW_BLOCKS=4` | `ex-girlfriend-2.0-src/src/tf1/opt/model_opt.cpp:468-516`, `src/cmx_meas.h:123, 477-478` |

**Resolution:** `TASK014D_PRODUCTION_CONFIGURATION_MATRIX.csv` erroneously listed `blocks 4..15` for R4 due to conflating R4 with Ex-Girlfriend 2.0's `CMX_FW_BLOCKS=4` recipe. In reality, **R4 uses `FWK = 4` (blocks `12..15`)**.

---

## 2. PPMd Discrepancy Reconciliation

| Property | Official `cmix-neif-2.0` (`comp9`) | R4 (`ppmd_option3.patch`, `NEURAL_HARNESS=1`) | Source Evidence |
|---|---|---|---|
| Initial allocation (`DYN_MIN_MIB`) | `64 MiB` (`16,384` x 4 KiB frames) | `64 MiB` (`16,384` frames) | `src/models/ppmd_page.h:32-33` |
| Step size (`DYN_STUFE_MIB`) | `64 MiB` | `64 MiB` | `src/models/ppmd_page.h:12-13` |
| Hold time (`DYN_HALTE`) | `8 MiB` (`8ULL << 20`) | `8 MiB` | `src/models/ppmd_page.h:14-15` |
| Safety margin (`DYN_ABSTAND_KIB`) | `262,144 KiB` (`256 MiB`) | `262,144 KiB` (`256 MiB`) | `src/models/ppmd_page.h:26-27` |
| RSS clamp (`DYN_KLEMME_KIB`) | `10,485,760 KiB` (**10 GiB** jury clamp) | `6,815,744 KiB` (**6.5 GiB**) | `ppmd_page.h:21-22`, `ppmd_option3.patch:96-101` |
| 256 MiB shmem limit | None in C++ (grows to `DYN_KLEMME_KIB - DYN_ABSTAND_KIB` as RSS permits) | CI monitor flag `--max-shmem-kib 266240` (`260 MiB`), not a C++ cap | `.github/workflows/neif2-benchmark.yml:191` |
| `[PPMD_TRACE]` logging | None upstream | Compiled unconditionally into both `AUX_BUILD=0` and `AUX_BUILD=1` when `ppmd_option3.patch` is applied | `ppmd_option3.patch:44-45, 82-83` |

**Resolution:** Upstream NEIF does **not** start PPMd at 1 GiB or cap it at 4 GiB; it starts at `64 MiB` (`DYN_MIN_MIB = 64`) and grows dynamically in `64 MiB` steps under a `10 GiB` RSS clamp (`DYN_KLEMME_KIB = 10485760`). Option 3 lowers `DYN_KLEMME_KIB` to `6.5 GiB` under `NEURAL_HARNESS=1`.

---

## 3. BITLSTM Macro Discrepancy Reconciliation

- **R4-specific override macros (default `0`):** `NEURAL_HARNESS`, `NEURAL_TF1_ONLY`, `NEURAL_FASTWEIGHTS`, `NEURAL_BITLSTM`, `NEURAL_BITLSTM_ALPHA_HALF`, `NEURAL_BITLSTM_PERSIST_STATE`. These are **only** defined as `1` on `cmix_neural_r*` (`AUX_BUILD=1`) targets.
- **Production BITLSTM activation (`AUX_BUILD=0`, `comp9`):** With `NEURAL_HARNESS=0` and `NEURAL_BITLSTM=0`, `bit_head::Enabled()` (`src/bit_head.h:44`) returns `true`! BITLSTM **is active** in `comp9` (except during `-D` self-extraction where `g_aux=true` makes `AuxOff()=true`), running **Slot 0 -> 1 -> 2** (`Head::NextSlot()`) with **`alpha = 1.0`** and periodic **1,024-bit** resets (`s.seq = 1024`).
- **Persistence-policy coupling bug:** `neural_bitlstm_persist.patch` currently enforces `#if NEURAL_BITLSTM_PERSIST_STATE && !NEURAL_BITLSTM -> #error`, blocking its use in `AUX_BUILD=0` `comp9` unless decoupled.
