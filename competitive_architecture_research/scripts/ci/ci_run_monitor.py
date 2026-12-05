#!/usr/bin/env python3
"""
Low-overhead live process & swap/paging monitor for CMIX CI runs.
Wraps `/usr/bin/time -v` and samples `/proc/<pid>/status`, `/proc/<pid>/stat`,
`/proc/vmstat`, and `ppm.page` every `--interval` seconds.
Enforces early termination if memory/swap/wall limits are breached.
"""
import argparse
import json
import os
import signal
import subprocess
import sys
import time


def read_proc_status(pid):
    out = {}
    try:
        with open(f"/proc/{pid}/status", "r", encoding="utf-8") as f:
            for line in f:
                if ":" not in line:
                    continue
                k, v = line.split(":", 1)
                if k in ("VmRSS", "VmHWM", "RssAnon", "RssFile", "RssShmem", "VmSwap", "VmSize"):
                    parts = v.strip().split()
                    if parts and parts[0].isdigit():
                        out[k + "_kib"] = int(parts[0])
    except OSError:
        pass
    return out


def read_proc_majflt(pid):
    try:
        with open(f"/proc/{pid}/stat", "r", encoding="utf-8") as f:
            txt = f.read()
        rparen = txt.rfind(")")
        if rparen < 0:
            return None
        fields = txt[rparen + 2:].split()
        # field index 9 = minflt, 11 = majflt (0-based after state, i.e. 12th field overall -> index 9)
        if len(fields) > 9:
            return int(fields[9])
    except OSError:
        pass
    return None


def read_vmstat_swap():
    res = {}
    try:
        with open("/proc/vmstat", "r", encoding="utf-8") as f:
            for line in f:
                parts = line.split()
                if len(parts) == 2 and parts[0] in ("pswpin", "pswpout"):
                    res[parts[0]] = int(parts[1])
    except OSError:
        pass
    return res


def read_ppmpage_stat(cwd):
    p = os.path.join(cwd, "ppm.page")
    try:
        st = os.stat(p)
        return {"logical_bytes": st.st_size, "allocated_bytes": st.st_blocks * 512}
    except OSError:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--telemetry-out", required=True)
    ap.add_argument("--time-out", required=True)
    ap.add_argument("--stderr-out", required=True)
    ap.add_argument("--cwd", required=True)
    ap.add_argument("--interval", type=float, default=1.0)
    ap.add_argument("--max-rss-kib", type=int, default=14_000_000)
    ap.add_argument("--max-shmem-kib", type=int, default=270_000)
    ap.add_argument("--max-swap-kib", type=int, default=0)
    ap.add_argument("--max-sys-swap-pages", type=int, default=0)
    ap.add_argument("--max-majflt", type=int, default=20)
    ap.add_argument("--max-wall-s", type=float, default=12600.0)
    ap.add_argument("cmd", nargs=argparse.REMAINDER)
    args = ap.parse_args()

    cmd = args.cmd
    if cmd and cmd[0] == "--":
        cmd = cmd[1:]
    if not cmd:
        print("No command provided", file=sys.stderr)
        sys.exit(2)

    wrapped = ["/usr/bin/time", "-v", "-o", args.time_out] + cmd
    vm0 = read_vmstat_swap()
    if not {"pswpin", "pswpout"}.issubset(vm0):
        print("Cannot read pswpin and pswpout from /proc/vmstat; refusing unmonitored run", file=sys.stderr)
        sys.exit(2)
    if args.interval <= 0 or args.max_sys_swap_pages < 0:
        print("Invalid monitor interval or system-swap limit", file=sys.stderr)
        sys.exit(2)
    t0 = time.monotonic()

    stderr_f = open(args.stderr_out, "wb")
    proc = subprocess.Popen(wrapped, cwd=args.cwd, stderr=stderr_f)

    samples = 0
    peak = {
        "VmRSS_kib": 0,
        "VmHWM_kib": 0,
        "RssAnon_kib": 0,
        "RssFile_kib": 0,
        "RssShmem_kib": 0,
        "VmSwap_kib": 0,
        "VmSize_kib": 0,
        "majflt": 0,
        "ppmpage_logical_bytes": 0,
        "ppmpage_allocated_bytes": 0,
    }
    termination_reason = "normal_exit"
    aborted = False

    def find_child_pid(parent_pid):
        # /usr/bin/time spawns the actual cmix binary as a direct child
        try:
            for entry in os.listdir("/proc"):
                if not entry.isdigit():
                    continue
                try:
                    with open(f"/proc/{entry}/stat", "r", encoding="utf-8") as sf:
                        txt = sf.read()
                    rp = txt.rfind(")")
                    if rp >= 0:
                        ppid = int(txt[rp + 2:].split()[1])
                        if ppid == parent_pid:
                            return int(entry)
                except OSError:
                    continue
        except OSError:
            pass
        return parent_pid

    while True:
        rc = proc.poll()
        target_pid = find_child_pid(proc.pid)
        st = read_proc_status(target_pid)
        maj = read_proc_majflt(target_pid)
        pp = read_ppmpage_stat(args.cwd)
        vm_now = read_vmstat_swap()
        sys_swap_delta_pages = None
        if {"pswpin", "pswpout"}.issubset(vm0) and {"pswpin", "pswpout"}.issubset(vm_now):
            sys_swap_delta_pages = (
                (vm_now["pswpin"] - vm0["pswpin"]) +
                (vm_now["pswpout"] - vm0["pswpout"])
            )
        if st:
            samples += 1
            for k in ("VmRSS_kib", "VmHWM_kib", "RssAnon_kib", "RssFile_kib", "RssShmem_kib", "VmSwap_kib", "VmSize_kib"):
                if k in st and st[k] > peak[k]:
                    peak[k] = st[k]
        if maj is not None and maj > peak["majflt"]:
            peak["majflt"] = maj
        if pp:
            peak["ppmpage_logical_bytes"] = max(peak["ppmpage_logical_bytes"], pp["logical_bytes"])
            peak["ppmpage_allocated_bytes"] = max(peak["ppmpage_allocated_bytes"], pp["allocated_bytes"])

        elapsed = time.monotonic() - t0
        if rc is not None:
            break

        viol = None
        if st.get("VmRSS_kib", 0) > args.max_rss_kib:
            viol = f"rss_limit_exceeded:{st['VmRSS_kib']}>{args.max_rss_kib}"
        elif st.get("RssShmem_kib", 0) > args.max_shmem_kib:
            viol = f"shmem_limit_exceeded:{st['RssShmem_kib']}>{args.max_shmem_kib}"
        elif st.get("VmSwap_kib", 0) > args.max_swap_kib:
            viol = f"swap_limit_exceeded:{st['VmSwap_kib']}>{args.max_swap_kib}"
        elif sys_swap_delta_pages is None:
            viol = "system_swap_telemetry_unavailable"
        elif sys_swap_delta_pages > args.max_sys_swap_pages:
            viol = f"system_swap_pages_exceeded:{sys_swap_delta_pages}>{args.max_sys_swap_pages}"
        elif (maj or 0) > args.max_majflt:
            viol = f"majflt_limit_exceeded:{maj}>{args.max_majflt}"
        elif elapsed > args.max_wall_s:
            viol = f"wall_limit_exceeded:{elapsed:.1f}>{args.max_wall_s}"

        if viol:
            aborted = True
            termination_reason = viol
            try:
                os.kill(target_pid, signal.SIGTERM)
                proc.terminate()
            except OSError:
                pass
            time.sleep(2.0)
            if proc.poll() is None:
                try:
                    os.kill(target_pid, signal.SIGKILL)
                    proc.kill()
                except OSError:
                    pass
            rc = proc.wait()
            break

        time.sleep(args.interval)

    wall_s = time.monotonic() - t0
    stderr_f.close()
    vm1 = read_vmstat_swap()

    # Parse /usr/bin/time -v for backup peak RSS & majflt
    time_max_rss_kib = None
    time_majflt = None
    try:
        with open(args.time_out, "r", encoding="utf-8", errors="replace") as tf:
            for line in tf:
                if "Maximum resident set size" in line:
                    time_max_rss_kib = int(line.split(":")[-1].strip())
                elif "Major (requiring I/O) page faults" in line:
                    time_majflt = int(line.split(":")[-1].strip())
    except OSError:
        pass

    if time_max_rss_kib is not None and time_max_rss_kib > peak["VmRSS_kib"]:
        peak["VmRSS_kib"] = time_max_rss_kib
    if time_majflt is not None and time_majflt > peak["majflt"]:
        peak["majflt"] = time_majflt

    if rc != 0 and not aborted:
        termination_reason = f"nonzero_exit:{rc}"

    ppmd_trace_lines = []
    try:
        with open(args.stderr_out, "r", encoding="utf-8", errors="replace") as sf:
            for line in sf:
                if "[PPMD_TRACE]" in line or "[Z3_TRACE]" in line:
                    ppmd_trace_lines.append(line.strip())
    except OSError:
        pass

    telemetry = {
        "exit_code": rc,
        "aborted": aborted,
        "termination_reason": termination_reason,
        "wall_seconds": round(wall_s, 3),
        "samples": samples,
        "peak": peak,
        "time_v_max_rss_kib": time_max_rss_kib,
        "time_v_majflt": time_majflt,
        "sys_pswpin_delta": (vm1.get("pswpin", 0) - vm0.get("pswpin", 0)) if vm0 and vm1 else None,
        "sys_pswpout_delta": (vm1.get("pswpout", 0) - vm0.get("pswpout", 0)) if vm0 and vm1 else None,
        "sys_swap_total_delta_pages": (
            (vm1.get("pswpin", 0) - vm0.get("pswpin", 0)) +
            (vm1.get("pswpout", 0) - vm0.get("pswpout", 0))
        ) if vm0 and vm1 else None,
        "limits": {
            "max_rss_kib": args.max_rss_kib,
            "max_shmem_kib": args.max_shmem_kib,
            "max_swap_kib": args.max_swap_kib,
            "max_sys_swap_pages": args.max_sys_swap_pages,
            "max_majflt": args.max_majflt,
            "max_wall_s": args.max_wall_s,
        },
        "trace_events": ppmd_trace_lines,
    }
    with open(args.telemetry_out, "w", encoding="utf-8") as f:
        json.dump(telemetry, f, indent=2)

    print(f"Monitor finished: rc={rc} reason={termination_reason} wall={wall_s:.2f}s peak_VmRSS={peak['VmRSS_kib']}KiB peak_RssShmem={peak['RssShmem_kib']}KiB peak_VmSwap={peak['VmSwap_kib']}KiB majflt={peak['majflt']}")
    sys.exit(rc)


if __name__ == "__main__":
    main()
