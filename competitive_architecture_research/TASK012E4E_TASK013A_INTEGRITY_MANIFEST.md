# TASK012E4E + TASK013A — INTEGRITY & PROVENANCE MANIFEST

**Programme:** Hutter Prize — Competitive Architecture Research  
**Scope:** Work Package A (`TASK012E4E`: PPMd `DYN_HALTE` Boundary Audit) & Work Package B (`TASK013A`: Competitive Architecture Research)  
**Execution Mode:** Strictly read-only investigation (`0` code edits, `0` builds, `0` compression/decompression executions)  
**Primary Deliverable Directory (Windows):** `E:\compress\competitive_architecture_research\`  
**WSL Mirror Directory:** `/root/cmix-neif-2.0-neural-stage3-alpha05-validation/`

---

## 1. Zero-Modification Confirmation (`INDEPENDENTLY VERIFIED`)

1. **Pinned Upstream Source (`/root/cmix-neif-2.0-src/`)**:
   - `HEAD`: `35d1957a5074db802fc134126afc77b76d931761`
   - `HEAD^{tree}`: `0084a8876b81e7eac41903337dbb8b4762f0e6c7`
   - `git status -s`: empty (`""` — untouched)
2. **Existing Stage 0–3 Workspaces & Binaries**:
   - Stage 0 `cmix_neural` (`/root/cmix-neif-2.0-neural/cmix_neural`): SHA-256 `5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe` *(unchanged)*
   - Stage 1 `cmix_neural_r1` (`/root/cmix-neif-2.0-neural-stage1/cmix_neural_r1`): SHA-256 `aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8` *(unchanged)*
   - Stage 2 `cmix_neural_r2` (`/root/cmix-neif-2.0-neural-stage2/cmix_neural_r2`): SHA-256 `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` *(unchanged)*
   - Stage 3 `cmix_neural_r3` (`/root/cmix-neif-2.0-neural-stage3/cmix_neural_r3`): SHA-256 `118b1afd3f567e272c5dda5ab82e660b50b778ffebc0f40cdae60170e5715604` *(unchanged)*
   - Stage 3 `alpha = 0.50` `cmix_neural_r4` (`/root/cmix-neif-2.0-neural-stage3-alpha05/cmix_neural_r4`): SHA-256 `450293fa105bd592a455630730173eb564c8839e3b7c7a839d51e3e13866880d` *(unchanged)*
3. **Shared Data & Frozen Model Assets**:
   - `/root/cmix-neif-2.0-src/dictionary/english.dic`: SHA-256 `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` *(unchanged)*
   - `/root/cmix-neif-2.0-neural-stage3-alpha05/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` (`3,744,629 B`): SHA-256 `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` *(unchanged)*
   - `/root/benchmark/enwik8_10mb.dat` (`10,000,000 B`): SHA-256 `5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97` *(unchanged)*
   - Historical `R4` `10MB` archive `/root/cmix-neif-2.0-neural-stage3-alpha05-validation/results_012e4d_10mb/r4_10mb_comp1/r4_10mb_1.cmix` (`1,199,838 B`): SHA-256 `a0f5486a07a146456341468a851c23b1d253012853d85a812fded8f13b32c453` *(unchanged)*
4. **Builds & Runtime Execution**: None (`0` compiler invocations, `0` compression/decompression executions).

---

## 2. Studied Competitive Repositories & Commits

| Repository Alias | Local Path | Commit / Identity | Role in Audit |
|---|---|---|---|
| `fx2-cmix-transformer-v1` | `sources/fx2-cmix-transformer-v1` | `83f2603f3f7751da5f429fd32669807eb8510494` (`astOwOlfo/fx2-cmix-transformer-v1`) | Primary `B1`/`B2`/`B4` reconstruction (`L = 100,424,672 B`) |
| `cmix-neif-2.0` | `sources/cmix-neif-2.0` & `/root/cmix-neif-2.0-src/` | `35d1957a5074db802fc134126afc77b76d931761` (`marwoelk/cmix-neif-2.0`) | `A` (`PPMd`), `B3`/`B4` (`93,388,956 B` `S`, `89,346,392 B` `archive9`), host of ported `beehive` files |
| `cmix-neif-beehive` | Redistributed verbatim in `cmix-neif-2.0/training/tf/3_train/{tree,export}` + `NOTICE.md` + `ATTRIBUTION.md` | `92c07c0b` (`github.com/galqiwi/cmix-neif-beehive`, Vladimir Malinovskii) | Primary `B3`/`B4` reconstruction (`S = 94,705,591 B`, `AttnRes+MQA+VE+PLM+Fisher/C1`) |
| `fx2-cmix` | `sources/fx2-cmix` | `04c5806f99b9b0fa8572be8c8063b4324ec405de` (`kaitz/fx2-cmix`) | Verified `fx2-cmix` ancestor baseline (`0.4M` online LSTM) |
| `hutter-cmix-neif` | `sources/hutter-cmix-neif` | `2a5442de995e1ced5488890721085fc9ab379cb9` (`bbondy/hutter`) | Verified non-`cmix-neif` Rust/Zenith harness (excluded from neural-cmix comparison) |

---

## 3. Deliverable Artifacts & Verified Checksums

| Deliverable File | Size (B) | Verified SHA-256 *(Windows & WSL mirror)* | Scope |
|---|---:|---|---|
| `TASK012E4E_PPMD_DYN_HALTE_BOUNDARY_AUDIT.md` | `23277` | `a054478ea2bd58c00e55d27edb3b737fadf6067b04416df76e23aaccfcfb44ee` | Work Package A (`Q1–Q10` + scaling + Verdict B) |
| `TASK012E4E_PPMD_SAFE_CLAMP_DESIGN_OPTIONS.md` | `10285` | `b47bad2eeb5c5ff5ca8d100b0a76a0eddee18dd5d6cd50ea88cd6494f1d2f4e8` | Work Package A (Options `0–4`, `9` criteria, Option 3 spec) |
| `TASK012E4E_SOURCE_EVIDENCE.csv` | `4054` | `ac6c01d40e4b55004921a1f6756d47d511ef7f5cfe7e2c27263818f7eab5cd84` | Work Package A line-level source & telemetry ledger (`E4E-01..E4E-20`) |
| `TASK013A_COMPETITIVE_ARCHITECTURE_RECONSTRUCTION.md` | `13563` | `c8a75363761d165da85f122fa4f04445fe42e57ab15cbf28eb3337ace55cad9b` | Work Package B (`B1`, `B2`, `B3` primary reconstruction) |
| `TASK013A_R4_VS_COMPETITIVE_ARCHITECTURES.md` | `8972` | `a3250d14fc99ac91c475c8d70914ae9724da528846ff398f68dd9a9634247144` | Work Package B (`B4`: `R4` vs `fx2` vs `beehive` vs `2.0`) |
| `TASK013A_REPRODUCTION_CANDIDATES_AND_RESOURCE_ASSESSMENT.md` | `6352` | `e8441d9bcf8af78088de0609abe476400082a2bb3c313d5906711885c97098b3` | Work Package B (`B5`: candidate ranking & WSL2 resource plan) |
| `TASK013A_SOURCE_EVIDENCE.csv` | `5350` | `229220bd718d80a0149db4873e8cdff47275767611d4dc18f0e350f4555a5412` | Work Package B line-level evidence ledger (`13A-01..13A-15`) |
| `TASK012E4E_TASK013A_INTEGRITY_MANIFEST.md` | *(self)* | *(computed post-write via `sha256sum`)* | Cross-package provenance & immutability manifest |
