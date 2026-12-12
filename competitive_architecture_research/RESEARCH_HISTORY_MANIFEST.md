# NEIF 2.0 Research History and Artifact Provenance Manifest (`TASK012A` – `TASK014F`)

**Repository:** `E:\compress`  
**Branch:** `research/neif2-task012-history`  
**Base Commit:** `d093f0cae2017a62aaa4c9ba4ca493e16dda8591` (`master`)  
**Worktree:** `E:\compress-neif2-task012-history`  
**Pinned Upstream Base:** `/root/cmix-neif-2.0-src/` (`35d1957a5074db802fc134126afc77b76d931761`)

---

## 1. Milestone Commit Series

| # | Commit | Task(s) | Summary & Verdict |
|---|---|---|---|
| 1 | `1dc3d8c` | `TASK012A` | Audit FastWeights source integration and design staged experiments (`PASS` / design complete) |
| 2 | `c4fdaf8` | `TASK012B` | Implement R1 TF1-only and R2 FastWeights neural stages (`PASS`) |
| 3 | `8403d44` | `TASK012C1`, `TASK012C2` | Validate R1 and R2 at 100 KB (`13,280 B` R2) and 1 MB (`119,665 B` R2) (`PASS`) |
| 4 | `e9b3fcd` | `TASK012D0`, `TASK012D1`, `TASK012D2` | Audit 10 MB feasibility and validate R2 at 4 MB (`484,496 B`) and 10 MB (`1,201,592 B`) (`PASS`) |
| 5 | `54842f3` | `TASK012E0`, `TASK012E1` | Audit BITLSTM lifecycle and implement Stage 3 R3 (`PASS` build & guards) |
| 6 | `a867548` | `TASK012E2`, `TASK012E3`, `TASK012E3_DIAG` | Validate R3 at 100 KB / 1 MB (regression observed: `13,317 B` / `119,826 B`) and attribute logit/calibration cause (`PASS` attribution) |
| 7 | `b335394` | `TASK012E4A`, `TASK012E4B`, `TASK012E4C`, `TASK012E4D` | Calibrate BITLSTM `alpha = 0.50` (R4) and validate at 100 KB (`13,262 B`), 1 MB (`119,427 B`), 4 MB (`483,660 B`), and 10 MB (`1,199,838 B`) (`PASS`) |
| 8 | `78e40d9` | `TASK012E4E` | Audit PPMd `DYN_HALTE` memory boundary and specify Option 2 fixed 64 MiB clamp (`PASS` audit) |
| 9 | `e3720a7` | `TASK012E5`, `TASK012E5-FOLLOWUP` | Implement Option 2 fixed 64 MiB PPMd clamp; `TASK012E5` 10 MB run aborted at `952.64 s` on `268 KiB` system swap delta (`INCONCLUSIVE — INSUFFICIENT TELEMETRY OR EVIDENCE`); `TASK012E5-FOLLOWUP` (`PASS` diagnostic audit) |
| 10 | `85b5a6c` | `TASK012E5B`, `TASK012E5C-LAUNCHER` | Instrument process/system swap monitor (`TASK012E5B`: `PASS — MONITOR INSTRUMENTATION VERIFIED`) and verify CLI launcher interlock (`TASK012E5C-LAUNCHER`: `PASS` readiness; 10 MB neutrality run pending) |
| 11 | `e6923f2` | `TASK012F` | Reconcile `TASK012A`–`TASK012E5C` research history and artifact provenance manifest (`PASS`) |
| 12 | `98a81ee` | `TASK012E5D` | Verify Option 2 fixed 64 MiB PPMd R4 neutrality at 10 MB (`PASS — OPTION 2 NEUTRALITY VERIFIED`) |
| 13 | `227573b` | `TASK012E5D` (docs) | Record `TASK012E5D` commit hash `98a81ee` in manifest (`PASS`) |
| 14 | `94008c5` | `TASK012E6` | Verify official `cmix-neif 2.0` source equivalence (`607/607` files) and complete architecture gap audit (`PASS`) |
| 15 | `cfb7240` | `TASK012E6R` | Independent review, gap-matrix CSV repair, manifest reconciliation, and official release artifact retention (`PASS`) |
| 16 | `8d9347d` | `TASK012E6R` (docs) | Record `TASK012E6R` commit hash `cfb7240` in manifest (`PASS`) |
| 17 | `844c233` | `TASK012E7` (Phase B) | Audit PPMd dynamic paging and design Option 3 (`PASS`) |
| 18 | `a66b5c3` | `TASK012E7` (Phase C/D) | Implement Option 3 (`ppmd_option3.patch`) and verify `dyn_setze()` resize test (`PASS`) |
| 19 | `5bde3f4` | `TASK012E7` (Phase E) | Validate Option 3 at 10 MB (`PASS`) and 16 MB boundary (`PASS_WITH_QUALIFICATIONS`, `dyn_wechsel=0` stop) |
| 20 | `438b487` | `TASK012E7` (docs) | Record `TASK012E7` commit hash `5bde3f4` in manifest (`PASS`) |
| 21 | `ff8725c` | `TASK012E8` (Phase B) | Add 16 MB Option 3 hold-time postmortem (`PASS`) |
| 22 | `732ad7f` | `TASK012E8` (diag) | Add isolated `ppmd_option3_diag_trace.patch` (`5,552` B) and fail-closed launcher (`PASS`) |
| 23 | `30a9a39` | `TASK012E8` (final) | Prove `eligible` at `dyn_uhr=3,081,472` (`dyn_halt_bytes=6,872,320` at 16 MB); `BLOCKED` on `<=17 MB` cap (needs `~18.44 MB` / `19 MB`) |
| 24 | `16a20f9` | `TASK012E8` (docs) | Record `TASK012E8` commit hash `30a9a39` in manifest (`PASS`) |
| 25 | `da788d4` | `TASK012E9` (Phase A/B) | Record 19 MB `enwik8` fixture provenance (`04a89cc4...`) and asset verification (`PASS`) |
| 26 | `a237960` | `TASK012E9` (Phase C/D) | Observe live `64 -> 128 MiB` `dyn_setze()` resize at `dyn_uhr=11,470,336` and prove `Option 3 == Option 2` archive neutrality (`PASS`) |
| 27 | `f9694ed` | `TASK014E` | Production BITLSTM architecture decision & reset-policy design gate; selected Path C + Path A and P0/P1/P2 (`PASS`) |
| 28 | `5139b7f` | `TASK014F` | Production BITLSTM reset-policy integration (`prod_bitlstm_reset_policy.patch`) and `enwik9` `35 MB` encoder screen (`SCREEN PASS`: P1 & P2 `-1,017 B` vs P0) |
| 29 | `ae7725c` | `TASK014G` | Full `enwik9` qualification preflight & runner/resource feasibility (`BLOCKED — INFRASTRUCTURE NOT AVAILABLE`: 0 self-hosted runners, 6h GH limit, local WSL 9.7 GiB RAM) |
| 30 | `exp/task014h-provisioning-decision` | `TASK014H` | Production infrastructure provisioning decision package (Hetzner/AWS/GCP pricing, runtime/memory/cost models, spending controls, qualification runbook; `READY FOR OWNER PROVISIONING DECISION`) |
| 31 | `exp/task015a-prod-fw12` | `TASK015A` | Production FastWeights expansion (`prod_fastweights_range.patch`, zero fuzz) on `P2` at `35 MB` (`49006631902`): `FWK=8` `-958 B` (`-1,975 B` vs `P0`, `2/2` det), `FWK=12` `-1,069 B` (`-2,086 B` / `-0.03610%` vs `P0`, `2/2` det), `0` swap, zero RSS overhead (`PASS`) |

---

## 2. Externally Retained Artifacts (Not Committed to Git)

Binaries, `.c5` model weights, benchmark fixtures, `.cmix` archives, restored `.dat` files, and large runtime telemetry directories are retained externally in WSL under `/root/`:

| Category | Path | Size (Bytes) | SHA-256 |
|---|---|---|---|
| Fixture (100 KB) | `/root/benchmark/enwik8_100kb.dat` | `100,000` | `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` |
| Fixture (1 MB) | `/root/benchmark/enwik8_1mb.dat` | `1,000,000` | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` |
| Fixture (4 MB) | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/enwik8_4mb_prefix.dat` | `4,000,000` | `9f9ca3a41e2b87a0...` (see `TASK012D1_INTEGRITY_MANIFEST.md`) |
| Fixture (10 MB) | `/root/benchmark/enwik8_10mb.dat` | `10,000,000` | `5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97` |
| Weights (`.c5`) | `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |
| Binary (R4) | `/root/cmix-neif-2.0-neural-stage3-alpha05/cmix_neural_r4` | `499,896` | `450293fa105bd592a455630730173eb564c8839e3b7c7a839d51e3e13866880d` |
| Binary (R4 PPMd64) | `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64/cmix_neural_r4` | `499,896` | `4d11f5b6914e435d1a7ab3a83cc8d0637ec84ccdd55f4ce57e170dc0049a2e1f` |
| Binary (R1 diag) | `/root/cmix-neif-2.0-neural-stage2-validation/cmix_neural_r1_diag` | `443,320` | `e48c4b7b6ed8172adaf17b2d66a9fc1741a5370f598f5f412608e7d1383f8cd6` |
| Binary (R2 diag) | `/root/cmix-neif-2.0-neural-stage2-validation/cmix_neural_r2_diag` | `455,800` | `b0f66c74532644aea9513e6af307286ef7224c05170903f526773307c173d5e8` |
| Archive (R2 4 MB) | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/4mb_r2_clean_comp/4mb_r2.cmix` | `484,496` | `2da2fb3f661104c233d9a41ef42f91ef7a7068e2549b8c261b50804add1cfcf9` |
| Archive (R1 10 MB) | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r1_clean_comp1/r1.cmix` | `1,204,847` | `4784e4787e6f2250bc828d73094116f61a7f99e118040188ece32a74a7cf1e49` |
| Archive (R2 10 MB) | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r2_clean_comp1/r2.cmix` | `1,201,592` | `b41b89cce0b68a8bd3c127240e34705755f3c472297a6784aa607cad06e33155` |
| Archive (R4 100 KB) | `/root/cmix-neif-2.0-neural-stage3-alpha05-validation/results_012e4b/r4_100kb_comp1/r4_100kb_1.cmix` | `13,262` | `f13658a2a063017f7c9679987e4e218b6b699d5fc22a08b33256d1c67f4e277a` |
| Archive (R4 1 MB) | `/root/cmix-neif-2.0-neural-stage3-alpha05-validation/results_012e4b/r4_1mb_comp1/r4_1mb_1.cmix` | `119,427` | `2d6936b69321702f68600663083238322398d09e60814576b91257c5de4adacd` |
| Archive (R4 4 MB) | `/root/cmix-neif-2.0-neural-stage3-alpha05-validation/results_012e4c_4mb/r4_4mb_comp1/r4_4mb_1.cmix` | `483,660` | `0d8678888bbd8920bb56135ee17675fe3bb24ce22e5845a87aa114f158c6046d` |
| Archive (R4 10 MB) | `/root/cmix-neif-2.0-neural-stage3-alpha05-validation/results_012e4d_10mb/r4_10mb_comp1/r4_10mb_1.cmix` | `1,199,838` | `a0f5486a07a146456341468a851c23b1d253012853d85a812fded8f13b32c453` |
| Archive (R4 PPMd64 10 MB Comp 1) | `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5d_10mb/r4_ppmd64_10mb_comp1_run2/r4_ppmd64_10mb_1.cmix` | `1,199,838` | `a0f5486a07a146456341468a851c23b1d253012853d85a812fded8f13b32c453` |
| Archive (R4 PPMd64 10 MB Comp 2) | `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5d_10mb/r4_ppmd64_10mb_comp2/r4_ppmd64_10mb_2.cmix` | `1,199,838` | `a0f5486a07a146456341468a851c23b1d253012853d85a812fded8f13b32c453` |
| Restored (R4 PPMd64 10 MB Dec) | `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5d_10mb/r4_ppmd64_10mb_dec_run3/r4_ppmd64_10mb_restored.dat` | `10,000,000` | `5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97` |
| Official Release Tarball | `https://marwoelk.de/cmix-neif-2.0/cmix-neif-2.0.tar.gz` (verified byte-identical to `/root/cmix-neif-2.0-src/`) | `7,391,039` | `62da32b97f9909ce5f2d4988a84e1b9cfbff4c9947538cbc6659a2915b024874` |
| Official `SHA256SUMS` (retained) | `/root/research/references/cmix-neif-2.0-official/SHA256SUMS` | `310` | `55b7f6aee9b33399be19b1696e7ff8a43542ad9b89a6401e157d1326f4a8a381` |
| Official `entry.env` (retained) | `/root/research/references/cmix-neif-2.0-official/entry.env` | `288` | `9a6fe49c9473b80dfa1eda04afcb7cff51991111f5c15be5774826d752caddf7` |
| Official `comp9` (retained, unexecuted) | `/root/research/references/cmix-neif-2.0-official/comp9` | `4,042,564` | `976bf2d309707ab555e0c92720da5508ff0e5e6b846fc7082234262b06767f82` |
| Official `archive9` (retained, unexecuted) | `/root/research/references/cmix-neif-2.0-official/archive9` | `89,346,392` | `88dd7087404122d010261e6855afd88875d34dde1f0539377d3e832fc0f6b3fd` |
| Fixture (16 MB) | `/root/benchmark/enwik8_16mb.dat` | `16,000,000` | `34a534bfbe0b9c9ea5c57cb335a99f0125e8e7918e06af420e4505a348ac5ad8` |
| Binary (R4 Option 3) | `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd-option3/cmix_neural_r4` | `500,664` | `8187831db3dd1ddfd34b2b86eb406b2894b757bb2ff92b35a75713a6e0a8e63f` |
| Archive (R4 Opt3 10 MB) | `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd-option3-validation/r4_opt3_10mb_comp_run2/r4_opt3_10mb.cmix` | `1,199,838` | `a0f5486a07a146456341468a851c23b1d253012853d85a812fded8f13b32c453` |
| Restored (R4 Opt3 10 MB) | `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd-option3-validation/r4_opt3_10mb_dec/r4_opt3_10mb_restored.dat` | `10,000,000` | `5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97` |
| Archive (R4 Opt3 16 MB) | `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd-option3-validation/r4_opt3_16mb_comp1/r4_opt3_16mb_1.cmix` | `1,913,318` | `abdb288c05b2676384ff7abbdd2c50b130b007fb01b41069b9b853180899c7e1` |
| Binary (R4 Option 3 Diag) | `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd-option3-diag/cmix_neural_r4` | `501,816` | `1652b63e257922512a85bc70b0c909f48727633289d6351e4b4935128830d7e4` |
| Archive (R4 Opt3 Diag 16 MB) | `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd-option3-validation/results_012e8/r4_opt3_16mb_diag/r4_opt3_16mb_diag.cmix` | `1,913,318` | `abdb288c05b2676384ff7abbdd2c50b130b007fb01b41069b9b853180899c7e1` |
| Fixture (19 MB) | `/root/benchmark/enwik8_19mb.dat` | `19,000,000` | `04a89cc497fadef087616893d4d7f496cb143e60acf24ba4341527b3812b0998` |
| Archive (R4 Opt3 19 MB Comp 1/2 & Opt2 Ctrl) | `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd-option3-validation/results_012e9/r4_opt3_19mb_comp1/r4_opt3_19mb_1.cmix` | `2,266,554` | `721b75e943ac8499bfef4f43180253d1ecdff7ac6a085affc45742ef8246c462` |
| Restored (R4 Opt3 19 MB Dec) | `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd-option3-validation/results_012e9/r4_opt3_19mb_dec/r4_opt3_19mb_restored.dat` | `19,000,000` | `04a89cc497fadef087616893d4d7f496cb143e60acf24ba4341527b3812b0998` |

---

## 3. Deferred / Out-of-Scope Files

- **Pre-`TASK012A` files in `E:\compress\competitive_architecture_research\`:** `01_COMPETITIVE_LANDSCAPE.md` through `10_NEXT_PHASE_PLAN.md`, `EXP_1B_*`, `SPRINT_0A_*`, `SPRINT_1A_*`, `TASK008_*`, `TASK009A_*`, `TASK010_*`, `TASK011_*`, `PROVENANCE_LEDGER.md`, `LONG_HORIZON_RESEARCH_OPPORTUNITY_LEDGER.md`, `README.md`, `REPRODUCIBILITY_CHECKLIST.md`, `build_logs/`, `scripts/` (non-`neif2` Windows/FX2 scripts), and `sources/`. Left untouched in `E:\compress`.
- **Post-`TASK012E5C` files (`TASK013A`):** `TASK013A_COMPETITIVE_ARCHITECTURE_RECONSTRUCTION.md`, `TASK013A_R4_VS_COMPETITIVE_ARCHITECTURES.md`, `TASK013A_REPRODUCTION_CANDIDATES_AND_RESOURCE_ASSESSMENT.md`, `TASK013A_SOURCE_EVIDENCE.csv`. Deferred outside `TASK012A`–`TASK012E6R` scope.
- **Transient/large logs & raw run subdirectories:** `build_*.log`, `mem_timeline.csv`, `smaps_snapshots.json`, `run_summary.json`, `TASK012*_SUMMARY.json`, `ppm.page`, `.dict`, `*.cmix.temp`. Retained externally in WSL validation directories.
- **`TASK013`–`TASK013E-R2` deliverables (`research/neif2-task012-history`):** `TASK013_GATE_Z3_ARCHITECTURE_ASSESSMENT.md`, `TASK013B_R5A_PREIMPLEMENTATION_ADVERSARIAL_REVIEW.md`, `TASK013C_Z3_SYNTHETIC_RETRIEVAL_VALIDATION.md`, `TASK013D_RAW_XML_TITLE_EXTRACTION_DESIGN_AND_VALIDATION.md`, `TASK013E_R1_REMOTE_R4_100KB_QUALIFICATION.md`, `TASK013E_R2_REMOTE_R4_1MB_QUALIFICATION.md`, plus `task013c_z3_validation/`, `task013d_raw_xml_title_validation/`, and `scripts/ci/`.
- **`TASK014A` deliverables (Ex-Girlfriend 2.0 differential & roadmap):** `TASK014A_EX_GIRLFRIEND2_SOURCE_DIFFERENTIAL.md`, `TASK014A_INNOVATION_TO_REPRODUCTION_MATRIX.csv`, `TASK014A_SEMCACHE_RESOURCE_MODEL.md`, `TASK014A_ABLATION_EVIDENCE_AUDIT.md`, `TASK014A_RESOURCE_PARETO_AND_EXPERIMENT_ROADMAP.md`, `TASK014A_SOURCE_PROVENANCE_AND_LICENSE_AUDIT.md`, `TASK014A_REPRODUCIBILITY_MANIFEST.md`.
- **`TASK014B` (`8d9486b244e09a45f47a0645e79af513570aa85e`, `PASS`):** Isolated `neural_bitlstm_persist.patch` (`-DNEURAL_BITLSTM_PERSIST_STATE=1`, LF SHA-256 `8f8c5d21...`), lifecycle audit, and remote R4 ablations at 100 KB (`+4 B`, `47642842247`), 1 MB (`+16 B`, `47643155313`), and 10 MB (`+170 B`, `47643162632`, `2/2` deterministic, lossless). Deliverables: `TASK014B_BITLSTM_STATE_LIFECYCLE_AUDIT.md`, `TASK014B_PERSISTENT_STATE_IMPLEMENTATION_REPORT.md`, `TASK014B_REMOTE_ABLATION_RESULTS.md`, `TASK014B_RAW_RESULTS.csv`, `TASK014B_REPRODUCIBILITY_MANIFEST.md`, `TASK014B_INDEPENDENT_REVIEW.md`.
- **`TASK014C` (`e8b2b3cd29d2e8ed123c518dbba67433e9011a62`, `PASS`):** 19 MB R4 stability gate (`47662893066`, `+315 B` saved, `16.58 B/MB`, `2/2` deterministic, lossless, `0` swap). Deliverables: `TASK014C_19MB_ABLATION_RESULTS.md`, `TASK014C_RAW_RESULTS.csv`, `TASK014C_REPRODUCIBILITY_MANIFEST.md`, `TASK014C_INDEPENDENT_REVIEW.md`.
- **`TASK014D` (`exp/task014d-full-e-pipeline`, `NO-GO` at Phase 4):** Full official `-e` (`comp9` -> `archive9`) source reconstruction and integration gate. Documented `enwik9`-hardcoded preprocessing (`dict_derive`, `split4Comp`/`split4Decomp`, `reorder`) and `AUX_BUILD=0` vs R4 macro/slot/alpha mismatch blocking direct `-e` testing in `TASK014D`. Deliverables: `TASK014D_FULL_PIPELINE_ENTRYPOINT_AUDIT.md`, `TASK014D_PRODUCTION_CONFIGURATION_MATRIX.csv`, `TASK014D_BITLSTM_PRODUCTION_LIFECYCLE_AUDIT.md`, `TASK014D_END_TO_END_TEST_DESIGN.md`, `TASK014D_BUILD_AND_RESOURCE_FEASIBILITY.md`, `TASK014D_REPRODUCIBILITY_MANIFEST.md`, `TASK014D_INDEPENDENT_REVIEW.md`.
- **`TASK014E` (`f9694eda01c47b21741586d0c9d54ade45a84e5a`, `PASS`):** Production BITLSTM architecture decision and reset-policy design gate. Selected Path C + Path A (preserve `comp9` `AUX_BUILD=0`, keep R4 separate, compare P0/P1/P2 via `enwik9` preprocessing + `CMX_STOP_AT` screen). Deliverables: `TASK014E_BITLSTM_SLOT_LIFECYCLE_AUDIT.md`, `TASK014E_EXGIRLFRIEND_PRODUCTION_COMPARISON.md`, `TASK014E_ARCHITECTURE_DECISION_RECORD.md`, `TASK014E_RESET_POLICY_SPECIFICATION.md`, `TASK014E_SCREENING_AND_QUALIFICATION_DESIGN.md`, `TASK014E_INDEPENDENT_REVIEW.md`.
- **`TASK014F` (`exp/task014f-production-bitlstm-screen`, `SCREEN PASS` — `131cdb7f3226b68e3d2ec8555a37d171c36970b7` + review closure):** Production BITLSTM reset-policy integration (`prod_bitlstm_reset_policy.patch`, `prod_screen_diag.patch`) and remote `enwik9` `coder_stream.bin` (`501,062,281` B) encoder screening (`CMX_STOP_AT=35000000`, CI run `48013478423`). Both `prod_p1` and `prod_p2` saved `1,017` bytes vs `prod_p0` (`5,778,717` -> `5,777,700` B, `-0.01760%`, `2/2` deterministic, `0` swap, `~9.75 GiB` RSS), with distinct post-`slot 0 -> 1` SHA-256 digests (`da1c4f6b...` vs `742836de...`). Recommends `prod_p2` (with `prod_p1` if runner capacity allows) for separate full `enwik9` qualification on a `>= 16-32 GiB` non-6h-limited runner. Deliverables: `TASK014F_OWNER_DECISIONS.md`, `TASK014F_CMX_STOP_AT_SOURCE_AUDIT.md`, `TASK014F_PRODUCTION_RESET_POLICY_IMPLEMENTATION.md`, `TASK014F_P0_P1_P2_CONFIGURATION_MATRIX.csv`, `TASK014F_FULL_ENWIK9_PREPROCESSING_MANIFEST.md`, `TASK014F_SLOT_TRANSITION_AND_RESET_TRACE.md`, `TASK014F_RESOURCE_AND_RUNTIME_REPORT.md`, `TASK014F_ENCODER_SCREEN_RAW_RESULTS.csv`, `TASK014F_ENCODER_SCREEN_RESULTS.md`, `TASK014F_REPRODUCIBILITY_MANIFEST.md`, `TASK014F_INDEPENDENT_REVIEW.md`.
