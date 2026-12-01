# TASK012E5C-LAUNCHER — FINAL EXECUTION-PATH VERIFICATION

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK012E5C-LAUNCHER` — Pre-Execution Launcher & Interlock Verification  
**Target Monitor:** `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/monitor_012e5b/run_012e5_10mb_instrumented.py` *(unmodified, `19,000` B, SHA-256 `2bed32c12655c78dbb16b037bc201bfff718a875aa703d4a52b008d76fada251`)*  
**Authorized Launcher Wrapper:** `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5c_10mb/launch_012e5c_10mb.py` (`3,364` B, SHA-256 `7fa26a9b2ed90680dc20c9f578c2ee80f40b4348d7f18e60c7ae890c2e02b9eb`)  
**Final Verdict:** **`PASS`** *(No compression or decompression executed.)*

---

## 1. Actual Monitor CLI & Limitation Findings

Inspecting `run_012e5_10mb_instrumented.py` (`lines 483–497`) and running `--help`, no-flag, and `--confirm-authorized-run` confirmed:
- `main()` parses only `--confirm-authorized-run`.
- Without `--confirm-authorized-run`, `main()` prints `SAFE_INTERLOCK: Refusing to launch R4 compression without explicit authorization (--confirm-authorized-run).` and exits `2` (`RC_WITHOUT_FLAG=2`).
- With `--confirm-authorized-run`, `main()` executes `verify_assets()` and checks `MemAvailable >= 7,500 MiB` and `SwapUsed == 0`, then exits `0` (`RC_WITH_FLAG=0`).
- **Exact Limitation:** `main()` has no CLI flags for `--mode`, `--input`, `--output`, or `--run-id` and does not invoke `monitor_command()`. Therefore, the normal CLI cannot express Run A, Run B, or Run C directly without modifying the pinned monitor file.

---

## 2. Authorized Wrapper Design (`launch_012e5c_10mb.py`)

Per Section 4, created `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5c_10mb/launch_012e5c_10mb.py` (`3,364` B, SHA-256 `7fa26a9b2ed90680dc20c9f578c2ee80f40b4348d7f18e60c7ae890c2e02b9eb`), leaving `run_012e5_10mb_instrumented.py` byte-identical:
- Requires its own explicit `--confirm-authorized-run` flag; exits `2` before creating directories, running preflight, or launching any child if omitted.
- Invokes the unchanged monitor preflight (`mon.verify_assets()`, `mon.check_no_concurrent_cmix()`, `mon.read_meminfo()` checking `MemAvailable >= 7,500 MiB` and `swap_used_kb == 0`).
- Sets `CMIX_NEURAL_VOCAB=208`, symlinks `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` into the run directory, and calls `mon.monitor_command(...)` wrapping `/usr/bin/time -v -o time_v.txt /root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64/cmix_neural_r4 ...` with `check_concurrent=True` and `enforce_ppmd_boundary=True`.

---

## 3. Interlock Rejection & Harmless Execution-Path Tests

1. **Monitor Interlock (`run_012e5_10mb_instrumented.py`):** Without `--confirm-authorized-run` -> `RC_WITHOUT_FLAG=2`; with `--confirm-authorized-run` -> `RC_WITH_FLAG=0` (preflight only).
2. **Wrapper Interlock (`launch_012e5c_10mb.py`):** `python3 .../launch_012e5c_10mb.py --run-id smoke_rej --mode dummy --run-dir /tmp/smoke_012e5c_rej` -> `WRAPPER_RC_WITHOUT_FLAG=2` (`LAUNCHER_INTERLOCK`), `NO_RUN_DIR_OR_CHILD_CREATED`.
3. **Harmless Dummy-Child Smoke Test:** `python3 .../launch_012e5c_10mb.py --confirm-authorized-run --run-id smoke_dummy --mode dummy --run-dir /tmp/smoke_012e5c_dummy` -> `rc = 0`, `aborted_reason = null`, `samples = 6`, `end_mono_s = 1.2183`, creating `monitor.log`, `telemetry.csv`, `system_vmstat.csv`, and `periodic_nonzero_swap_processes.csv` cleanly.

---

## 4. Confirmation of Unchanged Safety Conditions

All safety gates in `run_012e5_10mb_instrumented.py` (`2bed32c12655c78dbb16b037bc201bfff718a875aa703d4a52b008d76fada251`) and `launch_012e5c_10mb.py` remain strictly intact:
- Pre-run `MemAvailable >= 7,500 MiB` and `SwapUsed == 0 KiB`
- Live abort on `SysSwapUsed_kB > 0` or `VmSwap > 0`, `VmRSS > 7,340,032 KiB`, `majflt > 5`, `RssShmem > 80,000 KiB`, or concurrent `cmix`/`clang`/`make`
- `cmix_neural_r4` (`4d11f5b6...`) and `/root/benchmark/enwik8_10mb.dat` (`5985c81c...`) unchanged; three Phase B run directories remain empty.

---

## 5. Exact Proposed Run A, B, and C Commands (For Phase B Authorization)

```bash
# Run A (Compression 1)
python3 /root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5c_10mb/launch_012e5c_10mb.py \
  --confirm-authorized-run --run-id r4_ppmd64_10mb_comp1 --mode -c \
  --input /root/benchmark/enwik8_10mb.dat \
  --output /root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5c_10mb/r4_ppmd64_10mb_comp1/r4_ppmd64_10mb_1.cmix

# Run B (Compression 2)
python3 /root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5c_10mb/launch_012e5c_10mb.py \
  --confirm-authorized-run --run-id r4_ppmd64_10mb_comp2 --mode -c \
  --input /root/benchmark/enwik8_10mb.dat \
  --output /root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5c_10mb/r4_ppmd64_10mb_comp2/r4_ppmd64_10mb_2.cmix

# Run C (Independent Decompression)
python3 /root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5c_10mb/launch_012e5c_10mb.py \
  --confirm-authorized-run --run-id r4_ppmd64_10mb_dec --mode -d \
  --input /root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5c_10mb/r4_ppmd64_10mb_comp1/r4_ppmd64_10mb_1.cmix \
  --output /root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5c_10mb/r4_ppmd64_10mb_dec/r4_ppmd64_10mb_restored.dat
```

---

## 6. Final Verdict

**`PASS`**
