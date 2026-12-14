# TASK015C — Reproducibility Manifest

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK015C` — Brainfreeze v1.0 Reproduction and Controlled Head-to-Head Screen  
**Repository:** `https://github.com/Utkarsh-X/cmix`  
**Feature Branch:** `exp/task015c-brainfreeze-screen`  
**Base Research Branch:** `research/neif2-task012-history` at `11c4f302ef24790fa119f0dcef3a9c09c2526cce`  
**Untouched Canonical Branches:** `master` (`d093f0cae2017a62aaa4c9ba4ca493e16dda8591`), `research/neif2-task012-history` (`11c4f302ef24790fa119f0dcef3a9c09c2526cce`)

---

## 1. Pinned Source & Patch Provenance

| Item | Identity / SHA-256 |
|---|---|
| Workflow commit SHA | `1c2470773fc5779bfc3d70db03a6909cdd5f493d` |
| Pinned `cmix-neif-2.0` commit | `35d1957a5074db802fc134126afc77b76d931761` |
| Pinned `cmix-neif-2.0` tarball SHA-256 | `62da32b97f9909ce5f2d4988a84e1b9cfbff4c9947538cbc6659a2915b024874` |
| Pinned `RileyLeff/cmix-neif-brainfreeze` (`v1.0`) | `d4a1b800d38d66d0ed4509bd6e55ef8bd1553345` |
| `bf_weights.bin` SHA-256 | `06e64067bbbf113f0c4b547074ed54b9373f228bb62f6a73b603cbeac83a5508` |
| `bf_screen_hook.patch` LF SHA-256 (`4,490` B) | `de5721be04de7b12ed6ac85a7094b06b3e2f57aac95d8f919e268bd2ec64192f` |
| `prod_bitlstm_reset_policy.patch` LF SHA-256 | `d17d15b3f58ed5a42f928064ea1bf612d6af19c29caa08af01bdc7ab9250995f` |
| `prod_fastweights_range.patch` LF SHA-256 | `1a48ae0189f993c99b3e4deb7464988f353d0cc596fba1a2e443fc22f934523b` |
| `prod_screen_diag.patch` LF SHA-256 | `be8c5044faee6e66a5304817516501329a5fead26236255cc405da80272e7417` |

---

## 2. Corpus & Binary Digests

| Artifact | Size (bytes) | SHA-256 |
|---|---:|---|
| Canonical `enwik9` | `1,000,000,000` | `159b85351e5f76e60cbe32e04c677847a9ecba3adc79addab6f4c6c7aa3744bc` |
| `coder_stream.bin` | `501,062,281` | `c35d3073eeba70f22a2e08a50202b53eb95466e3e9f1f2702f6f9b3f96fd8718` |
| `brainfreeze_v1` `comp9` binary | — | `f6ab2af9b38b74df5dcaf9853cc1ae95c9fba98fa680737e0ec92b754d6fda1d` |
| `prod_p2_fw12` `comp9` binary | — | `9ce34ba9a59223c9e9d2cb4e568d5193eceee35fe9eaeb25f9b39ef598d6ecb2` |

---

## 3. GitHub Actions Runs

| Phase | Run ID | URL |
|---|---|---|
| Phase 2 (`prep_enwik9` equivalence) | `49156940473` | `https://github.com/Utkarsh-X/cmix/actions/runs/49156940473` |
| Phase 3a (`10 MB` pilot) | `49160709435` | `https://github.com/Utkarsh-X/cmix/actions/runs/49160709435` |
| Phase 3b (`35 MB` head-to-head) | `49165080082` | `https://github.com/Utkarsh-X/cmix/actions/runs/49165080082` |

All raw telemetry (`telemetry.json`, `runner_env.json`, `provenance.json`, `stderr_comp.txt`, `aggregate_report.json`) was downloaded and verified locally against the values reported in `TASK015C_RAW_RESULTS.csv`.
