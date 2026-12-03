#!/usr/bin/env python3
"""Authorized TASK012E7 Option 3 launcher wrapping 012E5B monitor instrumentation."""
import argparse
import hashlib
import json
import os
import sys

MON_DIR = "/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/monitor_012e5b"
sys.path.insert(0, MON_DIR)
import run_012e5_10mb_instrumented as mon  # noqa: E402

OPT3_DIR = "/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd-option3"
OPT3_BIN = f"{OPT3_DIR}/cmix_neural_r4"
OPT3_BIN_BYTES = 500664
OPT3_BIN_SHA = "8187831db3dd1ddfd34b2b86eb406b2894b757bb2ff92b35a75713a6e0a8e63f"
DICT = "/root/cmix-neif-2.0-src/dictionary/english.dic"
DICT_SHA = "0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535"
WEIGHTS = f"{OPT3_DIR}/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5"
WEIGHTS_SHA = "729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563"

RES_DIR = "/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd-option3-validation"

# Configure Option 3 PPMd boundary (256 MiB max + 8 KiB mirror + margin) while keeping
# all other safety thresholds (7,340,032 KiB RSS, 5 majflt, 0 KiB swap, 7,500 MiB MemAvail) identical.
mon.PPMD_BOUNDARY_ABORT_KB = 270000


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def verify_opt3_assets(input_path):
    assert os.path.getsize(OPT3_BIN) == OPT3_BIN_BYTES
    assert sha256_file(OPT3_BIN) == OPT3_BIN_SHA, "Option 3 binary hash mismatch"
    assert sha256_file(DICT) == DICT_SHA, "Dictionary hash mismatch"
    assert sha256_file(WEIGHTS) == WEIGHTS_SHA, "Weights hash mismatch"
    assert os.path.isfile(input_path), f"Missing input: {input_path}"


def main():
    parser = argparse.ArgumentParser(description="Authorized TASK012E7 Option 3 launcher.")
    parser.add_argument("--confirm-authorized-run", action="store_true", help="Required explicit authorization interlock.")
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--mode", required=True, choices=["-c", "-d"])
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--run-dir", help="Optional override run directory.")
    args = parser.parse_args()

    if not args.confirm_authorized_run:
        print("LAUNCHER_INTERLOCK: Refusing execution without --confirm-authorized-run.", flush=True)
        raise SystemExit(2)

    run_dir = args.run_dir or os.path.join(RES_DIR, args.run_id)
    if os.path.exists(run_dir):
        raise RuntimeError(f"Refusing to reuse existing run directory: {run_dir}")
    os.makedirs(run_dir, exist_ok=False)

    verify_opt3_assets(args.input)
    mon.check_no_concurrent_cmix()
    mi = mon.read_meminfo()
    if mi["mem_avail_kb"] / 1024.0 < mon.MIN_MEM_AVAIL_MIB:
        raise RuntimeError(f"MemAvailable {mi['mem_avail_kb']/1024.0:.1f} MiB < {mon.MIN_MEM_AVAIL_MIB} MiB")
    if mi["swap_used_kb"] != 0:
        raise RuntimeError(f"SwapUsed {mi['swap_used_kb']} KiB != 0")

    weights_link = os.path.join(run_dir, os.path.basename(WEIGHTS))
    os.symlink(WEIGHTS, weights_link)

    time_file = os.path.join(run_dir, "time_v.txt")
    env = os.environ.copy()
    env["CMIX_NEURAL_VOCAB"] = "208"
    env["CMIX_PPMD_PAGE_TRACE"] = "1"
    cmd = ["/usr/bin/time", "-v", "-o", time_file, OPT3_BIN, args.mode, DICT, args.input, args.output]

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
