# TASK013E-R1 — Remote R4 Qualification Pilot (`enwik8` 100 KB)

**Programme:** Hutter Prize — CMIX NEIF 2.0  
**Task:** `TASK013E-R1`  
**Experiment ID:** `neif2-47540402265-1`  
**Workflow Run:** [47540402265](https://github.com/Utkarsh-X/cmix/actions/runs/47540402265)  
**Verdict:** **`PASS — REMOTE INFRASTRUCTURE QUALIFIED AT 100 KB`**  

---

## 1. Preflight Results

- **Repository & Branches:** `Utkarsh-X/cmix`, default branch `master`, research branch `research/neif2-task012-history` fast-forwarded to `183c93a848e626e1b26e60efe677a71b89325e4d` (matching expected HEAD).
- **GitHub CLI & Workflow:** `gh auth status` active (`Utkarsh-X`, scopes `repo`, `workflow`); `NEIF 2.0 Remote Benchmark Matrix` (`ID 442151556`) active; `git diff --stat origin/master..183c93a -- .github/workflows/neif2-benchmark.yml` empty (exact parity between `master` and `research/neif2-task012-history`).
- **CI Scripts Present:** `collect_runner_env.py`, `ci_run_monitor.py`, `aggregate_results.py` verified under `competitive_architecture_research/scripts/ci/`.
- **Variant Selection:** `opt3` in `neif2-benchmark.yml` applies `ppmd_option3.patch` (`10e4c04afd4ac852fd2c9d138382eda2c7e818d7272bdc1942bfd7510ac299aa`).

---

## 2. Workflow Run Metadata

- **Run ID / URL:** `47540402265` — `https://github.com/Utkarsh-X/cmix/actions/runs/47540402265`
- **Branch / Commit SHA:** `research/neif2-task012-history` @ `183c93a848e626e1b26e60efe677a71b89325e4d`
- **Created / Completed (UTC):** `2026-12-05T16:10:04Z` → `2026-12-05T16:13:16Z` (`3m 12s` total)
- *(Operational note: Initial dispatch `47540298448` failed in `prepare` because Windows PowerShell stripped inner double quotes from `--field variants='["opt3"]'`. Re-dispatched cleanly via `gh api` JSON stdin as run `47540402265`.)*

| Job | Status | Started (UTC) | Completed (UTC) | Job URL |
|---|---|---|---|---|
| `prepare` | `success` | `16:10:07Z` | `16:10:13Z` | [145737164457](https://github.com/Utkarsh-X/cmix/actions/runs/47540402265/job/145737164457) |
| `encode (opt3, 1)` | `success` | `16:10:19Z` | `16:11:42Z` | [145737202533](https://github.com/Utkarsh-X/cmix/actions/runs/47540402265/job/145737202533) |
| `encode (opt3, 2)` | `success` | `16:10:14Z` | `16:11:15Z` | [145737202493](https://github.com/Utkarsh-X/cmix/actions/runs/47540402265/job/145737202493) |
| `decode (opt3)` | `success` | `16:11:44Z` | `16:13:03Z` | [145737673673](https://github.com/Utkarsh-X/cmix/actions/runs/47540402265/job/145737673673) |
| `aggregate` | `success` | `16:13:06Z` | `16:13:15Z` | [145738079708](https://github.com/Utkarsh-X/cmix/actions/runs/47540402265/job/145738079708) |

---

## 3. Runner Specifications (`runner_env.json`)

| Spec | `encode (opt3, 1)` | `encode (opt3, 2)` | `decode (opt3)` |
|---|---|---|---|
| **OS / Kernel** | `Ubuntu 24.04` / `7.0.0-1018-aws` | `Ubuntu 24.04` / `7.0.0-1020-azure` | `Ubuntu 24.04` / `7.0.0-1020-azure` |
| **vCPU Allocation** | `4` | `4` | `4` |
| **CPU Model** | `Intel(R) Xeon(R) 6975P-C` | `AMD EPYC 9V74 80-Core Processor` | `Intel(R) Xeon(R) Platinum 8370C @ 2.80GHz` |
| **RAM (`MemTotal` / `MemAvailable`)** | `16,078,380` / `15,119,260 kB` | `16,367,500` / `15,345,032 kB` | `16,366,488` / `15,379,688 kB` |
| **cgroup Memory Limit** | `null` (no cgroup v2 cap) | `null` (no cgroup v2 cap) | `null` (no cgroup v2 cap) |
| **Disk (Total / Free)** | `154.89 GB` / `94.64 GB` | `154.89 GB` / `91.08 GB` | `154.89 GB` / `91.07 GB` |
| **Compiler** | `Ubuntu clang version 18.1.3` | `Ubuntu clang version 18.1.3` | `Ubuntu clang version 18.1.3` |

---

## 4. Artifact Inventory & Independently Computed Hashes

All 21 expected artifacts downloaded cleanly (`aggregate-neif2-47540402265-1`, `enc-opt3-r1`, `enc-opt3-r2`, `dec-opt3`):

| Artifact Path | Size (B) | Independently Computed SHA-256 |
|---|---:|---|
| `enc-opt3-r1/archive.cmix` | `13,262` | `f13658a2a063017f7c9679987e4e218b6b699d5fc22a08b33256d1c67f4e277a` |
| `enc-opt3-r2/archive.cmix` | `13,262` | `f13658a2a063017f7c9679987e4e218b6b699d5fc22a08b33256d1c67f4e277a` |
| `dec-opt3/archive.cmix` | `13,262` | `f13658a2a063017f7c9679987e4e218b6b699d5fc22a08b33256d1c67f4e277a` |
| `dec-opt3/restored.dat` | `100,000` | `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` |
| `enc-opt3-r1/provenance.json` | `1,698` | `998e6c8e6916e253313432450adfdf472219e6e0b04c04f5ecb811bf62efff89` |
| `enc-opt3-r2/provenance.json` | `1,698` | `16e2fbfaa6b5402afed9303cb2408a7d0011f427bf0a5b519df4126efb515281` |
| `dec-opt3/decode_provenance.json` | `532` | `1ceb30bd666eaa2435d3bb1a87c53d0df9a10b4a113a1c4994dc2712f4c5eb6f` |
| `enc-opt3-r1/telemetry.json` | `992` | `850a8a44f0d1a228088a5619bde3bb59018370a4772e03a9c86ca66b1288de3c` |
| `enc-opt3-r2/telemetry.json` | `992` | `f868eb96634bc19206de4893f3187365708835cbbf534d77e7a9153b5eb30cab` |
| `dec-opt3/telemetry_dec.json` | `992` | `a0914d9f3ddebe37cc575c72d99f03eb48ba239071002f0396577cb40087d81e` |
| `aggregate-.../aggregate_report.json` | `9,155` | `311f4434faeaa317c75d799555666c24827d14d54c10dc995aea70dcdd765ca5` |
| `aggregate-.../aggregate_summary.md` | `278` | `d329fb4d37237bf0e171e659da0b2396477e34bb80cdb950512f5a671806c062` |

*(Provenance agreement verified across all 3 runs: `experiment_id = neif2-47540402265-1`, `input_sha256 = 581bee97...`, `binary_sha256 = 4c326ee48f2f3633251261ecf3629471259e016ac0a9a9803e4de6c78bb4b578`, `dictionary_sha256 = 0ab9f2d2...`, `weights_sha256 = 729694cb...`, and all 8 patch SHA-256s.)*

---

## 5–7. Compression Repeat, Independent Decompression & Resource Measurements

| Metric | Repeat 1 (`enc-opt3-r1`) | Repeat 2 (`enc-opt3-r2`) | Decode (`dec-opt3`) |
|---|---:|---:|---:|
| **Exit status** | `0` (`normal_exit`) | `0` (`normal_exit`) | `0` (`normal_exit`) |
| **Output bytes** | `13,262` | `13,262` | `100,000` |
| **Output SHA-256** | `f13658a2a063017f7c9679987e4e218b6b699d5fc22a08b33256d1c67f4e277a` | `f13658a2a063017f7c9679987e4e218b6b699d5fc22a08b33256d1c67f4e277a` | `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` |
| **Peak `VmRSS`** | `4,389,152 KiB` | `4,389,204 KiB` | `4,393,856 KiB` |
| **Peak `RssShmem`** | `65,544 KiB` (`64 MiB`) | `65,544 KiB` (`64 MiB`) | `65,544 KiB` (`64 MiB`) |
| **Peak `VmSwap`** | `0 KiB` | `0 KiB` | `0 KiB` |
| **System swap delta** | `0 / 0` (`pswpin/out`) | `0 / 0` (`pswpin/out`) | `0 / 0` (`pswpin/out`) |
| **Wall time** | `31.107 s` | `22.087 s` | `37.165 s` |
| **Major faults** | `1` (`time -v: 0`) | `1` (`time -v: 0`) | `1` (`time -v: 0`) |

- **Cross-architecture determinism:** Repeat 1 ran on `Intel Xeon 6975P-C` (AWS) and Repeat 2 ran on `AMD EPYC 9V74` (Azure), producing byte-identical `13,262`-byte archives (`f13658a2...`).
- **PPMd trace:** All 3 runs reported identical `[PPMD_TRACE] start rahmen=16384 puf_bytes=67108864 hilfs=1 klemme_kib=6815744` and `schluss dyn_uhr=55552 fehlgriff=267 dyn_wechsel=0`.

---

## 8. Aggregate Report Verdict

`aggregate_summary.md` reported **`PASS`** (`2/2` repeats deterministic, `lossless = True`, max `VmRSS = 4,393,856 KiB`, max `RssShmem = 65,544 KiB`, process/system swap `0 / 0`).

---

## 9. Limitations & Operational Notes

1. `actions/checkout@v4` and `actions/upload-artifact@v4` emit a Node.js 20 deprecation warning (forced to Node.js 24 by GitHub runner).
2. `ppmpage_allocated_bytes` was `0` at `100 KB` because `55,552` tokens fit inside the initial `64 MiB` `RssShmem` pool without dirty writeback.
3. No `1 MB` or `10 MB` experiments were launched in this task per Section 10 stop condition.

---

## 10. Final Qualification Verdict

**`PASS — REMOTE INFRASTRUCTURE QUALIFIED AT 100 KB`**  
All 12 independent verification checks passed with complete provenance, cross-runner determinism, lossless recovery, and zero swap.
