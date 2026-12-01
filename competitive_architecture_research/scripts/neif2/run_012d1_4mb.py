#!/usr/bin/env python3
"""Controlled Task 012D1 4MB clean R2 validation runner with live RSS/smaps monitoring.
Enforces strict pre-run MemAvailable >= 7500 MiB, SwapUsed == 0, single-process execution,
and live VmRSS <= 7.00 GiB (hard ceiling 8.00 GiB) kill guard."""
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import time

S2_PROD = "/root/cmix-neif-2.0-neural-stage2"
SV = "/root/cmix-neif-2.0-neural-stage2-validation"
RES = f"{SV}/results_012d1"
CORPUS_4MB = f"{RES}/enwik8_4mb_prefix.dat"
CORPUS_10MB = "/root/benchmark/enwik8_10mb.dat"
DICT = "/root/cmix-neif-2.0-src/dictionary/english.dic"
WEIGHTS = f"{SV}/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5"

R2_BIN = f"{S2_PROD}/cmix_neural_r2"
EXPECTED = [
    (CORPUS_10MB, 10000000, "5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97"),
    (CORPUS_4MB, 4000000, "9f9ca3a41e2b87a0268d00380577e2c308e07959b22a94c8d7b1e8901bdefc37"),
    (DICT, 520804, "0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535"),
    (WEIGHTS, 3744629, "729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563"),
    (R2_BIN, 444344, "3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea"),
    (f"{S2_PROD}/cmix_neural_r1", 433080, "aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8"),
]

RSS_ABORT_KB = 7 * 1024 * 1024  # 7.00 GiB = 7,340,032 KiB


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(65536), b""):
            h.update(ch)
    return h.hexdigest()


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


def check_pre_gate():
    ps = subprocess.run(["pgrep", "-af", "cmix|clang|make"], text=True, capture_output=True)
    active = [
        l for l in ps.stdout.splitlines()
        if "run_012d1" not in l and "pgrep" not in l and l.strip()
    ]
    if active:
        raise RuntimeError(f"Concurrent cmix/build process detected: {active}")
    mi = read_meminfo()
    avail_mib = mi["mem_avail_kb"] / 1024.0
    if avail_mib < 7500.0:
        raise RuntimeError(f"MemAvailable {avail_mib:.1f} MiB < 7500 MiB required")
    if mi["swap_used_kb"] != 0:
        raise RuntimeError(f"SwapUsed {mi['swap_used_kb']} KiB != 0")
    free_txt = subprocess.check_output(["free", "-m"], text=True).strip()
    return {"meminfo": mi, "free_m": free_txt}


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
        "swaps": grab(r"Swaps:\s*([0-9]+)", int),
        "exit_status": grab(r"Exit status:\s*([0-9-]+)", int),
    }


def sample_proc(pid, run_dir):
    status = {}
    with open(f"/proc/{pid}/status", encoding="utf-8") as f:
        for l in f:
            parts = l.split()
            if len(parts) >= 2 and parts[0].rstrip(":") in (
                "VmPeak", "VmSize", "VmRSS", "VmHWM", "RssAnon", "RssFile", "RssShmem", "VmSwap"
            ):
                status[parts[0].rstrip(":")] = int(parts[1])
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
    return status, rollup, ppm_sz, ppm_blk


def summarize_smaps(pid):
    """Extract interesting VMAs: memfd:ppmd_page, large mappings >= 8MB, AnonHugePages > 0."""
    entries = []
    cur = None
    with open(f"/proc/{pid}/smaps", encoding="utf-8", errors="replace") as f:
        for l in f:
            if "-" in l.split(" ", 1)[0] and ":" not in l.split(" ", 1)[0]:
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


def run_monitored(run_id, mode_flag, in_path, out_path):
    pre = check_pre_gate()
    run_dir = f"{RES}/{run_id}"
    if os.path.exists(run_dir):
        shutil.rmtree(run_dir)
    os.makedirs(run_dir, exist_ok=True)
    os.symlink(WEIGHTS, os.path.join(run_dir, os.path.basename(WEIGHTS)))

    time_file = os.path.join(run_dir, "time_v.txt")
    stdout_file = os.path.join(run_dir, "stdout.txt")
    stderr_file = os.path.join(run_dir, "stderr.txt")
    tl_file = os.path.join(run_dir, "mem_timeline.csv")
    smaps_file = os.path.join(run_dir, "smaps_snapshots.json")

    env = os.environ.copy()
    env["CMIX_NEURAL_VOCAB"] = "208"

    cmd = ["/usr/bin/time", "-v", "-o", time_file, R2_BIN, mode_flag, DICT, in_path, out_path]
    t0 = time.monotonic()
    with open(stdout_file, "w") as out_fp, open(stderr_file, "w") as err_fp:
        proc = subprocess.Popen(cmd, cwd=run_dir, env=env, stdout=out_fp, stderr=err_fp)
        child_pid = None
        rows = []
        smaps_snaps = []
        last_ahp = -1
        last_shmem = -1
        periodic_marks = [5.0, 60.0, 300.0, 600.0, 900.0, 1200.0, 1500.0]
        next_mark_idx = 0
        aborted_reason = None

        while proc.poll() is None:
            dt = time.monotonic() - t0
            if child_pid is None:
                child_pid = find_cmix_child(proc.pid)
            target_pid = child_pid or proc.pid
            try:
                st, ru, ppm_sz, ppm_blk = sample_proc(target_pid, run_dir)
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
                ppm_sz, ppm_blk, mi["mem_avail_kb"], mi["swap_used_kb"],
            ])

            # Capture smaps snapshot on transition or periodic mark
            snap_reason = None
            if target_pid == child_pid:
                if next_mark_idx < len(periodic_marks) and dt >= periodic_marks[next_mark_idx]:
                    snap_reason = f"mark_{int(periodic_marks[next_mark_idx])}s"
                    next_mark_idx += 1
                elif last_ahp >= 0 and ahp != last_ahp:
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

            if vmrss > RSS_ABORT_KB:
                aborted_reason = f"VmRSS {vmrss} KiB > 7.00 GiB limit ({RSS_ABORT_KB} KiB)"
            elif mi["swap_used_kb"] > 0 or st.get("VmSwap", 0) > 0:
                aborted_reason = f"Swap detected: sys_swap_kb={mi['swap_used_kb']} proc_vmswap={st.get('VmSwap', 0)}"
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
            "AnonHugePages_kB", "ShmemPmdMapped_kB", "ppm_page_size_B", "ppm_page_disk_B",
            "SysMemAvail_kB", "SysSwapUsed_kB",
        ])
        w.writerows(rows)
    with open(smaps_file, "w") as f:
        json.dump(smaps_snaps, f, indent=2)

    if aborted_reason:
        raise RuntimeError(f"{run_id} ABORTED: {aborted_reason}")
    if rc != 0:
        raise RuntimeError(f"{run_id} failed rc={rc}")

    tv = parse_time_v(time_file)
    assert tv["max_rss_kb"] <= RSS_ABORT_KB, f"{run_id} Peak RSS {tv['max_rss_kb']} > 7 GiB"
    assert tv["swaps"] == 0, f"{run_id} swaps={tv['swaps']}"

    peak_shmem = max((r[5] for r in rows), default=0)
    steady_shms = [r[5] for r in rows if r[0] >= 5.0]
    min_ahp = min((r[10] for r in rows if r[10] > 0), default=0)
    max_ahp = max((r[10] for r in rows), default=0)
    out_bytes = os.path.getsize(out_path)
    out_sha = sha256_file(out_path)

    return {
        "run_id": run_id,
        "flag": mode_flag,
        "rc": rc,
        "out_path": out_path,
        "out_bytes": out_bytes,
        "out_sha256": out_sha,
        "time_v": tv,
        "pre_gate": pre,
        "post_meminfo": post_mi,
        "post_free_m": post_free,
        "live_stats": {
            "samples": len(rows),
            "peak_shmem_kb": peak_shmem,
            "steady_shmem_min_kb": min(steady_shms) if steady_shms else 0,
            "steady_shmem_max_kb": max(steady_shms) if steady_shms else 0,
            "anon_hugepages_min_nz_kb": min_ahp,
            "anon_hugepages_max_kb": max_ahp,
            "ppm_page_max_size_B": max((r[12] for r in rows), default=-1),
            "ppm_page_max_disk_B": max((r[13] for r in rows), default=-1),
            "smaps_snapshot_count": len(smaps_snaps),
        },
    }


def main():
    for p, sz, sha in EXPECTED:
        asz, asha = os.path.getsize(p), sha256_file(p)
        assert asz == sz and asha == sha, f"Asset mismatch {p}: {asz}/{sz} {asha}/{sha}"
        print(f"OK | {p} | {asz} | {asha}")

    arc = f"{RES}/4mb_r2_clean_comp/4mb_r2.cmix"
    rest = f"{RES}/4mb_r2_clean_dec/4mb_r2_restored.dat"

    comp_res = run_monitored("4mb_r2_clean_comp", "-c", CORPUS_4MB, arc)
    print(f"4MB R2 COMP DONE: bytes={comp_res['out_bytes']} sha256={comp_res['out_sha256']} time_v={comp_res['time_v']} live={comp_res['live_stats']}")

    dec_res = run_monitored("4mb_r2_clean_dec", "-d", arc, rest)
    assert dec_res["out_bytes"] == 4000000
    assert dec_res["out_sha256"] == EXPECTED[1][2]
    assert subprocess.run(["cmp", "-s", CORPUS_4MB, rest]).returncode == 0
    print(f"4MB R2 DEC DONE: bytes={dec_res['out_bytes']} sha256={dec_res['out_sha256']} cmp=0 time_v={dec_res['time_v']} live={dec_res['live_stats']}")

    summary = {"comp": comp_res, "dec": dec_res}
    with open(f"{RES}/TASK012D1_4MB_SUMMARY.json", "w") as f:
        json.dump(summary, f, indent=2)

    csv_path = f"{RES}/TASK012D1_RAW_RESULTS.csv"
    with open(csv_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "run_id", "config", "variant", "mode", "rc", "out_bytes", "out_sha256",
            "wall_s", "user_s", "sys_s", "cpu_pct", "max_rss_kb", "majflt", "minflt",
            "fs_inputs", "fs_outputs", "swaps",
            "peak_shmem_kb", "steady_shmem_max_kb", "anon_hugepages_max_kb",
            "pre_avail_kb", "post_avail_kb"
        ])
        for r in [comp_res, dec_res]:
            tv = r["time_v"]
            ls = r["live_stats"]
            w.writerow([
                r["run_id"], "R2", "prod", r["flag"], r["rc"], r["out_bytes"], r["out_sha256"],
                tv["wall_s"], tv["user_s"], tv["sys_s"], tv["cpu_pct"],
                tv["max_rss_kb"], tv["majflt"], tv["minflt"],
                tv["fs_inputs"], tv["fs_outputs"], tv["swaps"],
                ls["peak_shmem_kb"], ls["steady_shmem_max_kb"], ls["anon_hugepages_max_kb"],
                r["pre_gate"]["meminfo"]["mem_avail_kb"], r["post_meminfo"]["mem_avail_kb"],
            ])
    print("4MB R2 PREFLIGHT SUITE PASSED CLEANLY!")


if __name__ == "__main__":
    main()
