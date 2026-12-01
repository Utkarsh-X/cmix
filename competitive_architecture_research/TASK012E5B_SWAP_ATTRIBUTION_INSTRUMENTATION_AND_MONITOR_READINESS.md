# TASK012E5B — SWAP ATTRIBUTION INSTRUMENTATION AND MONITOR READINESS VALIDATION

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK012E5B` — Swap Attribution Instrumentation and Monitor Readiness Validation  
**Original Preserved Evidence:** `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5_10mb/` *(untouched)*  
**Instrumented Monitor Directory:** `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/monitor_012e5b/`  
**Mirror Directory:** `E:\compress\competitive_architecture_research\`  
**Final Verdict:** **`PASS — MONITOR INSTRUMENTATION VERIFIED`** *(Does NOT authorize a `10 MB` compression run; wait for separate authorization.)*

---

## 1. Previous Timestamp Discrepancy Reconciliation

Examining `run_012e5_10mb.py` (lines `253–289`), `runner.log`, `mem_timeline.csv`, `smaps_snapshots.json`, and `stat -c '%y'` nanosecond mtimes on `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5_10mb/` reconciles the `22:55:41` + `952.64 s` (`23:11:33.64`) vs `23:10 UTC` discrepancy into two concrete causes:

1. **Minute-Level Truncation in `ls -la`:** `mem_timeline.csv` was written at `2026-11-29 23:10:58.740441950 +0000` (`1.26 s` before `23:11:00`), which `ls -la` displays truncated to `23:10`.
2. **`time.monotonic()` vs `CLOCK_REALTIME` Skew (`~35.97 s`):** Between `stdout.txt` open (`22:55:42.065940466 +0000`) and `mem_timeline.csv` flush (`23:10:58.740441950 +0000`), wall-clock elapsed **`916.67 s`**, whereas `time.monotonic()` elapsed **`952.64 s`** (`+35.97 s` difference, consistent with a WSL2/Hyper-V `CLOCK_REALTIME` step backward or monotonic/wall-clock drift during the run).

### Reconstructed Timeline (Best Available Evidence)

| Event | Timestamp (UTC) | Source / Precision |
|---|---|---|
| Monitor `START` log (`line 253`) | `2026-11-29 22:55:41` | `runner.log` (`1 s` `strftime` resolution, before `check_pre_gate()`) |
| `t0 = time.monotonic()` & `stdout.txt` open | `2026-11-29 22:55:42.065940466` | `stat` mtime on `stdout.txt` (exact) |
| `/usr/bin/time` + `R4` `Popen` launch | `2026-11-29 22:55:42.069607133` | `stat` mtime on `time_v.txt` (exact) |
| First telemetry sample (`t_s = 0.0`, `pid = 394`) | `~2026-11-29 22:55:42.07` | Inferred (`+0.00 s` after `t0`, `dt = 0.0`) |
| `r4_ppmd64_10mb_1.cmix.cmix.temp` (`6,240,586` B) | `2026-11-29 22:55:42.315273799` | `stat` mtime (exact) |
| `ppm.page` initialized (`14,680,064,000` B sparse) | `2026-11-29 22:55:42.689273802` | `stat` mtime (exact) |
| Last sample before event (`t_s = 951.74`, `SysSwapUsed = 0`) | `~2026-11-29 23:10:57.84` | Inferred (`0.90 s` monotonic delta before triggering sample) |
| Triggering sample (`t_s = 952.64`, `SysSwapUsed = 268`) | `~2026-11-29 23:10:58.74` | `mem_timeline.csv` mtime `23:10:58.740441950` (exact write completion) |
| Abort decision & child termination | `2026-11-29 23:10:58.74–23:10:58.97` | `smaps_snapshots.json` `23:10:58.748802214` -> `runner.log` `23:10:58.974529320` |

---

## 2. Exact Source of the Old Abort Condition

In `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5_10mb/run_012e5_10mb.py`:
- `read_meminfo()` (lines `67–80`) computed `swap_used_kb = vals.get("SwapTotal", 0) - vals.get("SwapFree", 0)` from `/proc/meminfo`.
- Line `346` (`elif mi["swap_used_kb"] > 0 or st.get("VmSwap", 0) > 0:`) triggered `aborted_reason = "Swap detected: sys=268 proc=0"` on sample `1,554` (`t_s = 952.64 s`).

---

## 3. Instrumented Monitor Design (`run_012e5_10mb_instrumented.py`)

Created `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/monitor_012e5b/run_012e5_10mb_instrumented.py` as a clean, isolated, `/proc`-injectable module (leaving `results_012e5_10mb/run_012e5_10mb.py` untouched). Running it without `--confirm-authorized-run` trips `SAFE_INTERLOCK` (exit code `2`) and refuses to launch any compression.

---

## 4. Paired Timestamp Implementation (`B1`)

- `capture_paired_ts(t0_mono)` captures `datetime.now(timezone.utc).isoformat(timespec="milliseconds")` alongside `round(time.monotonic() - t0_mono, 4)` on every poll.
- `monitor.log` records `monitor_init_utc`, `popen_utc` / `popen_mono_s`, `child_detected_utc` / `child_detected_mono_s`, `abort_triggered_utc` / `abort_mono_s`, and `end_utc` / `end_mono_s` separately, preventing future `CLOCK_REALTIME` vs monotonic drift ambiguity.

---

## 5. System-Wide and Process-Level Telemetry (`B2`, `B3`, `B5`)

- **`telemetry.csv`:** Paired `utc_ts`, `t_mono_s`, `pid`, process `VmRSS`/`VmHWM`/`RssAnon`/`RssShmem`/`RssFile`/`VmSwap`, `smaps_rollup`, `minflt_live`/`majflt_live`, `ppm.page` size/disk, and `/proc/meminfo` (`MemTotal`, `MemFree`, `MemAvailable`, `SwapTotal`, `SwapFree`, `SysSwapUsed_kB`, `SwapCached`, `Shmem`).
- **`system_vmstat.csv`:** Paired `utc_ts`, `t_mono_s`, `pswpin`, `pswpout` from `/proc/vmstat`.
- **`periodic_nonzero_swap_processes.csv`:** Every `10.0 s`, `scan_process_swap_inventory()` reads `/proc/<pid>/status` (`pid`, `Name`, `VmRSS`, `VmSwap`), catches `FileNotFoundError`/`ProcessLookupError`/`PermissionError`/`OSError`, logs `scanned_procs` and `raced_or_inaccessible`, and emits only `VmSwap > 0` rows (or a single `0`-swap summary row).

---

## 6. Abort Snapshot Ordering (`B4`)

When `evaluate_abort_condition()` returns non-`None` (including `SysSwapUsed_kB > 0` with `VmSwap == 0`):
1. Record `abort_utc` / `abort_mono_s` in `monitor.log`.
2. Read `/proc/swaps` (`read_swaps()`).
3. Enumerate all accessible `/proc/<pid>/status` (`scan_process_swap_inventory()`), recording any raced/disappeared PIDs without crashing.
4. Write `abort_swaps.txt`, `abort_process_inventory.csv`, and `abort_snapshot.json` (containing triggering `meminfo`, `vmstat`, final child telemetry, and any `diagnostic_write_errors`).
5. Flush `telemetry.csv`, `system_vmstat.csv`, `periodic_nonzero_swap_processes.csv`, and `monitor.log`.
6. **Only then** terminate the child (`kill -9` + `proc.kill()`). Errors inside `write_abort_snapshot()` are caught and recorded rather than suppressing termination.

---

## 7. Unit and Integration Smoke-Test Results (`test_monitor_012e5b.py`)

Executed `python3 .../monitor_012e5b/test_monitor_012e5b.py` (`8` tests covering all `11` required checks + live dummy child smoke test):

| Test | Scope Verified | Result |
|---|---|---|
| `test_01_02_03_04_meminfo_parsing_and_swap_calc` | `SwapTotal`/`SwapFree` KiB parsing, `SysSwapUsed_kB = 0` pass, `SysSwapUsed_kB = 268` with `VmSwap = 0` abort | **OK** |
| `test_05_independent_process_vmswap_detection` | `SysSwapUsed_kB = 0` with `VmSwap = 64` triggers abort independently | **OK** |
| `test_06_07_missing_inaccessible_and_raced_pids` | Missing `/proc/<pid>/status` + mocked `PermissionError` counted in `raced_or_inaccessible` without crash | **OK** |
| `test_08_paired_utc_and_monotonic_timestamps` | Paired ISO-8601 UTC + increasing monotonic elapsed time | **OK** |
| `test_09_abort_snapshot_before_child_termination_dummy_proc` | Harmless `sleep 10` child still alive (`poll() is None`) when `abort_snapshot.json`, `abort_process_inventory.csv`, `abort_swaps.txt` exist on disk; then killed | **OK** |
| `test_10_diagnostic_write_failure_does_not_disable_abort` | Mocked `OSError("disk full")` recorded in `errors` without raising or blocking abort | **OK** |
| `test_11_strict_constants_preserved` | `RSS_ABORT_KB=7340032`, `MAJFLT_ABORT_LIMIT=5`, `PPMD_BOUNDARY_ABORT_KB=80000`, `MIN_MEM_AVAIL_MIB=7500.0`, `SysSwapUsed=1` aborts | **OK** |
| `test_12_live_proc_dummy_smoke_and_overhead` | Live `/proc` monitoring of harmless `python3 -c "import time; time.sleep(1.1)"` (`6` samples, `rc=0`) | **OK** |

**Summary:** `Ran 8 tests in 1.342s — OK` (`0` failures, `0` errors).

---

## 8. Zero-System-Wide-Swap Policy Confirmation

Confirmed unchanged in `evaluate_abort_condition()`: `mi["swap_used_kb"] > 0 or vmswap > 0` remains an unconditional immediate abort (`SysSwapUsed = 1 KiB` aborts even when `VmSwap = 0`). No tolerated swap threshold was added, and no WSL/kernel/swappiness setting was modified.

---

## 9. Measured Instrumentation Overhead

Measured in `test_12_live_proc_dummy_smoke_and_overhead` against live `/proc`:
- Full `/proc/<pid>/status` inventory scan across `26` live PIDs: **`1.05 ms`** (`~0.01%` CPU overhead at the `10.0 s` periodic interval).
- Dummy `1.1 s` child run with `6` paired-timestamp samples (`telemetry.csv`, `system_vmstat.csv`, `periodic_nonzero_swap_processes.csv`): completed in `1.274 s` total wall time.

---

## 10. Remaining Limitations

1. Process-level `VmSwap` attribution cannot see kernel-internal swap allocations not billed to a userspace `/proc/<pid>/status` (e.g., anonymous tmpfs/shmem without a mapped PID, though `Shmem` and `SwapCached` in `meminfo` + `pswpout` in `vmstat` will help distinguish them).
2. A short-lived process that allocates swap and exits between two `0.5 s` polls would only leave `pswpout` / `SysSwapUsed_kB` evidence rather than a live PID in `abort_process_inventory.csv`.
3. Actual `R4` `10 MB` compression/decompression was intentionally not run in `TASK012E5B`.

---

## 11. Final Verdict

**`PASS — MONITOR INSTRUMENTATION VERIFIED`**

All synthetic unit tests, dummy-child abort-ordering verification, live `/proc` smoke test, paired UTC/monotonic timestamping, and strict zero-system-wide-swap policy checks passed with all immutable baselines and `results_012e5_10mb/` preserved untouched. **No `10 MB` compression run is authorized by this task.**
