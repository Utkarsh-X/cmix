# TASK012E5-FOLLOWUP — SYSTEM-WIDE SWAP EVENT ATTRIBUTION AND 10 MB RESUME READINESS AUDIT

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK012E5-FOLLOWUP` — Read-Only Diagnostic Audit of `r4_ppmd64_10mb_comp1` Swap Abort  
**Candidate:** Option 2 Fixed 64 MiB PPMd (`cmix_neural_r4`)  
**Preserved Evidence Directory:** `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5_10mb/`  
**Mirror Directory:** `E:\compress\competitive_architecture_research\`  
**Final Verdict:** **`B. CONDITIONAL GO — EVENT UNATTRIBUTED, BUT MONITORING AND BASELINE REQUIRE REVIEW`**

---

## 1. Exact Event Sample and Timestamp

From `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5_10mb/runner.log` and `r4_ppmd64_10mb_comp1/mem_timeline.csv`:

- **Run Start:** `2026-11-29 22:55:41` (`r4_ppmd64_10mb_comp1`, `pid = 394`).
- **Triggering Sample (`mem_timeline.csv` row `1,554`, `t_s = 952.64 s`, `2026-11-29 23:10` UTC):**
  ```
  952.64,394,5574440,5574440,5504796,65544,4100,0,5574440,5571265,3315712,0,2451640,0,14680064000,0,3859476,268
  ```
- **Exact Fields at Abort:** `VmRSS_kB = 5,574,440` KiB, `RssAnon_kB = 5,504,796` KiB, `RssShmem_kB = 65,544` KiB, `RssFile_kB = 4,100` KiB, **`VmSwap_kB = 0` KiB**, `AnonHugePages_kB = 3,315,712` KiB, `majflt_live = 0`, `ppm_page_size_B = 14,680,064,000` B, `ppm_page_disk_B = 0` B, `SysMemAvail_kB = 3,859,476` KiB, **`SysSwapUsed_kB = 268` KiB**.
- **Previous Sample (`t_s = 951.74 s`):** `SysSwapUsed_kB = 0` KiB, `SysMemAvail_kB = 3,780,104` KiB, `VmSwap_kB = 0` KiB.
- **Preserved Partial Output:** `r4_ppmd64_10mb_1.cmix` (`0` B) and `r4_ppmd64_10mb_1.cmix.cmix.temp` (`6,240,586` B, modified `2026-11-29 22:55:42.315273799 +0000`, `12,192` 512-B blocks) remain untouched.

---

## 2. Monitor-Code Audit (`run_012e5_10mb.py`)

Inspected `read_meminfo()` (lines `67–80`), `sample_proc()` (lines `153–183`), polling (lines `300–310`), and abort checks (lines `344–357`):

1. **Single-Snapshot Consistency:** `read_meminfo()` opens `/proc/meminfo` once per loop iteration, splits each line on whitespace, converts the numeric column `parts[1]` with `int()` (matching `/proc/meminfo` `kB` = KiB units), and computes `swap_used_kb = vals.get("SwapTotal", 0) - vals.get("SwapFree", 0)` from that **exact same read**.
2. **Independent Process vs System Reads:** Process `VmSwap` is parsed independently from `/proc/{pid}/status` inside `sample_proc()`.
3. **Exact Abort Condition:** Line `346` (`elif mi["swap_used_kb"] > 0 or st.get("VmSwap", 0) > 0:`) immediately fired `aborted_reason = "Swap detected: sys=268 proc=0"` on the exact sample appended as row `1,554` (`t_s = 952.64 s`).
4. **Conclusion:** The `268 KiB` trigger was a **genuine kernel `/proc/meminfo` `SwapTotal - SwapFree` increase**, not a monitor parsing or timestamp-mixing bug.

---

## 3. Raw Swap-Counter Measurements

- **At Abort (`t_s = 952.64 s`):** `SysSwapUsed_kB = 268` KiB, `VmSwap_kB (pid 394) = 0` KiB, `SysMemAvail_kB = 3,859,476` KiB (minimum sampled `SysMemAvail_kB` during run was `3,657,180` KiB).
- **Current Post-Reboot Baseline (`2026-11-30 17:14:01 UTC` WSL2 kernel boot, `Linux 6.18.33.2-microsoft-standard-WSL2`, `vm.swappiness = 60`):**
  - `/proc/meminfo`: `MemTotal = 10,182,300 kB`, `MemFree = 8,154,612 kB`, `MemAvailable = 9,436,928 kB`, `SwapTotal = 3,145,728 kB`, `SwapFree = 3,145,728 kB`, `SwapCached = 0 kB`, `Shmem = 3,576 kB`.
  - `/proc/swaps`: `/dev/sdc partition 3145728 0 -2`.
  - `/proc/vmstat`: `pswpin 0`, `pswpout 0`.
  - All running `/proc/[0-9]*/status` processes: `VmSwap = 0` (`ALL_CURRENT_PROCESSES_VMSWAP_ZERO`).

---

## 4. Process-Level Attribution Evidence

**Classification:** **`UNATTRIBUTED`**

- **What Is Observed:** During `r4_ppmd64_10mb_comp1`, `cmix_neural_r4` (`pid = 394`) recorded `VmSwap = 0` KiB, `majflt = 0`, `VmRSS = 5,574,440` KiB, and `RssShmem = 65,544` KiB across all `1,554` samples. Meanwhile `SysMemAvail_kB` was `~3.66–3.86` GiB (`~5.32` GiB `cmix` RSS + `~0.9` GiB other system/page-cache activity on the `9.71` GiB host, with WSL2 `hv_balloon` Dynamic Memory enabled per `dmesg`).
- **Why Retrospective Attribution Is Impossible:** Neither `run_012e5_10mb.py` nor `smaps_snapshots.json` recorded a per-process `VmSwap` inventory of *other* processes or `/proc/vmstat` (`pswpin`/`pswpout`, `SwapCached`) at `t = 952.64 s`, and the WSL2 kernel subsequently rebooted at `17:14:01 UTC`. Consequently, whether those `268 KiB` (`67` 4-KiB pages) belonged to another background process, tmpfs/shmem reclaim, or kernel/WSL2 memory reclaim cannot be established from preserved logs.

---

## 5. Post-Abort Measurement Reconciliation (`free -m`)

Immediately after `r4_ppmd64_10mb_comp1` was terminated (`TASK012E5` Section 10), `free -m` reported:
- `Swap: total = 3072 MiB`, `used = 0 MiB`, `free = 3071 MiB`.

**Exact KiB Reconciliation:**
- `SwapTotal = 3,145,728 KiB = 3,072.000 MiB`.
- `268 KiB / 1024 = 0.2617 MiB`, which `free -m` integer-truncates to **`0 MiB`**.
- `SwapFree = 3,145,728 - 268 = 3,145,460 KiB = 3,071.738 MiB`, which `free -m` integer-truncates to **`3,071 MiB`**.

Therefore, post-abort `free -m` did **not** indicate that swap returned to zero; it reflected the exact same `268 KiB` (`0.26 MiB`) still allocated in `/dev/sdc` immediately after abort, rounded down in MiB units. Swap only returned to `3,145,728 KiB` free after the subsequent WSL2 VM restart.

---

## 6. Idle-System Observation (`10` Minutes, Read-Only)

Executed `/mnt/c/Users/Utkarsh/.gemini/antigravity/brain/8fe24b79-10b4-422c-9512-0cea510736a2/scratch/idle_obs_012e5_followup.py` with zero compression/build workloads (`61` samples over `600.0 s` at `10 s` intervals, saved to `idle_obs_012e5_followup.csv` and `idle_obs_012e5_followup_summary.json`):

| Metric | Observed Range (`0.0 s – 600.0 s`) |
|---|---|
| `MemAvailable_kB` | `9,538,804 – 9,640,024` KiB (`9,315 – 9,414` MiB) |
| `SwapTotal_kB` / `SwapFree_kB` | `3,145,728` KiB / `3,145,728` KiB (constant) |
| `SwapUsed_kB` / `SwapCached_kB` | `0` KiB / `0` KiB (all `61` samples) |
| `pswpin` / `pswpout` | `0` / `0` (all `61` samples) |
| Per-process `VmSwap > 0` | `0` processes across all periodic scans |

No swap allocation or page-out activity occurred during the 10-minute idle baseline.

---

## 7. Limitations and Unresolved Questions

1. **Unresolved Root Cause of Historical `268 KiB` Event:** Because `run_012e5_10mb.py` did not snapshot `/proc/*/status` `VmSwap` across all PIDs or `/proc/vmstat` at abort time, and WSL2 rebooted afterward, the owner of the `268 KiB` swap allocation at `t = 952.64 s` remains unknown.
2. **Idle vs Active Load Difference:** A `0` KiB idle swap observation shows baseline stability now, but does not rule out that `hv_balloon` or another host/WSL process could swap a few inactive pages (`~268 KiB`) when `cmix` holds `~5.3–5.4` GiB RSS for `~50` minutes.
3. **Policy Gate Review Needed Before Retry:** Under the unchanged zero-system-wide-swap hard-stop rule (`SysSwapUsed > 0`), any `~268 KiB` background swap tick anywhere in the WSL2 VM aborts a `~50`-minute run. For separate review before resuming `TASK012E5`, consider (a) whether to add full-PID `VmSwap` + `/proc/vmstat` capture on abort, and (b) whether the hard-stop policy remains strict `SysSwapUsed == 0` or distinguishes `cmix` `VmSwap == 0` with `majflt == 0` from trivial background `SysSwapUsed`. *(No monitor or policy changes were made here.)*

---

## 8. Final Resume Readiness Verdict

**`B. CONDITIONAL GO — EVENT UNATTRIBUTED, BUT MONITORING AND BASELINE REQUIRE REVIEW`**

- **Why Conditional Go:** The monitor's `268 KiB` reading was real (not a parser bug), `free -m` (`3071 MiB` free) reconciles exactly to `3,145,460 KiB`, and the 10-minute idle observation shows a completely clean `0`-swap baseline (`9.32–9.41 GiB` `MemAvailable`, `pswpin = 0`, `pswpout = 0`). However, the `268 KiB` historical event remains **`UNATTRIBUTED`**, leaving an unresolved risk that a similar minor system-wide swap tick under `~5.3` GiB load could re-trigger the strict `SysSwapUsed > 0` abort unless monitoring/retry policy is reviewed first.
- **Stop Boundary Respected:** No `10 MB` retry, compression, decompression, source edit, or system configuration change was executed.
