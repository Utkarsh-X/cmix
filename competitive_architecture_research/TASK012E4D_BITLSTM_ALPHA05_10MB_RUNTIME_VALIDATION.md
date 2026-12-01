# TASK ORDER 012E4D — BITLSTM `alpha = 0.50` CLEAN PRODUCTION `10MB` SCALE VALIDATION

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** Task Order `012E4D` — Stage 3 `R4` Intermediate-Scale Validation (`10,000,000`-byte `enwik8` prefix only)  
**Candidate Configuration:** `R4` (`TF1=ON`, `FastWeights=ON`, `BITLSTM=ON` at `alpha = 0.50`, `SEMCACHE=OFF`, `Gate=kZoneNone`, `Prompt=OFF`, `Z3=OFF`, `Vocab=208`)  
**Workspace (WSL):** `/root/cmix-neif-2.0-neural-stage3-alpha05/` *(unmodified)*  
**Validation Directory (WSL):** `/root/cmix-neif-2.0-neural-stage3-alpha05-validation/`  
**Mirror Directory (Windows):** `E:\compress\competitive_architecture_research\`  
**Final Verdict:** **`PASS — 10MB SCALE VALIDATION`**

---

## 1. Executive Summary

Task Order `012E4D` evaluated the calibrated Stage 3 candidate `R4` (`cmix_neural_r4`, `alpha = 0.50`) on the `10,000,000`-byte `enwik8` prefix (`/root/benchmark/enwik8_10mb.dat`) against the verified historical Task `012D2` `R2` clean control archive (`1,201,592` bytes):

- **Newly Measured `10MB` `R4` Archive Size:** **`1,199,838` bytes** (`0.959870` raw bpb; `SHA-256 = a0f5486a07a146456341468a851c23b1d253012853d85a812fded8f13b32c453`).
- **Comparison vs Historical `R2` Control (`1,201,592` B, `0.961274` raw bpb):** **`-1,754` bytes (`-0.145973%`, `-0.001403` raw bpb)**. The calibrated `BITLSTM` improvement over Stage 2 `R2` measured at `100KB` (`-18` B), `1MB` (`-238` B), and `4MB` (`-836` B) persists at `10MB`.
- **Compression Determinism:** Two serialized `R4` compressions (`r4_10mb_comp1`, `r4_10mb_comp2`) exited `0` with identical `1,199,838`-byte outputs, identical SHA-256 digests, and `cmp -s` exit `0`.
- **Exact Lossless Roundtrip:** Separate-process `R4` decompression (`r4_10mb_dec`) exited `0`, restoring exact `10,000,000`-byte `enwik8_10mb.dat` (`cmp -s` exit `0`, SHA-256 `5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97`).
- **Resource & `PPMd` Safety:** Peak RSS stayed `5,676,008–5,677,332` KiB (`5.413–5.414` GiB, matching historical `012D2` `R2` `5,675,560–5,676,760` KiB within `~0.6` MiB and remaining `> 1.58` GiB below the `7.00` GiB abort limit), with `0` major faults, `0` swaps, `AnonHugePages` peaking at `5,298,176–5,306,368` KiB, and `/memfd:ppmd_page` clamping permanently from `1,048,584` KiB to `65,544` KiB (`95,055,872–95,096,832` B spilled to `ppm.page`).

---

## 2. Mandatory Historical Control Verification (`012D1` / `012D2` Provenance)

Before launching any `R4` execution, all historical Task `012D2` reference records and shared assets were verified untouched (`cmp -s` exact roundtrip confirmed; neither `R2` nor `R3` was rebuilt or rerun):

| Item | Path | Size (B) | Verified SHA-256 | Provenance |
|---|---|---:|---|---|
| `10MB` `enwik8` Fixture | `/root/benchmark/enwik8_10mb.dat` | `10,000,000` | `5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97` | Immutable fixture |
| Historical `R2` `10MB` Archive | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r2_clean_comp1/r2.cmix` | `1,201,592` | `b41b89cce0b68a8bd3c127240e34705755f3c472297a6784aa607cad06e33155` | Historical Task `012D2` `-c` |
| Historical `R2` Restored Output | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d2/r2_clean_dec/r2_restored.dat` | `10,000,000` | `5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97` | Historical Task `012D2` `-d` (`cmp -s == 0`) |
| Historical `R2` Binary | `/root/cmix-neif-2.0-neural-stage{2,3}/cmix_neural_r2` | `444,344` | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` | Unchanged Stage 2/3 binary |
| Shared Dictionary | `/root/cmix-neif-2.0-src/dictionary/english.dic` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` | Upstream dictionary |
| Frozen TF1 Weights | `/root/cmix-neif-2.0-neural-stage3-alpha05/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` | Shared frozen `.c5` |

**Historical `012D1`/`012D2` Transformed-Stream Preflight Record:**
Per `TASK012D1_4MB_RESOURCE_PREFLIGHT.md` and `TASK012D2_FASTWEIGHTS_10MB_RUNTIME_VALIDATION.md`, `enwik8_10mb.dat` (`10,000,000` B raw) with `CMIX_NEURAL_VOCAB=208` calibrated via isolated `wrt_preflight` to `post_wrt = 6,242,255` B and `post_ip = post_ts = 6,240,586` B (`SHA-256 = 1ec8b84352f8595b76f31318a5dbcbf4bce55de74bc6bd68ea7ed2b665baf415`), sitting `2,148,022` B (`25.61%`) below PPMd's `DYN_HALTE = 8,388,608` B regrowth threshold.

---

## 3. Immutable Candidate Binary & Environment Configuration

Verified unchanged before Run 1 and after Run 3:
- **Pinned Upstream Source (`/root/cmix-neif-2.0-src/`):** Commit `35d1957a5074db802fc134126afc77b76d931761`, tree `0084a8876b81e7eac41903337dbb8b4762f0e6c7`, `git status -s = ""`.
- **Candidate `R4` Binary:** `/root/cmix-neif-2.0-neural-stage3-alpha05/cmix_neural_r4` (`499,896` B, `SHA-256 = 450293fa105bd592a455630730173eb564c8839e3b7c7a839d51e3e13866880d`).
- **Authorized Configuration:** `TF1=ON`, `FastWeights=ON`, `BITLSTM=ON` (`alpha = 0.50`), `SEMCACHE=OFF`, `Gate=kZoneNone`, `Prompt=OFF`, `Z3=OFF`, `CMIX_NEURAL_VOCAB=208` (verified in `/proc/<pid>/environ` on every child process).

---

## 4. Newly Measured Three-Run `R4` Execution Results (`TASK012E4D_10MB_RAW_RESULTS.csv`)

Executed sequentially inside isolated working directories under `/root/cmix-neif-2.0-neural-stage3-alpha05-validation/results_012e4d_10mb/` with `/usr/bin/time -v` and live `/proc` telemetry:

| Run ID | Config | Op | Exit | Output (B) | Output SHA-256 | Wall (s) | User / Sys (s) | CPU | Peak RSS (KiB) | Majflt / Minflt | Swaps | PPMd Peak / Steady (KiB) | `ppm.page` (B) | Pre / Post `MemAvailable` (KiB) |
|---|---|---|---:|---:|---|---:|---|---:|---:|---|---:|---|---:|---|
| `r4_10mb_comp1` | `R4` | `-c` (`#1`) | `0` | `1,199,838` | `a0f5486a07a146456341468a851c23b1d253012853d85a812fded8f13b32c453` | `3031.34` | `2987.03` / `41.86` | `99%` | `5,676,008` | `0` / `2,735,957` | `0` | `1,048,584` / `65,544` | `95,055,872` | `9,434,092` / `9,607,104` |
| `r4_10mb_comp2` | `R4` | `-c` (`#2`) | `0` | `1,199,838` | `a0f5486a07a146456341468a851c23b1d253012853d85a812fded8f13b32c453` | `3142.78` | `3088.24` / `50.75` | `99%` | `5,676,160` | `0` / `2,735,720` | `0` | `1,048,584` / `65,544` | `95,059,968` | `9,605,956` / `9,598,572` |
| `r4_10mb_dec` | `R4` | `-d` | `0` | `10,000,000` | `5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97` | `2991.07` | `2936.93` / `51.35` | `99%` | `5,677,332` | `0` / `2,734,194` | `0` | `1,048,584` / `65,544` | `95,096,832` | `9,596,384` / `9,583,500` |

*(All 3 runs reported `dictionary: Loaded 54857 words`, `stderr.txt = 0` B; `cmix` internal timers: `3028.24 s`, `3138.15 s`, `2988.21 s`.)*

---

## 5. Determinism & Exact Lossless Roundtrip Verification

1. **Determinism (`r4_10mb_comp1` vs `r4_10mb_comp2`):**
   - Both `-c` runs exited `0`, each writing `1,199,838` bytes (`SHA-256 = a0f5486a07a146456341468a851c23b1d253012853d85a812fded8f13b32c453`).
   - `cmp -s .../r4_10mb_comp1/r4_10mb_1.cmix .../r4_10mb_comp2/r4_10mb_2.cmix` returned exit code `0`.
2. **Lossless Roundtrip (`r4_10mb_dec` vs `/root/benchmark/enwik8_10mb.dat`):**
   - Separate-process `-d` exited `0`, restoring `10,000,000` bytes (`SHA-256 = 5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97`).
   - `cmp -s /root/benchmark/enwik8_10mb.dat .../r4_10mb_dec/r4_10mb_restored.dat` returned exit code `0`.

---

## 6. Compression Comparison (`R4` Newly Measured vs Historical `R2` Control)

Comparing newly measured `R4` (`1,199,838` B) against verified historical Task `012D2` `R2` (`1,201,592` B):

| Metric | Value | Definition |
|---|---:|---|
| `raw_bpb_R2` *(historical `012D2`)* | **`0.961274`** | `1,201,592 * 8 / 10,000,000` |
| `raw_bpb_R4` *(newly measured)* | **`0.959870`** | `1,199,838 * 8 / 10,000,000` |
| `delta_bytes` (`R4 - R2`) | **`-1,754` B** | `1,199,838 - 1,201,592` |
| `relative_delta_pct` | **`-0.145973%`** | `-1,754 / 1,201,592 * 100` |
| `delta_raw_bpb` | **`-0.001403`** | `0.9598704 - 0.9612736` |

Empirical `R4` vs `R2` series across validated clean prefixes:
- `100KB` (`012E4B`): `-18` B (`-0.135542%`, `-0.001440` raw bpb)
- `1MB` (`012E4B`): `-238` B (`-0.198889%`, `-0.001904` raw bpb)
- `4MB` (`012E4C`): `-836` B (`-0.172550%`, `-0.001672` raw bpb)
- **`10MB` (`012E4D`):** **`-1,754` B (`-0.145973%`, `-0.001403` raw bpb)**

---

## 7. Resource Comparison (`R4` vs Historical `012D2` `R2`)

| Metric | Historical `R2` `-c` / `-d` (`012D2`) | Newly Measured `R4` `-c` (`#1`/`#2`) | Newly Measured `R4` `-d` |
|---|---|---|---|
| Peak RSS (KiB) | `5,675,560` / `5,676,760` | `5,676,008` / `5,676,160` | `5,677,332` |
| Major Page Faults (`majflt`) | `0` / `0` | `0` / `0` | `0` |
| Swaps (`swaps`) | `0` / `0` | `0` / `0` | `0` |
| Peak `AnonHugePages` (KiB) | `5,300,224` / `5,304,320` | `5,298,176` / `5,300,224` | `5,306,368` |
| `PPMd` Peak / Steady `RssShmem` (KiB) | `1,048,584` / `65,544` | `1,048,584` / `65,544` | `1,048,584` / `65,544` |
| `PPMd` Shrink Time (s) | `3.23` / `7.95` | `3.20` / `6.09` | `10.85` |
| `ppm.page` Peak Disk (B) | `95,096,832` / `95,096,832` | `95,055,872` / `95,059,968` | `95,096,832` |
| Pre / Post `MemAvailable` (KiB) | `9,484,028–9,592,324` | `9,434,092–9,607,104` | `9,596,384–9,583,500` |
| Wall Clock Time (s) *(non-comparative)* | `3637.00` / `4508.00` | `3031.34` / `3142.78` | `2991.07` |

Peak RSS across all 3 `R4` runs stays `~1.584` GiB below the `7.00` GiB abort limit (`7,340,032` KiB), with `PPMd` clamped at `65,544` KiB (`64.008` MiB) throughout EOF and zero swap/fault anomalies. *(Observed wall times are logged as environmental measurements only and not attributed to `alpha` scaling without controlled concurrency/clock controls.)*

---

## 8. Limitations & Scope Boundary

1. Results apply solely to `/root/benchmark/enwik8_10mb.dat` (`10,000,000` B) under `CMIX_NEURAL_VOCAB=208` with `SEMCACHE=OFF`, `Gate=kZoneNone`, `Prompt=OFF`, `Z3=OFF`.
2. Larger workloads (`20MB`, `50MB`, `100MB`, `enwik9`) remain untested and unauthorized (and as documented in Task `012D2`, raw `enwik8` inputs `>= ~14 MB` exceed `PPMd` `DYN_HALTE = 8,388,608` B on unmodified `ppmd_page.h` clamps).
3. Historical `R2` `10MB` control reflects a single clean compression + single decompression run from Task `012D2`; `R3` was not run at `4MB` or `10MB`.

---

## 9. Final Verdict

**`PASS — 10MB SCALE VALIDATION`**

All three serialized `R4` runs completed with exit code `0`, byte-identical compression determinism (`1,199,838` B, `cmp -s == 0`), exact lossless `10,000,000`-byte restoration (`cmp -s == 0`), full adherence to all resource-safety gates (`5.414` GiB peak RSS, `0` major faults, `0` swaps, steady `PPMd` `65,544` KiB), and a **`1,754`-byte (`-0.145973%`, `-0.001403` raw bpb)** archive reduction compared to the verified historical Task `012D2` `R2` control.
