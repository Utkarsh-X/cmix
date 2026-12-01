#!/usr/bin/env python3
"""Instrumented Task Order 012E5B monitor (read-only/testable, no auto-launch of R4)."""
import argparse
import csv
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import time

SRC = "/root/cmix-neif-2.0-src"
R4_ORIG_DIR = "/root/cmix-neif-2.0-neural-stage3-alpha05"
R4_PPMD64_DIR = "/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64"
VDIR = "/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation"
MON_DIR = f"{VDIR}/monitor_012e5b"

CORPUS_10M = "/root/benchmark/enwik8_10mb.dat"
CORPUS_10M_BYTES = 10000000
CORPUS_10M_SHA = "5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97"
DICT = f"{SRC}/dictionary/english.dic"
WEIGHTS = f"{R4_PPMD64_DIR}/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5"
R4_PPMD64_BIN = f"{R4_PPMD64_DIR}/cmix_neural_r4"
R4_PPMD64_BYTES = 499896
R4_PPMD64_SHA = "4d11f5b6914e435d1a7ab3a83cc8d0637ec84ccdd55f4ce57e170dc0049a2e1f"

EXPECTED_ASSETS = [
    (CORPUS_10M, CORPUS_10M_BYTES, CORPUS_10M_SHA),
    (DICT, 520804, "0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535"),
    (WEIGHTS, 3744629, "729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563"),
    (R4_PPMD64_BIN, R4_PPMD64_BYTES, R4_PPMD64_SHA),
    (f"{R4_ORIG_DIR}/cmix_neural_r4", 499896, "450293fa105bd592a455630730173eb564c8839e3b7c7a839d51e3e13866880d"),
]

RSS_ABORT_KB = 7 * 1024 * 1024  # 7,340,032 KiB (7.00 GiB)
MAJFLT_ABORT_LIMIT = 5
PPMD_BOUNDARY_ABORT_KB = 80000
MIN_MEM_AVAIL_MIB = 7500.0
PROC_SCAN_INTERVAL_S = 10.0


def utc_now_iso():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="milliseconds")


def capture_paired_ts(t0_mono):
    utc_ts = utc_now_iso()
    t_mono = round(time.monotonic() - t0_mono, 4)
    return utc_ts, t_mono


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def verify_assets():
    checked = []
    for p, sz, sha in EXPECTED_ASSETS:
        asz, asha = os.path.getsize(p), sha256_file(p)
        if asz != sz or asha != sha:
            raise RuntimeError(f"Asset mismatch for {p}: {asz}/{sz} {asha}/{sha}")
        checked.append({"path": p, "bytes": asz, "sha256": asha})
    gst = subprocess.check_output(["git", "-C", SRC, "status", "-s"], text=True).strip()
    if gst:
        raise RuntimeError(f"Upstream dirty: {gst}")
    return checked


def read_meminfo(proc_root="/proc"):
    vals = {}
    with open(os.path.join(proc_root, "meminfo"), encoding="utf-8") as f:
        for l in f:
            parts = l.split()
            if len(parts) >= 2 and parts[1].isdigit():
                vals[parts[0].rstrip(":")] = int(parts[1])
    swap_total = vals.get("SwapTotal", 0)
    swap_free = vals.get("SwapFree", 0)
    return {
        "mem_total_kb": vals.get("MemTotal", 0),
        "mem_free_kb": vals.get("MemFree", 0),
        "mem_avail_kb": vals.get("MemAvailable", 0),
        "swap_total_kb": swap_total,
        "swap_free_kb": swap_free,
        "swap_used_kb": swap_total - swap_free,
        "swap_cached_kb": vals.get("SwapCached", 0),
        "shmem_kb": vals.get("Shmem", 0),
    }


def read_vmstat(proc_root="/proc"):
    vals = {"pswpin": 0, "pswpout": 0}
    with open(os.path.join(proc_root, "vmstat"), encoding="utf-8") as f:
        for l in f:
            parts = l.split()
            if len(parts) >= 2 and parts[0] in vals:
                vals[parts[0]] = int(parts[1])
    return vals


def read_swaps(proc_root="/proc"):
    try:
        with open(os.path.join(proc_root, "swaps"), encoding="utf-8", errors="replace") as f:
            return f.read()
    except Exception as e:
        return f"<error reading swaps: {e}>\n"


def scan_process_swap_inventory(proc_root="/proc"):
    """Scan /proc/<pid>/status safely; handles disappearing or unreadable PIDs."""
    inventory = []
    scanned = 0
    raced_or_inaccessible = 0
    try:
        entries = os.listdir(proc_root)
    except Exception as e:
        return {"scanned": 0, "raced_or_inaccessible": 0, "inventory": [], "error": str(e)}

    for name in entries:
        if not name.isdigit():
            continue
        pid = int(name)
        status_path = os.path.join(proc_root, name, "status")
        try:
            with open(status_path, encoding="utf-8", errors="replace") as f:
                txt = f.read()
        except (FileNotFoundError, ProcessLookupError, PermissionError, OSError):
            raced_or_inaccessible += 1
            continue
        scanned += 1
        pname = ""
        vmrss = 0
        vmswap = 0
        for line in txt.splitlines():
            if line.startswith("Name:"):
                pname = line.split(":", 1)[1].strip()
            elif line.startswith("VmRSS:"):
                toks = line.split()
                if len(toks) >= 2 and toks[1].isdigit():
                    vmrss = int(toks[1])
            elif line.startswith("VmSwap:"):
                toks = line.split()
                if len(toks) >= 2 and toks[1].isdigit():
                    vmswap = int(toks[1])
        inventory.append({
            "pid": pid,
            "name": pname,
            "vmrss_kb": vmrss,
            "vmswap_kb": vmswap,
        })
    inventory.sort(key=lambda x: (-x["vmswap_kb"], -x["vmrss_kb"], x["pid"]))
    return {
        "scanned": scanned,
        "raced_or_inaccessible": raced_or_inaccessible,
        "inventory": inventory,
        "error": None,
    }


def read_stat_faults(pid, proc_root="/proc"):
    with open(os.path.join(proc_root, str(pid), "stat"), encoding="utf-8", errors="replace") as f:
        s = f.read()
    rparen = s.rfind(")")
    if rparen < 0:
        return 0, 0
    rest = s[rparen + 2:].split()
    return int(rest[7]), int(rest[9])


def sample_proc(pid, run_dir, proc_root="/proc"):
    status = {}
    with open(os.path.join(proc_root, str(pid), "status"), encoding="utf-8") as f:
        for l in f:
            parts = l.split()
            if len(parts) >= 2 and parts[0].rstrip(":") in (
                "VmPeak", "VmSize", "VmRSS", "VmHWM", "RssAnon", "RssFile", "RssShmem", "VmSwap"
            ):
                status[parts[0].rstrip(":")] = int(parts[1])
    minflt_live, majflt_live = read_stat_faults(pid, proc_root=proc_root)
    rollup = {}
    try:
        with open(os.path.join(proc_root, str(pid), "smaps_rollup"), encoding="utf-8") as f:
            for l in f:
                parts = l.split()
                if len(parts) >= 2 and parts[0].rstrip(":") in (
                    "Rss", "Pss", "AnonHugePages", "ShmemPmdMapped", "Private_Dirty", "Shared_Clean"
                ):
                    rollup[parts[0].rstrip(":")] = int(parts[1])
    except Exception:
        pass
    ppm_sz, ppm_blk = -1, -1
    ppmp = os.path.join(run_dir, "ppm.page")
    if os.path.exists(ppmp):
        try:
            st = os.stat(ppmp)
            ppm_sz = st.st_size
            ppm_blk = st.st_blocks * 512
        except FileNotFoundError:
            pass
    return status, rollup, minflt_live, majflt_live, ppm_sz, ppm_blk


def evaluate_abort_condition(mi, st, majflt_live, shmem, enforce_ppmd_boundary=True):
    """Preserves exact strict zero-system-wide-swap and resource-safety abort policy."""
    vmrss = st.get("VmRSS", 0)
    vmswap = st.get("VmSwap", 0)
    if vmrss > RSS_ABORT_KB:
        return f"VmRSS {vmrss} KiB > 7.00 GiB limit"
    if mi["swap_used_kb"] > 0 or vmswap > 0:
        return f"Swap detected: sys={mi['swap_used_kb']} proc={vmswap}"
    if majflt_live > MAJFLT_ABORT_LIMIT:
        return f"majflt_live={majflt_live} > 5"
    if enforce_ppmd_boundary and shmem > PPMD_BOUNDARY_ABORT_KB:
        return f"PPMd RssShmem {shmem} KiB exceeded 64 MiB boundary ({PPMD_BOUNDARY_ABORT_KB} KiB)"
    return None


def write_abort_snapshot(
    run_dir,
    aborted_reason,
    utc_ts,
    t_mono_s,
    target_pid,
    meminfo_snap,
    vmstat_snap,
    swaps_txt,
    proc_inv,
    child_status,
    child_rollup,
    minflt_live,
    majflt_live,
):
    """Best-effort abort snapshot writer; errors are recorded, never suppress abort."""
    errors = []
    snap_path = os.path.join(run_dir, "abort_snapshot.json")
    inv_csv_path = os.path.join(run_dir, "abort_process_inventory.csv")
    swaps_path = os.path.join(run_dir, "abort_swaps.txt")

    try:
        with open(swaps_path, "w", encoding="utf-8") as f:
            f.write(swaps_txt)
            f.flush()
    except Exception as e:
        errors.append(f"swaps_write_failed: {e}")

    try:
        with open(inv_csv_path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["pid", "name", "vmrss_kb", "vmswap_kb"])
            for row in proc_inv.get("inventory", []):
                w.writerow([row["pid"], row["name"], row["vmrss_kb"], row["vmswap_kb"]])
            f.flush()
    except Exception as e:
        errors.append(f"inv_csv_write_failed: {e}")

    payload = {
        "abort_reason": aborted_reason,
        "utc_ts": utc_ts,
        "t_mono_s": t_mono_s,
        "target_pid": target_pid,
        "meminfo": meminfo_snap,
        "vmstat": vmstat_snap,
        "child_final": {
            "status": child_status,
            "smaps_rollup": child_rollup,
            "minflt_live": minflt_live,
            "majflt_live": majflt_live,
        },
        "process_inventory_summary": {
            "scanned": proc_inv.get("scanned", 0),
            "raced_or_inaccessible": proc_inv.get("raced_or_inaccessible", 0),
            "nonzero_vmswap_count": sum(1 for x in proc_inv.get("inventory", []) if x["vmswap_kb"] > 0),
            "scan_error": proc_inv.get("error"),
        },
        "diagnostic_write_errors": errors,
    }
    try:
        with open(snap_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
            f.flush()
    except Exception as e:
        errors.append(f"json_write_failed: {e}")
    return errors


def check_no_concurrent_cmix(allowed_pids=()):
    ps = subprocess.run(["pgrep", "-af", "cmix|clang|make|wrt_preflight"], text=True, capture_output=True)
    own_pids = {os.getpid(), os.getppid(), *allowed_pids}
    bad = []
    for l in ps.stdout.splitlines():
        if not l.strip():
            continue
        pid_str = l.split(None, 1)[0]
        if pid_str.isdigit() and int(pid_str) in own_pids:
            continue
        if any(x in l for x in ("run_012e5_10mb_instrumented", "pgrep", "/usr/bin/time")):
            continue
        bad.append(l)
    if bad:
        raise RuntimeError(f"Concurrent cmix/build detected: {bad}")


def find_cmix_child(time_pid, proc_root="/proc"):
    if proc_root != "/proc":
        return None
    out = subprocess.run(["pgrep", "-P", str(time_pid)], text=True, capture_output=True)
    for tok in out.stdout.split():
        if tok.isdigit():
            return int(tok)
    return None


def monitor_command(
    run_id,
    run_dir,
    cmd,
    cwd=None,
    env=None,
    proc_root="/proc",
    proc_scan_interval_s=PROC_SCAN_INTERVAL_S,
    poll_fast_s=0.20,
    poll_slow_s=0.50,
    check_concurrent=True,
    enforce_ppmd_boundary=True,
    on_abort_before_kill=None,
):
    """Generic monitored runner used by both production and synthetic/dummy tests."""
    os.makedirs(run_dir, exist_ok=True)
    log_path = os.path.join(run_dir, "monitor.log")
    tl_path = os.path.join(run_dir, "telemetry.csv")
    vmstat_path = os.path.join(run_dir, "system_vmstat.csv")
    per_proc_path = os.path.join(run_dir, "periodic_nonzero_swap_processes.csv")
    stdout_path = os.path.join(run_dir, "stdout.txt")
    stderr_path = os.path.join(run_dir, "stderr.txt")

    t0 = time.monotonic()
    monitor_init_utc = utc_now_iso()

    with open(log_path, "w", encoding="utf-8") as log_fp, \
         open(tl_path, "w", newline="", encoding="utf-8") as tl_fp, \
         open(vmstat_path, "w", newline="", encoding="utf-8") as vm_fp, \
         open(per_proc_path, "w", newline="", encoding="utf-8") as pp_fp, \
         open(stdout_path, "w", encoding="utf-8") as out_fp, \
         open(stderr_path, "w", encoding="utf-8") as err_fp:

        tl_w = csv.writer(tl_fp)
        tl_w.writerow([
            "utc_ts", "t_mono_s", "pid",
            "VmRSS_kB", "VmHWM_kB", "RssAnon_kB", "RssShmem_kB", "RssFile_kB", "VmSwap_kB",
            "RollupRss_kB", "RollupPss_kB", "AnonHugePages_kB", "ShmemPmdMapped_kB",
            "minflt_live", "majflt_live", "ppm_page_size_B", "ppm_page_disk_B",
            "MemTotal_kB", "MemFree_kB", "MemAvailable_kB",
            "SwapTotal_kB", "SwapFree_kB", "SysSwapUsed_kB", "SwapCached_kB", "Shmem_kB",
        ])

        vm_w = csv.writer(vm_fp)
        vm_w.writerow(["utc_ts", "t_mono_s", "pswpin", "pswpout"])

        pp_w = csv.writer(pp_fp)
        pp_w.writerow(["utc_ts", "t_mono_s", "scanned_procs", "raced_or_inaccessible", "pid", "name", "vmrss_kb", "vmswap_kb"])

        log_fp.write(f"monitor_init_utc={monitor_init_utc} run_id={run_id}\n")
        popen_utc, popen_mono_s = capture_paired_ts(t0)
        proc = subprocess.Popen(cmd, cwd=cwd or run_dir, env=env, stdout=out_fp, stderr=err_fp)
        log_fp.write(f"popen_utc={popen_utc} popen_mono_s={popen_mono_s} pid={proc.pid}\n")
        log_fp.flush()

        child_pid = None
        child_detected_utc = None
        child_detected_mono_s = None
        last_proc_scan_mono = -1e9
        aborted_reason = None
        poll_iter = 0
        samples = 0

        while proc.poll() is None:
            utc_ts, dt = capture_paired_ts(t0)
            if child_pid is None and os.path.basename(cmd[0]) == "time":
                child_pid = find_cmix_child(proc.pid, proc_root=proc_root)
                if child_pid is not None:
                    child_detected_utc, child_detected_mono_s = utc_ts, dt
                    log_fp.write(f"child_detected_utc={utc_ts} child_detected_mono_s={dt} child_pid={child_pid}\n")
            target_pid = child_pid or proc.pid
            try:
                st, ru, minflt_live, majflt_live, ppm_sz, ppm_blk = sample_proc(target_pid, run_dir, proc_root=proc_root)
            except FileNotFoundError:
                time.sleep(0.05)
                continue

            mi = read_meminfo(proc_root=proc_root)
            vm = read_vmstat(proc_root=proc_root)
            vmrss = st.get("VmRSS", 0)
            shmem = st.get("RssShmem", 0)
            ahp = ru.get("AnonHugePages", 0)

            tl_w.writerow([
                utc_ts, dt, target_pid,
                vmrss, st.get("VmHWM", 0), st.get("RssAnon", 0), shmem, st.get("RssFile", 0), st.get("VmSwap", 0),
                ru.get("Rss", 0), ru.get("Pss", 0), ahp, ru.get("ShmemPmdMapped", 0),
                minflt_live, majflt_live, ppm_sz, ppm_blk,
                mi["mem_total_kb"], mi["mem_free_kb"], mi["mem_avail_kb"],
                mi["swap_total_kb"], mi["swap_free_kb"], mi["swap_used_kb"], mi["swap_cached_kb"], mi["shmem_kb"],
            ])
            vm_w.writerow([utc_ts, dt, vm["pswpin"], vm["pswpout"]])
            samples += 1

            if (dt - last_proc_scan_mono) >= proc_scan_interval_s:
                last_proc_scan_mono = dt
                inv = scan_process_swap_inventory(proc_root=proc_root)
                nz = [x for x in inv["inventory"] if x["vmswap_kb"] > 0]
                if nz:
                    for x in nz:
                        pp_w.writerow([utc_ts, dt, inv["scanned"], inv["raced_or_inaccessible"], x["pid"], x["name"], x["vmrss_kb"], x["vmswap_kb"]])
                else:
                    pp_w.writerow([utc_ts, dt, inv["scanned"], inv["raced_or_inaccessible"], "", "", 0, 0])
                pp_fp.flush()

            if check_concurrent and (poll_iter % 20 == 0):
                allowed = (proc.pid, child_pid) if child_pid else (proc.pid,)
                check_no_concurrent_cmix(allowed_pids=allowed)
            poll_iter += 1

            aborted_reason = evaluate_abort_condition(mi, st, majflt_live, shmem, enforce_ppmd_boundary=enforce_ppmd_boundary)
            if aborted_reason:
                abort_utc, abort_mono_s = capture_paired_ts(t0)
                log_fp.write(f"abort_triggered_utc={abort_utc} abort_mono_s={abort_mono_s} reason={aborted_reason}\n")
                swaps_txt = read_swaps(proc_root=proc_root)
                abort_inv = scan_process_swap_inventory(proc_root=proc_root)
                write_abort_snapshot(
                    run_dir=run_dir,
                    aborted_reason=aborted_reason,
                    utc_ts=abort_utc,
                    t_mono_s=abort_mono_s,
                    target_pid=target_pid,
                    meminfo_snap=mi,
                    vmstat_snap=vm,
                    swaps_txt=swaps_txt,
                    proc_inv=abort_inv,
                    child_status=st,
                    child_rollup=ru,
                    minflt_live=minflt_live,
                    majflt_live=majflt_live,
                )
                for fp in (tl_fp, vm_fp, pp_fp, log_fp):
                    try:
                        fp.flush()
                    except Exception:
                        pass
                if on_abort_before_kill is not None:
                    on_abort_before_kill(proc, child_pid)
                if child_pid:
                    subprocess.run(["kill", "-9", str(child_pid)], check=False)
                proc.kill()
                break

            time.sleep(poll_fast_s if dt < 15.0 else poll_slow_s)

        rc = proc.wait()
        end_utc, end_mono_s = capture_paired_ts(t0)
        log_fp.write(f"end_utc={end_utc} end_mono_s={end_mono_s} rc={rc} samples={samples}\n")

    return {
        "run_id": run_id,
        "run_dir": run_dir,
        "rc": rc,
        "aborted_reason": aborted_reason,
        "samples": samples,
        "monitor_init_utc": monitor_init_utc,
        "popen_utc": popen_utc,
        "popen_mono_s": popen_mono_s,
        "child_detected_utc": child_detected_utc,
        "child_detected_mono_s": child_detected_mono_s,
        "end_utc": end_utc,
        "end_mono_s": end_mono_s,
    }


def main():
    parser = argparse.ArgumentParser(description="Instrumented 012E5B monitor (requires explicit --confirm-authorized-run).")
    parser.add_argument("--confirm-authorized-run", action="store_true", help="Safety interlock; refuses to run R4 unless explicitly authorized.")
    args = parser.parse_args()
    if not args.confirm_authorized_run:
        print("SAFE_INTERLOCK: Refusing to launch R4 compression without explicit authorization (--confirm-authorized-run).")
        raise SystemExit(2)
    verify_assets()
    mi = read_meminfo()
    if mi["mem_avail_kb"] / 1024.0 < MIN_MEM_AVAIL_MIB or mi["swap_used_kb"] != 0:
        raise RuntimeError(f"Preflight failed: MemAvailable={mi['mem_avail_kb']/1024.0:.1f} MiB SwapUsed={mi['swap_used_kb']} KiB")


if __name__ == "__main__":
    main()
