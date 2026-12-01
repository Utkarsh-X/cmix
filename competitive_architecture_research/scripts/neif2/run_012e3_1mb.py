#!/usr/bin/env python3
"""Controlled Task Order 012E3 1MB clean production comparison (R2 vs R3)."""
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import time

SRC = "/root/cmix-neif-2.0-src"
S0 = "/root/cmix-neif-2.0-neural"
S1 = "/root/cmix-neif-2.0-neural-stage1"
S2 = "/root/cmix-neif-2.0-neural-stage2"
S3 = "/root/cmix-neif-2.0-neural-stage3"
S3V = "/root/cmix-neif-2.0-neural-stage3-validation"
RES = f"{S3V}/results_012e3_1mb"

CORPUS = "/root/benchmark/enwik8_1mb.dat"
CORPUS_BYTES = 1000000
CORPUS_SHA256 = "369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad"

EXPECTED_R2_CTRL_BYTES = 119665
EXPECTED_R2_CTRL_SHA256 = "614931dea2ad3baf7d62c4c293e6a9ddfec04663f42343f36f03744104b35556"

DICT = f"{SRC}/dictionary/english.dic"
WEIGHTS = f"{S3}/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5"
R2_BIN = f"{S3}/cmix_neural_r2"
R3_BIN = f"{S3}/cmix_neural_r3"
R2_SHA = "3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea"
R3_SHA = "118b1afd3f567e272c5dda5ab82e660b50b778ffebc0f40cdae60170e5715604"

EXPECTED_ASSETS = [
    (CORPUS, CORPUS_BYTES, CORPUS_SHA256),
    (DICT, 520804, "0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535"),
    (WEIGHTS, 3744629, "729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563"),
    (R2_BIN, 444344, R2_SHA),
    (R3_BIN, 499896, R3_SHA),
    (f"{S2}/cmix_neural_r2", 444344, R2_SHA),
    (f"{S1}/cmix_neural_r1", 433080, "aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8"),
    (f"{S0}/cmix_neural", 480248, "5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe"),
]

RSS_ABORT_KB = 7 * 1024 * 1024  # 7.00 GiB = 7,340,032 KiB
MAJFLT_ABORT_LIMIT = 5
PPMD_CLAMP_THRESHOLD_KB = 80000
PPMD_REGROWTH_ABORT_KB = 131072
PPMD_REGROWTH_STREAK_LIMIT = 3
PPMD_UNSHRUNK_TIMEOUT_S = 120.0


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
        if any(x in l for x in ("run_012e3_1mb", "pgrep", "/usr/bin/time")):
            continue
        bad.append(l)
    if bad:
        raise RuntimeError(f"Concurrent cmix/build detected: {bad}")


def check_pre_gate():
    assets = verify_assets()
    check_no_concurrent_cmix()
    mi = read_meminfo()
    if mi["mem_avail_kb"] / 1024.0 < 7500.0:
        raise RuntimeError(f"MemAvailable {mi['mem_avail_kb']/1024.0:.1f} MiB < 7500 MiB")
    if mi["swap_used_kb"] != 0:
        raise RuntimeError(f"SwapUsed {mi['swap_used_kb']} KiB != 0")
    free_m = subprocess.check_output(["free", "-m"], text=True).strip()
    return {"assets": assets, "meminfo": mi, "free_m": free_m}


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
    with open(f"/proc/{pid}/stat", encoding="utf-8", errors="replace") as f:
        s = f.read()
    rparen = s.rfind(")")
    if rparen < 0:
        return 0, 0
    rest = s[rparen + 2:].split()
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


def read_proc_env_subset(pid):
    try:
        raw = open(f"/proc/{pid}/environ", "rb").read()
        items = {}
        for entry in raw.split(b"\x00"):
            if b"=" in entry:
                k, v = entry.split(b"=", 1)
                ks = k.decode("utf-8", "replace")
                if ks.startswith("CMIX") or ks in ("PATH", "HOME", "LANG", "LC_ALL", "OMP_NUM_THREADS"):
                    items[ks] = v.decode("utf-8", "replace")
        return items
    except Exception:
        return {}


def run_monitored(run_id, cfg, bin_path, bin_sha, op_label, mode_flag, in_path, out_path):
    print(f"START {run_id} ({cfg} {mode_flag}) at {time.strftime('%Y-%m-%d %H:%M:%S')}", flush=True)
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
    effective_env = {k: env[k] for k in sorted(env) if k.startswith("CMIX") or k in ("PATH", "LANG", "HOME", "SHELL", "OMP_NUM_THREADS")}

    cmd = ["/usr/bin/time", "-v", "-o", time_file, bin_path, mode_flag, DICT, in_path, out_path]
    t0 = time.monotonic()
    with open(stdout_file, "w") as out_fp, open(stderr_file, "w") as err_fp:
        proc = subprocess.Popen(cmd, cwd=run_dir, env=env, stdout=out_fp, stderr=err_fp)
        child_pid = None
        child_environ = {}
        rows = []
        smaps_snaps = []
        last_ahp = -1
        last_shmem = -1
        ppmd_init_seen = False
        ppmd_init_t = None
        ppmd_shrunk = False
        ppmd_shrink_t = None
        ppmd_regrowth_streak = 0
        periodic_marks = [2.0, 5.0, 10.0, 30.0, 60.0, 120.0, 240.0, 360.0, 480.0, 600.0]
        next_mark_idx = 0
        aborted_reason = None
        poll_iter = 0

        while proc.poll() is None:
            dt = time.monotonic() - t0
            if child_pid is None:
                child_pid = find_cmix_child(proc.pid)
                if child_pid is not None and not child_environ:
                    child_environ = read_proc_env_subset(child_pid)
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
                if poll_iter % 20 == 0:
                    check_no_concurrent_cmix(allowed_pids=(proc.pid, child_pid))
                poll_iter += 1

                if shmem >= 200000 and not ppmd_init_seen:
                    ppmd_init_seen = True
                    ppmd_init_t = round(dt, 2)
                if ppmd_init_seen and not ppmd_shrunk and shmem <= PPMD_CLAMP_THRESHOLD_KB:
                    ppmd_shrunk = True
                    ppmd_shrink_t = round(dt, 2)

                if ppmd_shrunk and shmem > PPMD_REGROWTH_ABORT_KB:
                    ppmd_regrowth_streak += 1
                else:
                    ppmd_regrowth_streak = 0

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

                if vmrss > RSS_ABORT_KB:
                    aborted_reason = f"VmRSS {vmrss} KiB > 7.00 GiB limit"
                elif mi["swap_used_kb"] > 0 or st.get("VmSwap", 0) > 0:
                    aborted_reason = f"Swap detected: sys={mi['swap_used_kb']} proc={st.get('VmSwap', 0)}"
                elif majflt_live > MAJFLT_ABORT_LIMIT:
                    aborted_reason = f"majflt_live={majflt_live} > 5"
                elif ppmd_regrowth_streak >= PPMD_REGROWTH_STREAK_LIMIT:
                    aborted_reason = f"Sustained PPMd regrowth RssShmem={shmem} > {PPMD_REGROWTH_ABORT_KB}"
                elif ppmd_init_seen and not ppmd_shrunk and (dt - ppmd_init_t) > PPMD_UNSHRUNK_TIMEOUT_S and shmem > PPMD_REGROWTH_ABORT_KB:
                    aborted_reason = f"PPMd failed to shrink within {PPMD_UNSHRUNK_TIMEOUT_S}s"

            if aborted_reason:
                if child_pid:
                    subprocess.run(["kill", "-9", str(child_pid)], check=False)
                proc.kill()
                break
            time.sleep(0.25 if dt < 15.0 else 0.5)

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
    if tv["max_rss_kb"] > RSS_ABORT_KB or tv["swaps"] != 0 or tv["majflt"] > MAJFLT_ABORT_LIMIT:
        raise RuntimeError(f"{run_id} failed time_v gate: {tv}")

    verify_assets()

    peak_shmem = max((r[5] for r in rows), default=0)
    post_shms = [r[5] for r in rows if ppmd_shrink_t is not None and r[0] >= ppmd_shrink_t and r[2] > 0]
    post_max = max(post_shms) if post_shms else -1
    post_min_nz = min((s for s in post_shms if s > 0), default=0)
    out_bytes = os.path.getsize(out_path)
    out_sha = sha256_file(out_path)

    res = {
        "run_id": run_id,
        "config": cfg,
        "operation": op_label,
        "flag": mode_flag,
        "binary": bin_path,
        "binary_sha256": bin_sha,
        "fixture_sha256": CORPUS_SHA256,
        "rc": rc,
        "out_path": out_path,
        "out_bytes": out_bytes,
        "out_sha256": out_sha,
        "effective_env": effective_env,
        "child_proc_environ": child_environ,
        "time_v": tv,
        "stdout": open(stdout_file, encoding="utf-8", errors="replace").read().strip(),
        "stderr": open(stderr_file, encoding="utf-8", errors="replace").read().strip(),
        "pre_gate": pre,
        "post_meminfo": post_mi,
        "post_free_m": post_free,
        "residual_files": sorted(os.listdir(run_dir)),
        "live_stats": {
            "samples": len(rows),
            "ppmd_init_seen": ppmd_init_seen,
            "ppmd_init_t_s": ppmd_init_t,
            "ppmd_shrunk": ppmd_shrunk,
            "ppmd_shrink_t_s": ppmd_shrink_t,
            "peak_shmem_kb": peak_shmem,
            "post_shrink_shmem_min_nz_kb": post_min_nz,
            "post_shrink_shmem_max_kb": post_max,
            "anon_hugepages_max_kb": max((r[10] for r in rows), default=0),
            "ppm_page_max_size_B": max((r[14] for r in rows), default=-1),
            "ppm_page_max_disk_B": max((r[15] for r in rows), default=-1),
            "smaps_snapshot_count": len(smaps_snaps),
        },
    }
    with open(os.path.join(run_dir, "run_summary.json"), "w") as f:
        json.dump(res, f, indent=2)
    print(f"DONE {run_id}: rc={rc} bytes={out_bytes} sha={out_sha} wall={tv['wall_s']} rss={tv['max_rss_kb']} majflt={tv['majflt']}", flush=True)
    return res


def main():
    os.makedirs(RES, exist_ok=True)

    r2_c1 = f"{RES}/r2_clean_comp1/r2_comp1.cmix"
    r3_c1 = f"{RES}/r3_clean_comp1/r3_comp1.cmix"
    r2_c2 = f"{RES}/r2_clean_comp2/r2_comp2.cmix"
    r3_c2 = f"{RES}/r3_clean_comp2/r3_comp2.cmix"
    r2_dec = f"{RES}/r2_clean_dec/r2_restored.dat"
    r3_dec = f"{RES}/r3_clean_dec/r3_restored.dat"

    runs = []

    # Run 1: R2 control repeat 1 — verify exact match to Task 012C2 control before proceeding
    r1 = run_monitored("r2_clean_comp1", "R2", R2_BIN, R2_SHA, "compress_repeat_1", "-c", CORPUS, r2_c1)
    runs.append(r1)
    if r1["out_bytes"] != EXPECTED_R2_CTRL_BYTES or r1["out_sha256"] != EXPECTED_R2_CTRL_SHA256:
        raise RuntimeError(
            f"STOP CONDITION: R2 control archive mismatch! "
            f"got bytes={r1['out_bytes']} sha={r1['out_sha256']} vs "
            f"expected bytes={EXPECTED_R2_CTRL_BYTES} sha={EXPECTED_R2_CTRL_SHA256}"
        )
    print(f"VERIFIED R2 CONTROL MATCH TO 012C2: {EXPECTED_R2_CTRL_BYTES} B, {EXPECTED_R2_CTRL_SHA256}", flush=True)

    # Runs 2-6
    runs.append(run_monitored("r3_clean_comp1", "R3", R3_BIN, R3_SHA, "compress_repeat_1", "-c", CORPUS, r3_c1))
    runs.append(run_monitored("r2_clean_comp2", "R2", R2_BIN, R2_SHA, "compress_repeat_2", "-c", CORPUS, r2_c2))
    runs.append(run_monitored("r3_clean_comp2", "R3", R3_BIN, R3_SHA, "compress_repeat_2", "-c", CORPUS, r3_c2))
    runs.append(run_monitored("r2_clean_dec", "R2", R2_BIN, R2_SHA, "decompress", "-d", r2_c1, r2_dec))
    runs.append(run_monitored("r3_clean_dec", "R3", R3_BIN, R3_SHA, "decompress", "-d", r3_c1, r3_dec))

    # Determinism & roundtrip verification
    r2_arc_cmp = subprocess.run(["cmp", "-s", r2_c1, r2_c2]).returncode
    r3_arc_cmp = subprocess.run(["cmp", "-s", r3_c1, r3_c2]).returncode
    r2_dec_cmp = subprocess.run(["cmp", "-s", CORPUS, r2_dec]).returncode
    r3_dec_cmp = subprocess.run(["cmp", "-s", CORPUS, r3_dec]).returncode

    assert runs[0]["out_bytes"] == runs[2]["out_bytes"] and runs[0]["out_sha256"] == runs[2]["out_sha256"] and r2_arc_cmp == 0
    assert runs[1]["out_bytes"] == runs[3]["out_bytes"] and runs[1]["out_sha256"] == runs[3]["out_sha256"] and r3_arc_cmp == 0
    assert runs[4]["out_bytes"] == CORPUS_BYTES and runs[4]["out_sha256"] == CORPUS_SHA256 and r2_dec_cmp == 0
    assert runs[5]["out_bytes"] == CORPUS_BYTES and runs[5]["out_sha256"] == CORPUS_SHA256 and r3_dec_cmp == 0

    r2b, r3b = runs[0]["out_bytes"], runs[1]["out_bytes"]
    summary = {
        "runs": {r["run_id"]: r for r in runs},
        "checks": {
            "r2_ctrl_match_012c2": True,
            "r2_arc_cmp": r2_arc_cmp, "r3_arc_cmp": r3_arc_cmp,
            "r2_dec_cmp": r2_dec_cmp, "r3_dec_cmp": r3_dec_cmp,
        },
        "comparison": {
            "r2_bytes": r2b,
            "r3_bytes": r3b,
            "delta_bytes": r3b - r2b,
            "pct_change": round((r3b - r2b) * 100.0 / r2b, 6),
            "r2_raw_bpb": round(r2b * 8.0 / CORPUS_BYTES, 6),
            "r3_raw_bpb": round(r3b * 8.0 / CORPUS_BYTES, 6),
            "delta_raw_bpb": round((r3b - r2b) * 8.0 / CORPUS_BYTES, 6),
        },
    }
    with open(f"{RES}/TASK012E3_1MB_SUMMARY.json", "w") as f:
        json.dump(summary, f, indent=2)

    csv_path = f"{S3V}/TASK012E3_1MB_RAW_RESULTS.csv"
    with open(csv_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "run_id", "config", "operation", "binary_sha256", "fixture_sha256",
            "exit_code", "output_size_bytes", "output_sha256",
            "wall_s", "user_s", "sys_s", "cpu_pct",
            "peak_rss_kb", "majflt", "minflt", "swaps",
            "ppmd_peak_rss_kb", "ppmd_steady_rss_kb", "ppm_page_alloc_bytes",
            "pre_avail_kb", "post_avail_kb",
        ])
        for r in runs:
            tv = r["time_v"]
            ls = r["live_stats"]
            w.writerow([
                r["run_id"], r["config"], r["operation"], r["binary_sha256"], r["fixture_sha256"],
                r["rc"], r["out_bytes"], r["out_sha256"],
                tv["wall_s"], tv["user_s"], tv["sys_s"], tv["cpu_pct"],
                tv["max_rss_kb"], tv["majflt"], tv["minflt"], tv["swaps"],
                ls["peak_shmem_kb"], ls["post_shrink_shmem_max_kb"], ls["ppm_page_max_disk_B"],
                r["pre_gate"]["meminfo"]["mem_avail_kb"], r["post_meminfo"]["mem_avail_kb"],
            ])
    print("ALL 6 TASK 012E3 RUNS & VERIFICATIONS PASSED!", flush=True)
    print("COMPARISON:", json.dumps(summary["comparison"]), flush=True)


if __name__ == "__main__":
    main()
