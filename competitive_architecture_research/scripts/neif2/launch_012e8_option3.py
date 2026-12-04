#!/usr/bin/env python3
"""Authorized TASK012E8 launcher wrapping 012E5B monitor with fail-closed fixture & binary checks."""
import argparse
import hashlib
import json
import os
import sys

MON_DIR = "/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/monitor_012e5b"
sys.path.insert(0, MON_DIR)
import run_012e5_10mb_instrumented as mon  # noqa: E402

BINARIES = {
    "opt3": (
        "/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd-option3/cmix_neural_r4",
        500664,
        "8187831db3dd1ddfd34b2b86eb406b2894b757bb2ff92b35a75713a6e0a8e63f",
        "/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd-option3/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5",
        270000,
    ),
    "opt3_diag": (
        "/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd-option3-diag/cmix_neural_r4",
        501816,
        "1652b63e257922512a85bc70b0c909f48727633289d6351e4b4935128830d7e4",
        "/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd-option3-diag/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5",
        270000,
    ),
    "opt2": (
        "/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64/cmix_neural_r4",
        499896,
        "4d11f5b6914e435d1a7ab3a83cc8d0637ec84ccdd55f4ce57e170dc0049a2e1f",
        "/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5",
        80000,
    ),
}

DICT = "/root/cmix-neif-2.0-src/dictionary/english.dic"
DICT_BYTES = 520804
DICT_SHA = "0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535"
WEIGHTS_BYTES = 3744629
WEIGHTS_SHA = "729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563"
RES_DIR = "/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd-option3-validation/results_012e8"


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description="Authorized TASK012E8 fail-closed launcher.")
    parser.add_argument("--confirm-authorized-run", action="store_true")
    parser.add_argument("--variant", required=True, choices=list(BINARIES.keys()))
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--mode", required=True, choices=["-c", "-d"])
    parser.add_argument("--input", required=True)
    parser.add_argument("--expected-input-bytes", type=int, required=True)
    parser.add_argument("--expected-input-sha256", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--run-dir")
    args = parser.parse_args()

    if not args.confirm_authorized_run:
        print("LAUNCHER_INTERLOCK: Refusing execution without --confirm-authorized-run.", flush=True)
        raise SystemExit(2)

    bin_path, bin_bytes, bin_sha, weights_path, ppmd_abort_kb = BINARIES[args.variant]
    mon.PPMD_BOUNDARY_ABORT_KB = ppmd_abort_kb

    # Fail-closed asset and fixture verification
    if os.path.getsize(bin_path) != bin_bytes or sha256_file(bin_path) != bin_sha:
        raise RuntimeError(f"Binary integrity mismatch: {bin_path}")
    if os.path.getsize(DICT) != DICT_BYTES or sha256_file(DICT) != DICT_SHA:
        raise RuntimeError(f"Dictionary integrity mismatch: {DICT}")
    if os.path.getsize(weights_path) != WEIGHTS_BYTES or sha256_file(weights_path) != WEIGHTS_SHA:
        raise RuntimeError(f"Weights integrity mismatch: {weights_path}")
    if os.path.getsize(args.input) != args.expected_input_bytes or sha256_file(args.input) != args.expected_input_sha256:
        raise RuntimeError(f"Input fixture integrity mismatch: {args.input}")

    run_dir = args.run_dir or os.path.join(RES_DIR, args.run_id)
    if os.path.exists(run_dir):
        raise RuntimeError(f"Refusing to reuse existing run directory: {run_dir}")
    os.makedirs(run_dir, exist_ok=False)

    mon.check_no_concurrent_cmix()
    mi = mon.read_meminfo()
    if mi["mem_avail_kb"] / 1024.0 < mon.MIN_MEM_AVAIL_MIB:
        raise RuntimeError(f"MemAvailable {mi['mem_avail_kb']/1024.0:.1f} MiB < {mon.MIN_MEM_AVAIL_MIB} MiB")
    if mi["swap_used_kb"] != 0:
        raise RuntimeError(f"SwapUsed {mi['swap_used_kb']} KiB != 0")

    os.symlink(weights_path, os.path.join(run_dir, os.path.basename(weights_path)))

    time_file = os.path.join(run_dir, "time_v.txt")
    env = os.environ.copy()
    env["CMIX_NEURAL_VOCAB"] = "208"
    env["CMIX_PPMD_PAGE_TRACE"] = "1"
    cmd = ["/usr/bin/time", "-v", "-o", time_file, bin_path, args.mode, DICT, args.input, args.output]

    res = mon.monitor_command(
        run_id=args.run_id,
        run_dir=run_dir,
        cmd=cmd,
        cwd=run_dir,
        env=env,
        check_concurrent=True,
        enforce_ppmd_boundary=True,
    )
    with open(os.path.join(run_dir, "launcher_run_summary.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2)
    print("RUN_COMPLETE:", json.dumps(res), flush=True)


if __name__ == "__main__":
    main()
