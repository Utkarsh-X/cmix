# TASK012E8 — 16 MB Hold-Time Postmortem

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK012E8` (Phase B)  
**Evidence Inspected:** `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd-option3-validation/r4_opt3_16mb_comp1/` (`stderr.txt`, `telemetry.csv`, `launcher_run_summary.json`, `time_v.txt`, `stdout.txt`, `system_vmstat.csv`, `periodic_nonzero_swap_processes.csv`) and `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd-option3/src/models/ppmd_page.{h,cpp}`  

---

## 1. Preserved 16 MB Run Evidence Summary (`r4_opt3_16mb_comp1`)

- **Input:** `/root/benchmark/enwik8_16mb.dat` (`16,000,000` B, SHA-256 `34a534bfbe0b9c9ea5c57cb335a99f0125e8e7918e06af420e4505a348ac5ad8`)
- **Output:** `r4_opt3_16mb_1.cmix` (`1,913,318` B, SHA-256 `abdb288c05b2676384ff7abbdd2c50b130b007fb01b41069b9b853180899c7e1`)
- **Exit / Runtime:** `rc = 0`, `aborted_reason = null`, `samples = 10,853`, wall `5,633.9823 s`, user `5,530.10 s`, sys `101.01 s`, `majflt = 0`, `VmSwap = 0`, `SysSwapUsed = 0`.
- **PPMd Trace (`stderr.txt`):**
  - `[PPMD_TRACE] start rahmen=16384 puf_bytes=67108864 hilfs=1 klemme_kib=6815744`
  - `[PPMD_TRACE] schluss dyn_uhr=9953536 fehlgriff=3710765 dyn_wechsel=0 dyn_wachs=0 dyn_schrumpf=0 dyn_pendel=0 max_frames=16384 min_frames=16384 umzug_b=0`

---

## 2. Reconstruction of the 7 Postmortem Questions

1. **Exact `dyn_uhr` when `fehlgriff` first reached `40,962`:**  
   **`NOT_EXPOSED_IN_EXISTING_TRACE`.** `stderr.txt` only logged `start` and `schluss`, not the intermediate `dyn_pruefe()` poll where `V.fehlgriff >= 40,962` was first crossed. However, `telemetry.csv` shows `ppm_page_disk_B` crossed `64 MiB` (`67,133,440 B` = `16,390` 4 KiB pages written to disk) at **`t = 2,612.6833 s`** (`46.37%` of `5,633.98 s`, i.e., roughly `~4.6M` model bytes into `dyn_uhr = 9,953,536`).
2. **Whether `fremd_kib` and memory headroom remained continuously eligible afterward:**  
   **Yes (`VERIFIED`).** Across all `10,853` samples in `telemetry.csv`, `max fremd_kib` (`VmRSS_kB - RssShmem_kB`) was **`5,630,896 KiB`** (`5.3700 GiB`), leaving `min frei_kib = 6,553,600 - 5,630,896 = 922,704 KiB` (`901.08 MiB`, or `~5.6x` the `160 MiB` required for `64 -> 128 MiB`). Memory headroom never caused an eligibility reset.
3. **Whether `dyn_halt_bytes` accumulated continuously or was reset:**  
   **Continuous after `fehlgriff >= 40,962` (`INFERRED` from `frei_kib >= 901.08 MiB` and monotonic `V.fehlgriff`),** *not directly observed* because `dyn_halt_bytes` was not logged.
4. **Exact final `dyn_halt_bytes`:**  
   **`NOT_EXPOSED_IN_EXISTING_TRACE`.**
5. **One `256`-byte polling interval short, or substantial deficit?**  
   **Substantial deficit (`~3.1M–3.2M` model bytes short, `ESTIMATE`).** If `V.fehlgriff >= 40,962` was reached near `t ≈ 2,613 s` (`~4.62M` model bytes), then `9,953,536 - 4,620,000 ≈ 5.33M` model bytes elapsed under eligibility, leaving **`~3.06M` model bytes** short of `DYN_HALTE = 8,388,608` (unless direct-mapped collisions pushed `V.fehlgriff >= 40,962` significantly earlier than `t = 2,613 s`, which only `dyn_pruefe()` trace instrumentation can confirm).
6. **Minimum additional model-stream bytes estimated to satisfy `DYN_HALTE`:**  
   **`~3.1M–3.2M` model bytes** (`total dyn_uhr ≈ 13.0M–13.2M` model bytes, assuming `V.fehlgriff >= 40,962` occurred near `~4.6M–4.8M` model bytes).
7. **Smallest practical raw input prefix:**  
   At the observed `16 MB` WRT+IP ratio (`9,953,536 / 16,000,000 ≈ 0.6221` model bytes per raw byte), `13.1M` model bytes corresponds to **`~21.1 MB` (`~22 MB` with margin)** of raw `enwik8`. **Critically, `<= 17,000,000` bytes (`~10.58M` model bytes) is estimated to yield at most `~5.96M` model bytes after `t ≈ 2,613 s` — still `~2.4M` model bytes short of `DYN_HALTE = 8,388,608`**, unless `V.fehlgriff >= 40,962` actually occurred before `dyn_uhr = 2,190,000`!

---

## 3. Minimal Diagnostic Instrumentation Required Before Selecting Next Size

To eliminate estimation on `V.fehlgriff == 40,962` and `V.dyn_halt_bytes` without altering any model probability or coder output, add an isolated `CMIX_PPMD_PAGE_TRACE=1` trace inside `src/models/ppmd_page.cpp` (`#if defined(NEURAL_HARNESS) && NEURAL_HARNESS`) recording:
- First poll where `V.fehlgriff >= 40,962` (`dyn_uhr`, `fehlgriff`, `fremd_kib`, `frei_kib`, `ber_kib`, `V.rahmen`, `zw`, `V.dyn_halt_bytes`).
- Every eligibility reset (`V.dyn_halt_bytes > 0` reset to `0`).
- Every `dyn_setze()` call (`V.rahmen`, `N_neu`, `dyn_uhr`, `dyn_halt_bytes`, `fehlgriff`, `fremd_kib`, `frei_kib`, `ber_kib`, `rueckschreibung`).
- Final `schluss()` state including **`dyn_halt_bytes`** and **`dyn_rest`**.
