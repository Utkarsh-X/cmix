# TASK015D — Reproducibility Manifest

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK015D` — Brainfreeze FWK12 Transfer and Controlled Ablation  
**Repository:** `https://github.com/Utkarsh-X/cmix`  
**Feature Branch:** `exp/task015d-brainfreeze-fwk12`  
**Untouched Canonical Branches:** `master` (`d093f0cae2017a62aaa4c9ba4ca493e16dda8591`), `research/neif2-task012-history` (`11c4f302ef24790fa119f0dcef3a9c09c2526cce`)

---

## 1. Pinned Source & Patch Provenance

| Item | Identity / SHA-256 |
|---|---|
| Workflow commit SHA | `c78adc52418261a2100148f525300338b0c419ef` |
| Pinned `RileyLeff/cmix-neif-brainfreeze` (`v1.0`) | `d4a1b800d38d66d0ed4509bd6e55ef8bd1553345` |
| `bf_weights.bin` SHA-256 | `06e64067bbbf113f0c4b547074ed54b9373f228bb62f6a73b603cbeac83a5508` |
| `bf_screen_hook.patch` LF SHA-256 (`4,490` B) | `de5721be04de7b12ed6ac85a7094b06b3e2f57aac95d8f919e268bd2ec64192f` |
| `bf_fwk_range.patch` LF SHA-256 (`3,991` B) | `309abb733cf7bb39bf544fe93bdb44670f676815eff25d3bdda6cabae50eed28` |
| Pinned `cmix-neif-2.0` commit | `35d1957a5074db802fc134126afc77b76d931761` |
| Frozen `prod_p2_fw12` binary SHA-256 | `9ce34ba9a59223c9e9d2cb4e568d5193eceee35fe9eaeb25f9b39ef598d6ecb2` |

---

## 2. Corpus & Built Binary Digests

| Artifact | Size (bytes) | SHA-256 |
|---|---:|---|
| Canonical `enwik9` | `1,000,000,000` | `159b85351e5f76e60cbe32e04c677847a9ecba3adc79addab6f4c6c7aa3744bc` |
| `coder_stream.bin` | `501,062,281` | `c35d3073eeba70f22a2e08a50202b53eb95466e3e9f1f2702f6f9b3f96fd8718` |
| `brainfreeze_fw4` `comp9` binary (`BF_FWK=4`) | — | `f6ab2af9b38b74df5dcaf9853cc1ae95c9fba98fa680737e0ec92b754d6fda1d` |
| `brainfreeze_fw12` `comp9` binary (`BF_FWK=12`) | — | `1494dffa69f0b52994048f5e998097a6445dd4e1cfa94c9bfaf5224a4e37aa28` |

---

## 3. GitHub Actions Runs

| Phase | Run ID | URL |
|---|---|---|
| Phase 2 (`brainfreeze_fw4` `35 MB` reproduction) | `49253125006` | `https://github.com/Utkarsh-X/cmix/actions/runs/49253125006` |
| Phase 3a (`brainfreeze_fw12` `10 MB` pilot) | `49292335836` | `https://github.com/Utkarsh-X/cmix/actions/runs/49292335836` |
| Phase 3b (`brainfreeze_fw12` `35 MB` 2-repeat ablation) | `49301139160` | `https://github.com/Utkarsh-X/cmix/actions/runs/49301139160` |

All raw telemetry (`telemetry.json`, `runner_env.json`, `provenance.json`, `stderr_comp.txt`, `aggregate_report.json`) was downloaded and verified locally against `TASK015D_RAW_RESULTS.csv`.
