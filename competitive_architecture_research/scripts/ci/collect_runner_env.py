#!/usr/bin/env python3
"""Collect hosted-runner OS, CPU, RAM, disk, cgroup, swap, and toolchain telemetry."""
import json
import os
import platform
import shutil
import subprocess
import sys


def read_text(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return f.read().strip()
    except OSError:
        return None


def run_cmd(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        return r.stdout.strip() if r.returncode == 0 else f"rc={r.returncode}: {r.stderr.strip()}"
    except Exception as e:
        return f"err={e}"


def parse_meminfo():
    out = {}
    txt = read_text("/proc/meminfo") or ""
    for line in txt.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            if k in ("MemTotal", "MemFree", "MemAvailable", "SwapTotal", "SwapFree", "Shmem"):
                out[k] = v.strip()
    return out


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else "runner_env.json"
    du = shutil.disk_usage(".")
    env = {
        "platform": platform.platform(),
        "uname": " ".join(platform.uname()),
        "os_release": read_text("/etc/os-release"),
        "nproc": os.cpu_count(),
        "lscpu": run_cmd(["lscpu"]),
        "meminfo": parse_meminfo(),
        "disk_cwd_bytes": {"total": du.total, "used": du.used, "free": du.free},
        "df_h": run_cmd(["df", "-h", ".", "/tmp"]),
        "swaps": read_text("/proc/swaps"),
        "cgroup_v2": {
            "memory_max": read_text("/sys/fs/cgroup/memory.max"),
            "memory_current": read_text("/sys/fs/cgroup/memory.current"),
            "memory_swap_max": read_text("/sys/fs/cgroup/memory.swap.max"),
            "cpu_max": read_text("/sys/fs/cgroup/cpu.max"),
        },
        "cgroup_v1": {
            "memory_limit_in_bytes": read_text("/sys/fs/cgroup/memory/memory.limit_in_bytes"),
            "memsw_limit_in_bytes": read_text("/sys/fs/cgroup/memory/memory.memsw.limit_in_bytes"),
        },
        "toolchain": {
            "clangpp_18": run_cmd(["clang++-18", "--version"]),
            "lld_18": run_cmd(["lld-18", "--version"]),
            "make": run_cmd(["make", "--version"]).splitlines()[0] if run_cmd(["make", "--version"]) else None,
            "python3": sys.version.split()[0],
        },
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(env, f, indent=2)
    print(f"Runner env written to {out_path}: nproc={env['nproc']} MemTotal={env['meminfo'].get('MemTotal')} MemAvailable={env['meminfo'].get('MemAvailable')} DiskFreeGiB={du.free / (1024**3):.2f}")


if __name__ == "__main__":
    main()
