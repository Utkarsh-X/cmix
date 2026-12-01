#!/usr/bin/env python3
"""Controlled Task Order 012D2 10MB clean production runner (R1 vs R2).
Enforces all mandatory Section 5/6/7 pre-run and live memory/PPMd/majflt stop gates:
  - MemAvailable >= 7,500 MiB, SwapUsed == 0, zero concurrent cmix/build processes
  - Live VmRSS <= 7.00 GiB (7,340,032 KiB) [hard ceiling 8.00 GiB]
  - Live SysSwapUsed == 0 and proc VmSwap == 0
  - Live proc majflt <= 5
  - Live PPMd clamp check: once RssShmem shrinks <= 80,000 KiB (~64 MiB), abort if > 131,072 KiB (128 MiB)
  - Never proceeds to R2 if R1 fails roundtrip or any gate
Usage:
  python3 run_012d2.py --self-check
  python3 run_012d2.py --phase r1
  python3 run_012d2.py --phase r2
"""
import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import time

SRC_DIR = "/root/cmix-neif-2.0-src"
S2_PROD = "/root/cmix-neif-2.0-neural-stage2"
SV = "/root/cmix-neif-2.0-neural-stage2-validation"
RES = f"{SV}/results_012d2"

CORPUS_10MB = "/root/benchmark/enwik8_10mb.dat"
CORPUS_10MB_BYTES = 10000000
CORPUS_10MB_SHA256 = "5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97"

DICT = f"{SRC_DIR}/dictionary/english.dic"
WEIGHTS = f"{SV}/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5"
R1_BIN = f"{S2_PROD}/cmix_neural_r1"
R2_BIN = f"{S2_PROD}/cmix_neural_r2"

EXPECTED_ASSETS = [
    (CORPUS_10MB, CORPUS_10MB_BYTES, CORPUS_10MB_SHA256),
    (DICT, 520804, "0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535"),
    (WEIGHTS, 3744629, "729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563"),
    (R1_BIN, 433080, "aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8"),
    (R2_BIN, 444344, "3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea"),
]

RSS_ABORT_KB = 7 * 1024 * 1024  # 7.00 GiB = 7,340,032 KiB
MAJFLT_ABORT_LIMIT = 5
PPMD_CLAMP_THRESHOLD_KB = 80000   # ~78 MiB (expect ~65,544 KiB after shrink)
PPMD_REGROWTH_ABORT_KB = 131072   # 128 MiB ceiling once clamped
PPMD_UNSHRUNK_TIMEOUT_S = 120.0   # if past 120s and still >128 MiB after hitting >200 MiB, fail


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def verify_all_assets():
    checked = []
    for p, sz, sha in EXPECTED_ASSETS:
        if not os.path.exists(p):
            raise RuntimeError(f"Missing immutable asset: {p}")
        asz, asha = os.path.getsize(p), sha256_file(p)
        if asz != sz or asha != sha:
            raise RuntimeError(f"Asset integrity mismatch for {p}: size {asz}!={sz} or sha {asha}!={sha}")
        checked.append({"path": p, "bytes": asz, "sha256": asha})
    git_st = subprocess.check_output(["git", "-C", SRC_DIR, "status", "-s"], text=True).strip()
    if git_st:
        raise RuntimeError(f"Upstream repository dirty: {git_st}")
    return checked


def read_meminfo():
    vals = {}
    with open("/proc/meminfo", encoding="utf-8") as f:
        for l in f:
            parts = l.split()
            if len(parts) >= 2:
                vals[parts[0].rstrip(":")] = int(parts[1])
    swap_used_kb = vals.get("SwapTotal", 0) - vals.get("SwapFree", 0)
    return {
        "mem_total_kb": vals.get("MemTotal", 0),
        "mem_free_kb": vals.get("MemFree", 0),
        "mem_avail_kb": vals.get("MemAvailable", 0),
        "swap_total_kb": vals.get("SwapTotal", 0),
        "swap_free_kb": vals.get("SwapFree", 0),
        "swap_used_kb": swap_used_kb,
    }


def check_pre_gate(run_dir):
    assets = verify_all_assets()
    ps = subprocess.run(["pgrep", "-af", "cmix|clang|make|wrt_preflight"], text=True, capture_output=True)
    active = [
        l for l in ps.stdout.splitlines()
        if l.strip()
        and "run_012d2" not in l
        and "pgrep" not in l
        and "bash -c" not in l
    ]
    if active:
        raise RuntimeError(f"Concurrent cmix/build process detected: {active}")
    mi = read_meminfo()
    avail_mib = mi["mem_avail_kb"] / 1024.0
    if avail_mib < 7500.0:
        raise RuntimeError(f"Pre-run gate failed: MemAvailable {avail_mib:.1f} MiB < 7500 MiB")
    if mi["swap_used_kb"] != 0:
        raise RuntimeError(f"Pre-run gate failed: SwapUsed {mi['swap_used_kb']} KiB != 0")
    if os.path.exists(os.path.join(run_dir, "ppm.page")):
        raise RuntimeError(f"Pre-run gate failed: stale ppm.page in {run_dir}")
    free_txt = subprocess.check_output(["free", "-m"], text=True).strip()
    return {"assets": assets, "meminfo": mi, "free_m": free_txt}


def parse_elapsed_seconds(s):
    parts = [float(x) for x in s.split(":")]
    if len(parts) == 2:
        return parts[0] * 60.0 + parts[1]
    if len(parts) == 3:
        return parts[0] * 3600.0 + parts[1] * 60.0 + parts[2]
    return float(parts[0])


def parse_time_v(path):
    txt = open(path, encoding="utf-8", errors="replace").read()

    def grab(pat, cast=str, default=None):
        m = re.search(pat, txt)
        return cast(m.group(1)) if m else default

    elapsed_str = grab(r"Elapsed \(wall clock\) time \([^)]*\):\s*([0-9:.]+)")
    return {
        "user_s": grab(r"User time \(seconds\):\s*([0-9.]+)", float),
        "sys_s": grab(r"System time \(seconds\):\s*([0-9.]+)", float),
        "elapsed_str": elapsed_str,
        "wall_s": parse_elapsed_seconds(elapsed_str) if elapsed_str else None,
        "cpu_pct": grab(r"Percent of CPU this job got:\s*([0-9]+%)", str),
        "max_rss_kb": grab(r"Maximum resident set size \(kbytes\):\s*([0-9]+)", int),
        "majflt": grab(r"Major \(requiring I/O\) page faults:\s*([0-9]+)", int),
        "minflt": grab(r"Minor \(reclaiming a frame\) page faults:\s*([0-9]+)", int),
        "fs_inputs": grab(r"File system inputs:\s*([0-9]+)", int),
        "fs_outputs": grab(r"File system outputs:\s*([0-9]+)", int),
        "vol_ctx": grab(r"Voluntary context switches:\s*([0-9]+)", int),
        "invol_ctx": grab(r"Involuntary context switches:\s*([0-9]+)", int),
        "swaps": grab(r"Swaps:\s*([0-9]+)", int),
        "exit_status": grab(r"Exit status:\s*([0-9-]+)", int),
    }


def read_stat_faults(pid):
    """Parse /proc/<pid>/stat minflt (field 10) and majflt (field 12)."""
    with open(f"/proc/{pid}/stat", encoding="utf-8", errors="replace") as f:
        s = f.read()
    rparen = s.rfind(")")
    if rparen < 0:
        return 0, 0
    rest = s[rparen + 2:].split()
    # After '(comm) ', rest[0]=field 3 (state), rest[7]=field 10 (minflt), rest[9]=field 12 (majflt)
    return int(rest[7]), int(rest[9])


def sample_proc(pid, run_dir):
    status = {}
    with open(f"/proc/{pid}/status", encoding="utf-8") as f:
        for l in f:
            parts = l.split()
            if len(parts) >= 2 and parts[0].rstrip(":") in (
                "VmPeak", "VmSize", "VmRSS", "VmHWM", "RssAnon", "RssFile", "RssShmem", "VmSwap"
            ):
                status[parts[0].rstrip(":")] = int(parts[1])
    minflt_live, majflt_live = read_stat_faults(pid)
    rollup = {}
    try:
        with open(f"/proc/{pid}/smaps_rollup", encoding="utf-8") as f:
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


def summarize_smaps(pid):
    entries = []
    cur = None
    with open(f"/proc/{pid}/smaps", encoding="utf-8", errors="replace") as f:
        for l in f:
            tok0 = l.split(" ", 1)[0]
            if "-" in tok0 and ":" not in tok0:
                if cur:
                    entries.append(cur)
                parts = l.strip().split(None, 5)
                cur = {"header": l.strip(), "name": parts[5] if len(parts) >= 6 else "[anon]", "fields": {}}
            elif cur and ":" in l:
                k, rest = l.split(":", 1)
                toks = rest.strip().split()
                if toks and toks[0].isdigit():
                    cur["fields"][k] = int(toks[0])
                elif k == "VmFlags":
                    cur["vmflags"] = rest.strip()
        if cur:
            entries.append(cur)
    interesting = []
    for e in entries:
        sz = e["fields"].get("Size", 0)
        rss = e["fields"].get("Rss", 0)
        ahp = e["fields"].get("AnonHugePages", 0)
        smp = e["fields"].get("ShmemPmdMapped", 0)
        if "ppmd_page" in e["name"] or ahp > 0 or smp > 0 or sz >= 4096 or rss >= 4096:
            interesting.append({
                "name": e["name"],
                "header": e["header"].split()[0],
                "Size_kB": sz,
                "Rss_kB": rss,
                "AnonHugePages_kB": ahp,
                "ShmemPmdMapped_kB": smp,
                "VmFlags": e.get("vmflags", ""),
            })
    return interesting


def find_cmix_child(time_pid):
    out = subprocess.run(["pgrep", "-P", str(time_pid)], text=True, capture_output=True)
    for tok in out.stdout.split():
        if tok.isdigit():
            return int(tok)
    return None


def run_monitored(run_id, config_name, bin_path, mode_flag, in_path, out_path):
    run_dir = f"{RES}/{run_id}"
    if os.path.exists(run_dir):
        shutil.rmtree(run_dir)
    pre = check_pre_gate(run_dir)
    os.makedirs(run_dir, exist_ok=True)
    os.symlink(WEIGHTS, os.path.join(run_dir, os.path.basename(WEIGHTS)))

    time_file = os.path.join(run_dir, "time_v.txt")
    stdout_file = os.path.join(run_dir, "stdout.txt")
    stderr_file = os.path.join(run_dir, "stderr.txt")
    tl_file = os.path.join(run_dir, "mem_timeline.csv")
    smaps_file = os.path.join(run_dir, "smaps_snapshots.json")

    env = os.environ.copy()
    env["CMIX_NEURAL_VOCAB"] = "208"

    cmd = ["/usr/bin/time", "-v", "-o", time_file, bin_path, mode_flag, DICT, in_path, out_path]
    t0 = time.monotonic()
    with open(stdout_file, "w") as out_fp, open(stderr_file, "w") as err_fp:
        proc = subprocess.Popen(cmd, cwd=run_dir, env=env, stdout=out_fp, stderr=err_fp)
        child_pid = None
        rows = []
        smaps_snaps = []
        last_ahp = -1
        last_shmem = -1
        ppmd_init_seen = False
        ppmd_init_t = None
        ppmd_shrunk = False
        ppmd_shrink_t = None
        periodic_marks = [5.0, 30.0, 60.0, 300.0, 600.0, 900.0, 1200.0, 1500.0, 1800.0,
                          2400.0, 3000.0, 3600.0, 4200.0, 4800.0, 5400.0, 6000.0, 6600.0, 7200.0]
        next_mark_idx = 0
        aborted_reason = None

        while proc.poll() is None:
            dt = time.monotonic() - t0
            if child_pid is None:
                child_pid = find_cmix_child(proc.pid)
            target_pid = child_pid or proc.pid
            try:
                st, ru, minflt_live, majflt_live, ppm_sz, ppm_blk = sample_proc(target_pid, run_dir)
            except FileNotFoundError:
                time.sleep(0.1)
                continue
            mi = read_meminfo()
            vmrss = st.get("VmRSS", 0)
            shmem = st.get("RssShmem", 0)
            ahp = ru.get("AnonHugePages", 0)
            rows.append([
                round(dt, 2), target_pid,
                vmrss, st.get("VmHWM", 0), st.get("RssAnon", 0),
                shmem, st.get("RssFile", 0), st.get("VmSwap", 0),
                ru.get("Rss", 0), ru.get("Pss", 0), ahp, ru.get("ShmemPmdMapped", 0),
                minflt_live, majflt_live, ppm_sz, ppm_blk, mi["mem_avail_kb"], mi["swap_used_kb"],
            ])

            if target_pid == child_pid:
                if shmem >= 200000 and not ppmd_init_seen:
                    ppmd_init_seen = True
                    ppmd_init_t = round(dt, 2)
                if ppmd_init_seen and not ppmd_shrunk and shmem <= PPMD_CLAMP_THRESHOLD_KB:
                    ppmd_shrunk = True
                    ppmd_shrink_t = round(dt, 2)

                snap_reason = None
                if next_mark_idx < len(periodic_marks) and dt >= periodic_marks[next_mark_idx]:
                    snap_reason = f"mark_{int(periodic_marks[next_mark_idx])}s"
                    next_mark_idx += 1
                elif last_ahp >= 0 and abs(ahp - last_ahp) >= 8192:
                    snap_reason = f"ahp_change_{last_ahp}_to_{ahp}"
                elif last_shmem >= 0 and abs(shmem - last_shmem) >= 65536:
                    snap_reason = f"shmem_change_{last_shmem}_to_{shmem}"
                if snap_reason:
                    try:
                        smaps_snaps.append({
                            "t_s": round(dt, 2),
                            "reason": snap_reason,
                            "VmRSS_kB": vmrss,
                            "RssShmem_kB": shmem,
                            "AnonHugePages_kB": ahp,
                            "vmas": summarize_smaps(target_pid),
                        })
                    except Exception:
                        pass
                last_ahp = ahp
                last_shmem = shmem

                # Live hard stop conditions
                if vmrss > RSS_ABORT_KB:
                    aborted_reason = f"VmRSS {vmrss} KiB > 7.00 GiB limit ({RSS_ABORT_KB} KiB)"
                elif mi["swap_used_kb"] > 0 or st.get("VmSwap", 0) > 0:
                    aborted_reason = f"Swap detected: sys_swap_kb={mi['swap_used_kb']} proc_vmswap={st.get('VmSwap', 0)}"
                elif majflt_live > MAJFLT_ABORT_LIMIT:
                    aborted_reason = f"Live majflt {majflt_live} > {MAJFLT_ABORT_LIMIT}"
                elif ppmd_shrunk and shmem > PPMD_REGROWTH_ABORT_KB:
                    aborted_reason = f"Unexplained PPMd regrowth after shrink: RssShmem={shmem} KiB > {PPMD_REGROWTH_ABORT_KB} KiB"
                elif ppmd_init_seen and not ppmd_shrunk and (dt - ppmd_init_t) > PPMD_UNSHRUNK_TIMEOUT_S and shmem > PPMD_REGROWTH_ABORT_KB:
                    aborted_reason = f"PPMd failed to shrink within {PPMD_UNSHRUNK_TIMEOUT_S}s of init (RssShmem={shmem} KiB)"

            if aborted_reason:
                if child_pid:
                    subprocess.run(["kill", "-9", str(child_pid)], check=False)
                proc.kill()
                break
            time.sleep(0.25)

        rc = proc.wait()

    post_mi = read_meminfo()
    post_free = subprocess.check_output(["free", "-m"], text=True).strip()

    with open(tl_file, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "t_s", "pid", "VmRSS_kB", "VmHWM_kB", "RssAnon_kB", "RssShmem_kB",
            "RssFile_kB", "VmSwap_kB", "RollupRss_kB", "RollupPss_kB",
            "AnonHugePages_kB", "ShmemPmdMapped_kB", "minflt_live", "majflt_live",
            "ppm_page_size_B", "ppm_page_disk_B", "SysMemAvail_kB", "SysSwapUsed_kB",
        ])
        w.writerows(rows)
    with open(smaps_file, "w") as f:
        json.dump(smaps_snaps, f, indent=2)

    if aborted_reason:
        raise RuntimeError(f"{run_id} ABORTED: {aborted_reason}")
    if rc != 0:
        raise RuntimeError(f"{run_id} failed rc={rc}")

    tv = parse_time_v(time_file)
    if tv["max_rss_kb"] > RSS_ABORT_KB:
        raise RuntimeError(f"{run_id} Peak RSS {tv['max_rss_kb']} > 7 GiB")
    if tv["swaps"] != 0:
        raise RuntimeError(f"{run_id} swaps={tv['swaps']}")
    if tv["majflt"] > MAJFLT_ABORT_LIMIT:
        raise RuntimeError(f"{run_id} majflt={tv['majflt']} > {MAJFLT_ABORT_LIMIT}")

    peak_shmem = max((r[5] for r in rows), default=0)
    post_shrink_shms = [r[5] for r in rows if ppmd_shrink_t is not None and r[0] >= ppmd_shrink_t and r[2] > 0]
    post_shrink_max = max(post_shrink_shms) if post_shrink_shms else -1
    post_shrink_min_nz = min((s for s in post_shrink_shms if s > 0), default=0)
    min_ahp = min((r[10] for r in rows if r[10] > 0), default=0)
    max_ahp = max((r[10] for r in rows), default=0)
    out_bytes = os.path.getsize(out_path)
    out_sha = sha256_file(out_path)

    # Check post-run assets intact & check no stale files left inside run_dir
    verify_all_assets()
    residual_files = sorted(os.listdir(run_dir))

    res = {
        "run_id": run_id,
        "config": config_name,
        "variant": "prod",
        "binary": bin_path,
        "flag": mode_flag,
        "rc": rc,
        "out_path": out_path,
        "out_bytes": out_bytes,
        "out_sha256": out_sha,
        "time_v": tv,
        "stdout": open(stdout_file, encoding="utf-8", errors="replace").read().strip(),
        "stderr": open(stderr_file, encoding="utf-8", errors="replace").read().strip(),
        "pre_gate": pre,
        "post_meminfo": post_mi,
        "post_free_m": post_free,
        "residual_files": residual_files,
        "live_stats": {
            "samples": len(rows),
            "ppmd_init_seen": ppmd_init_seen,
            "ppmd_init_t_s": ppmd_init_t,
            "ppmd_shrunk": ppmd_shrunk,
            "ppmd_shrink_t_s": ppmd_shrink_t,
            "peak_shmem_kb": peak_shmem,
            "post_shrink_shmem_min_nz_kb": post_shrink_min_nz,
            "post_shrink_shmem_max_kb": post_shrink_max,
            "anon_hugepages_min_nz_kb": min_ahp,
            "anon_hugepages_max_kb": max_ahp,
            "ppm_page_max_size_B": max((r[14] for r in rows), default=-1),
            "ppm_page_max_disk_B": max((r[15] for r in rows), default=-1),
            "smaps_snapshot_count": len(smaps_snaps),
        },
    }
    with open(os.path.join(run_dir, "run_summary.json"), "w") as f:
        json.dump(res, f, indent=2)
    return res


def save_ledger():
    runs = []
    for rid in ["r1_clean_comp1", "r1_clean_dec", "r2_clean_comp1", "r2_clean_dec"]:
        p = os.path.join(RES, rid, "run_summary.json")
        if os.path.exists(p):
            runs.append(json.load(open(p)))
    summary = {"runs": {r["run_id"]: r for r in runs}}
    if len(runs) == 4:
        r1c = summary["runs"]["r1_clean_comp1"]["out_bytes"]
        r2c = summary["runs"]["r2_clean_comp1"]["out_bytes"]
        summary["comparison"] = {
            "r1_archive_bytes": r1c,
            "r2_archive_bytes": r2c,
            "delta_bytes": r2c - r1c,
            "pct_reduction": round((r1c - r2c) * 100.0 / r1c, 6),
            "r1_raw_bpb": round(r1c * 8.0 / CORPUS_10MB_BYTES, 6),
            "r2_raw_bpb": round(r2c * 8.0 / CORPUS_10MB_BYTES, 6),
            "delta_raw_bpb": round((r2c - r1c) * 8.0 / CORPUS_10MB_BYTES, 6),
        }
    with open(f"{RES}/TASK012D2_10MB_SUMMARY.json", "w") as f:
        json.dump(summary, f, indent=2)

    csv_path = f"{RES}/TASK012D2_RAW_RESULTS.csv"
    with open(csv_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "run_id", "config", "variant", "mode", "rc", "out_bytes", "out_sha256",
            "wall_s", "user_s", "sys_s", "cpu_pct", "max_rss_kb", "majflt", "minflt",
            "fs_inputs", "fs_outputs", "swaps",
            "peak_shmem_kb", "post_shrink_shmem_max_kb", "anon_hugepages_max_kb",
            "ppm_page_max_disk_B", "pre_avail_kb", "post_avail_kb",
        ])
        for r in runs:
            tv = r["time_v"]
            ls = r["live_stats"]
            w.writerow([
                r["run_id"], r["config"], r["variant"], r["flag"], r["rc"],
                r["out_bytes"], r["out_sha256"],
                tv["wall_s"], tv["user_s"], tv["sys_s"], tv["cpu_pct"],
                tv["max_rss_kb"], tv["majflt"], tv["minflt"],
                tv["fs_inputs"], tv["fs_outputs"], tv["swaps"],
                ls["peak_shmem_kb"], ls["post_shrink_shmem_max_kb"], ls["anon_hugepages_max_kb"],
                ls["ppm_page_max_disk_B"],
                r["pre_gate"]["meminfo"]["mem_avail_kb"], r["post_meminfo"]["mem_avail_kb"],
            ])


def verify_restored(label, restored_path):
    sz = os.path.getsize(restored_path)
    sha = sha256_file(restored_path)
    cmp_rc = subprocess.run(["cmp", "-s", CORPUS_10MB, restored_path]).returncode
    if sz != CORPUS_10MB_BYTES or sha != CORPUS_10MB_SHA256 or cmp_rc != 0:
        raise RuntimeError(f"{label} restoration verification FAILED: sz={sz} sha={sha} cmp_rc={cmp_rc}")
    print(f"{label} RESTORE VERIFIED: bytes={sz} sha256={sha} cmp=0", flush=True)


def run_r1():
    os.makedirs(RES, exist_ok=True)
    arc1 = f"{RES}/r1_clean_comp1/r1.cmix"
    rest1 = f"{RES}/r1_clean_dec/r1_restored.dat"

    r1c = run_monitored("r1_clean_comp1", "R1", R1_BIN, "-c", CORPUS_10MB, arc1)
    save_ledger()
    print(f"RUN 1 (R1 -c) DONE: bytes={r1c['out_bytes']} sha={r1c['out_sha256']} wall={r1c['time_v']['wall_s']} rss={r1c['time_v']['max_rss_kb']}", flush=True)

    r1d = run_monitored("r1_clean_dec", "R1", R1_BIN, "-d", arc1, rest1)
    verify_restored("RUN 2 (R1 -d)", rest1)
    save_ledger()
    print(f"RUN 2 (R1 -d) DONE: wall={r1d['time_v']['wall_s']} rss={r1d['time_v']['max_rss_kb']}", flush=True)


def run_r2():
    arc1 = f"{RES}/r1_clean_comp1/r1.cmix"
    rest1 = f"{RES}/r1_clean_dec/r1_restored.dat"
    if not (os.path.exists(arc1) and os.path.exists(rest1)):
        raise RuntimeError("R1 artifacts missing; refuse to start R2")
    verify_restored("PRE-R2 R1 CHECK", rest1)

    arc2 = f"{RES}/r2_clean_comp1/r2.cmix"
    rest2 = f"{RES}/r2_clean_dec/r2_restored.dat"

    r2c = run_monitored("r2_clean_comp1", "R2", R2_BIN, "-c", CORPUS_10MB, arc2)
    save_ledger()
    print(f"RUN 3 (R2 -c) DONE: bytes={r2c['out_bytes']} sha={r2c['out_sha256']} wall={r2c['time_v']['wall_s']} rss={r2c['time_v']['max_rss_kb']}", flush=True)

    r2d = run_monitored("r2_clean_dec", "R2", R2_BIN, "-d", arc2, rest2)
    verify_restored("RUN 4 (R2 -d)", rest2)
    save_ledger()
    print(f"RUN 4 (R2 -d) DONE: wall={r2d['time_v']['wall_s']} rss={r2d['time_v']['max_rss_kb']}", flush=True)


def self_check():
    os.makedirs(RES, exist_ok=True)
    gate = check_pre_gate(RES)
    minf, majf = read_stat_faults(os.getpid())
    print(f"SELF-CHECK PASSED: MemAvailable={gate['meminfo']['mem_avail_kb']} KiB SwapUsed={gate['meminfo']['swap_used_kb']} self_faults=({minf},{majf})")
    for a in gate["assets"]:
        print(f"  OK {a['bytes']:>10d}  {a['sha256']}  {a['path']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=["r1", "r2", "all"], default="all")
    ap.add_argument("--self-check", action="store_true")
    args = ap.parse_args()
    if args.self_check:
        self_check()
        return
    if args.phase in ("r1", "all"):
        run_r1()
    if args.phase in ("r2", "all"):
        run_r2()


if __name__ == "__main__":
    main()
