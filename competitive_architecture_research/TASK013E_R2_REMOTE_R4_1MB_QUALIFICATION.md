# TASK013E-R2 — Remote R4 Qualification at 1 MB (`enwik8`)

**Programme:** Hutter Prize — CMIX NEIF 2.0  
**Task:** `TASK013E-R2`  
**Experiment ID:** `neif2-47542765464-1`  
**Workflow Run:** [47542765464](https://github.com/Utkarsh-X/cmix/actions/runs/47542765464)  
**Verdict:** **`PASS`** *(Deterministic 1 MB archives across independent AMD/Intel runners, independently verified lossless 1,000,000-byte recovery, complete provenance, valid telemetry, zero swap.)*

---

## 1. Preflight Results

- **Auth & Repo:** `gh auth status` active (`Utkarsh-X`, scopes `repo`, `workflow`); `Utkarsh-X/cmix` (`defaultBranchRef: master`).
- **Branch & Commit:** `research/neif2-task012-history` at `021f9cd854918eaaf148692d68eedc707f58dbd8` (clean working tree; [TASK013E_R1_REMOTE_R4_100KB_QUALIFICATION.md](file:///E:/compress-neif2-task012-history/competitive_architecture_research/TASK013E_R1_REMOTE_R4_100KB_QUALIFICATION.md) present and pushed).
- **Workflow & Scripts Integrity:** `git diff --stat 183c93a..HEAD -- .github/workflows/neif2-benchmark.yml competitive_architecture_research/scripts/ci/` empty (unchanged since R1). `1,000,000` is within `[1, 100000000]`; `opt3` applies `ppmd_option3.patch`; canonical `enwik8` is verified against `2b49720ec4d78c3c9fabaee6e4179a5e997302b3a70029f30f2d582218c024a8` prior to slicing.

---

## 2. Workflow Run Metadata

- **Run ID / URL:** `47542765464` — `https://github.com/Utkarsh-X/cmix/actions/runs/47542765464`
- **Commit SHA Used:** `021f9cd854918eaaf148692d68eedc707f58dbd8` (`research/neif2-task012-history`)
- **Dispatched Inputs:** `prefix_bytes=1000000`, `variants=["opt3"]`, `repeats=2`, `run_decode=true` (submitted via `gh api` JSON stdin)
- **Created / Completed (UTC):** `2026-12-05T16:33:59Z` → `2026-12-05T16:43:58Z` (`9m 59s` total)

| Job | Status | Started (UTC) | Completed (UTC) | Job URL |
|---|---|---|---|---|
| `prepare` | `success` | `16:34:02Z` | `16:34:11Z` | [145744526113](https://github.com/Utkarsh-X/cmix/actions/runs/47542765464/job/145744526113) |
| `encode (opt3, 1)` | `success` | `16:34:12Z` | `16:37:35Z` | [145744577156](https://github.com/Utkarsh-X/cmix/actions/runs/47542765464/job/145744577156) |
| `encode (opt3, 2)` | `success` | `16:34:12Z` | `16:39:34Z` | [145744577084](https://github.com/Utkarsh-X/cmix/actions/runs/47542765464/job/145744577084) |
| `decode (opt3)` | `success` | `16:39:36Z` | `16:43:49Z` | [145746198075](https://github.com/Utkarsh-X/cmix/actions/runs/47542765464/job/145746198075) |
| `aggregate` | `success` | `16:43:51Z` | `16:43:58Z` | [145747436229](https://github.com/Utkarsh-X/cmix/actions/runs/47542765464/job/145747436229) |

---

## 3. Runner Specifications (`runner_env.json`)

| Spec | `encode (opt3, 1)` | `encode (opt3, 2)` | `decode (opt3)` |
|---|---|---|---|
| **OS / Kernel** | `Ubuntu 24.04` / `7.0.0-1020-azure` | `Ubuntu 24.04` / `7.0.0-1018-aws` | `Ubuntu 24.04` / `7.0.0-1020-azure` |
| **vCPU Allocation** | `4` | `4` | `4` |
| **CPU Model** | `AMD EPYC 9V45 96-Core Processor` | `Intel(R) Xeon(R) 6975P-C` | `AMD EPYC 9V74 80-Core Processor` |
| **RAM (`MemTotal` / `MemAvailable`)** | `16,367,500` / `15,299,648 kB` | `16,078,392` / `15,092,836 kB` | `16,367,500` / `15,326,000 kB` |
| **cgroup Memory Limit** | `null` (no cgroup v2 cap) | `null` (no cgroup v2 cap) | `null` (no cgroup v2 cap) |
| **Disk (Total / Free)** | `154.89 GB` / `91.08 GB` | `154.89 GB` / `94.64 GB` | `154.89 GB` / `91.07 GB` |
| **Compiler** | `Ubuntu clang version 18.1.3` | `Ubuntu clang version 18.1.3` | `Ubuntu clang version 18.1.3` |

---

## 4. Artifact Inventory & Independently Computed Hashes

All 21 expected artifacts downloaded cleanly (`aggregate-neif2-47542765464-1`, `enc-opt3-r1`, `enc-opt3-r2`, `dec-opt3`):

| Artifact Path | Size (B) | Independently Computed SHA-256 |
|---|---:|---|
| `enc-opt3-r1/archive.cmix` | `119,427` | `2d6936b69321702f68600663083238322398d09e60814576b91257c5de4adacd` |
| `enc-opt3-r2/archive.cmix` | `119,427` | `2d6936b69321702f68600663083238322398d09e60814576b91257c5de4adacd` |
| `dec-opt3/archive.cmix` | `119,427` | `2d6936b69321702f68600663083238322398d09e60814576b91257c5de4adacd` |
| `dec-opt3/restored.dat` | `1,000,000` | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` |
| `enc-opt3-r1/provenance.json` | `1,700` | `5d6f799d37edb847973c7439459e319889ef66e9140b0743280af79b35b3792c` |
| `enc-opt3-r2/provenance.json` | `1,700` | `7e5abfa0f40e78fc049edf3eac76116874281962c0037d6ff9b89d049a786eec` |
| `dec-opt3/decode_provenance.json` | `533` | `5046298f4750a4347504e335c649b9717a4ec453c25257c82813f030f2f61578` |
| `enc-opt3-r1/telemetry.json` | `996` | `f0d69b964e9c41e1383b5c3324c2f290b6f1650dab8b53477703981b1ccdb7e2` |
| `enc-opt3-r2/telemetry.json` | `996` | `53bf79af18589ff27d7f85005e173199f4981c9d6565b9914a188a810d524c50` |
| `dec-opt3/telemetry_dec.json` | `996` | `06bd21fbbd9cc33e7497bdd93980e266c3c0179ff246ae7c5defe219a6134ffc` |
| `aggregate-.../aggregate_report.json` | `9,173` | `d5ca02e76b9015f22677c19e13f0d6824645911bed159ff9482301e7b530840c` |
| `aggregate-.../aggregate_summary.md` | `278` | `9e6d3274a436a0231929fe1314de4af02b54088ae26f7b690678ff649d546264` |

*(Provenance agreement verified across all 3 runs: `experiment_id = neif2-47542765464-1`, `input_sha256 = 369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad`, `binary_sha256 = 4c326ee48f2f3633251261ecf3629471259e016ac0a9a9803e4de6c78bb4b578`, `dictionary_sha256 = 0ab9f2d2...`, `weights_sha256 = 729694cb...`, and all 8 patch SHA-256s.)*

---

## 5. Compression Repeat, Independent Decompression & Resource Measurements

| Metric | Repeat 1 (`enc-opt3-r1`) | Repeat 2 (`enc-opt3-r2`) | Decode (`dec-opt3`) |
|---|---:|---:|---:|
| **Exit status** | `0` (`normal_exit`) | `0` (`normal_exit`) | `0` (`normal_exit`) |
| **Output bytes** | `119,427` | `119,427` | `1,000,000` |
| **Output SHA-256** | `2d6936b6...e4adacd` | `2d6936b6...e4adacd` | `369b6889...9552cad` |
| **Peak `VmRSS`** | `5,536,060 KiB` (`5.280 GiB`) | `5,536,660 KiB` (`5.280 GiB`) | `5,538,972 KiB` (`5.282 GiB`) |
| **Peak `RssShmem`** | `65,544 KiB` (`64 MiB`) | `65,544 KiB` (`64 MiB`) | `65,544 KiB` (`64 MiB`) |
| **Peak `VmSwap`** | `0 KiB` | `0 KiB` | `0 KiB` |
| **System swap delta** | `0 / 0` (`pswpin/out`, `0` pages) | `0 / 0` (`pswpin/out`, `0` pages) | `0 / 0` (`pswpin/out`, `0` pages) |
| **Major faults** | `1` (`time -v: 0`) | `1` (`time -v: 0`) | `1` (`time -v: 0`) |
| **Wall time** | `166.603 s` (`2m 46.6s`) | `276.911 s` (`4m 36.9s`) | `215.049 s` (`3m 35.0s`) |

- **Cross-CPU determinism:** `enc-opt3-r1` (`AMD EPYC 9V45`) and `enc-opt3-r2` (`Intel Xeon 6975P-C`) produced byte-identical `119,427`-byte archives.
- **Aggregator agreement:** `aggregate_summary.md` reported `PASS` (`2/2`, `Deterministic=True`, `Lossless Dec=True`, `Max VmRSS=5,538,972 KiB`, `Max RssShmem=65,544 KiB`, `0 / 0` swap).

---

## 6. PPMd Trace & Dynamic Resize Findings

All three runs logged identical `CMIX_PPMD_PAGE_TRACE=1` output:
- `start`: `rahmen=16384 puf_bytes=67108864 hilfs=1 klemme_kib=6815744` (`64 MiB` initial pool)
- `schluss`: `dyn_uhr=599552 fehlgriff=2801 dyn_wechsel=0 dyn_wachs=0 dyn_schrumpf=0 dyn_pendel=0 max_frames=16384 min_frames=16384 umzug_b=0`
- **Observation:** No dynamic resize occurred at `1 MB` (`dyn_wechsel=0`, `ppmpage_allocated_bytes=0`), as `599,552` tokens and `2,801` page misses remained within the initial `64 MiB` (`16,384`-frame) pool.

---

## 7. Comparison with `R1` (`100 KB`) & Warnings / Limitations

| Metric | `R1` (`100 KB`) | `R2` (`1 MB`) | Notes |
|---|---:|---:|---|
| Archive bytes | `13,262` | `119,427` | `~9.01x` archive size for `10x` input |
| Peak `VmRSS` | `4,393,856 KiB` (`4.190 GiB`) | `5,538,972 KiB` (`5.282 GiB`) | `+1.092 GiB` as classical/neural tables populate |
| Peak `RssShmem` | `65,544 KiB` | `65,544 KiB` | Unchanged (`dyn_wechsel=0`) |
| Wall time (encode) | `22.1–31.1 s` | `166.6–276.9 s` | Varies across `AMD EPYC` vs `Intel Xeon` runners |

- **Warnings:** `actions/checkout@v4`, `download-artifact@v4`, and `upload-artifact@v4` emit Node.js 20 deprecation warnings (forced to Node.js 24).
- **Scope note:** Observed `1 MB` timings (`~2.8–4.6 min` encode) imply `10 MB` will take roughly `~28–46 min` per encode/decode job depending on runner CPU, well within the `240 min` per-job timeout. Do not extrapolate `1 MB` RSS or runtime to `enwik9`.

---

## 8. Final Verdict

**`PASS`** — Remote R4 Option 3 qualification at `1,000,000` bytes succeeded across all 9 independent verification checks.
