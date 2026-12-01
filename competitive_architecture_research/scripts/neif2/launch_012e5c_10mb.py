#!/usr/bin/env python3
"""Authorized Phase B launcher wrapper for unchanged run_012e5_10mb_instrumented.py."""
import argparse
import json
import os
import sys
import time

MON_DIR = "/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/monitor_012e5b"
sys.path.insert(0, MON_DIR)
import run_012e5_10mb_instrumented as mon  # noqa: E402

RES_DIR = "/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5c_10mb"


def main():
    parser = argparse.ArgumentParser(description="Authorized TASK012E5C launcher wrapping unchanged 012E5B monitor.")
    parser.add_argument("--confirm-authorized-run", action="store_true", help="Required explicit authorization interlock.")
    parser.add_argument("--run-id", required=True, help="Run ID (e.g., r4_ppmd64_10mb_comp1).")
    parser.add_argument("--mode", required=True, choices=["-c", "-d", "dummy"], help="Operation mode (-c, -d, or harmless dummy).")
    parser.add_argument("--input", help="Input file path (required for -c and -d).")
    parser.add_argument("--output", help="Output file path (required for -c and -d).")
    parser.add_argument("--run-dir", help="Optional override run directory (for dummy smoke tests).")
    args = parser.parse_args()

    if not args.confirm_authorized_run:
        print("LAUNCHER_INTERLOCK: Refusing execution without --confirm-authorized-run.", flush=True)
        raise SystemExit(2)

    if args.mode in ("-c", "-d") and (not args.input or not args.output):
        parser.error("--input and --output are required for -c and -d modes")

    run_dir = args.run_dir or os.path.join(RES_DIR, args.run_id)
    os.makedirs(run_dir, exist_ok=True)

    # Unchanged monitor preflight checks
    mon.verify_assets()
    mon.check_no_concurrent_cmix()
    mi = mon.read_meminfo()
    if mi["mem_avail_kb"] / 1024.0 < mon.MIN_MEM_AVAIL_MIB:
        raise RuntimeError(f"MemAvailable {mi['mem_avail_kb']/1024.0:.1f} MiB < {mon.MIN_MEM_AVAIL_MIB} MiB")
    if mi["swap_used_kb"] != 0:
        raise RuntimeError(f"SwapUsed {mi['swap_used_kb']} KiB != 0")

    if args.mode == "dummy":
        cmd = ["python3", "-c", "import time; time.sleep(1.1)"]
        res = mon.monitor_command(
            run_id=args.run_id,
            run_dir=run_dir,
            cmd=cmd,
            cwd=run_dir,
            proc_scan_interval_s=0.5,
            check_concurrent=True,
            enforce_ppmd_boundary=True,
        )
        print("DUMMY_SMOKE_RESULT:", json.dumps(res), flush=True)
        return

    weights_link = os.path.join(run_dir, os.path.basename(mon.WEIGHTS))
    if not os.path.lexists(weights_link):
        os.symlink(mon.WEIGHTS, weights_link)

    time_file = os.path.join(run_dir, "time_v.txt")
    env = os.environ.copy()
    env["CMIX_NEURAL_VOCAB"] = "208"
    cmd = ["/usr/bin/time", "-v", "-o", time_file, mon.R4_PPMD64_BIN, args.mode, mon.DICT, args.input, args.output]

    res = mon.monitor_command(
        run_id=args.run_id,
        run_dir=run_dir,
        cmd=cmd,
        cwd=run_dir,
        env=env,
        check_concurrent=True,
        enforce_ppmd_boundary=True,
    )
    summary_path = os.path.join(run_dir, "launcher_run_summary.json")
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2)
    print("RUN_COMPLETE:", json.dumps(res), flush=True)


if __name__ == "__main__":
    main()
