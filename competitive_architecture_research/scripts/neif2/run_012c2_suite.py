#!/usr/bin/env python3
"""Controlled Task 012C2 1MB validation runner.
Modes: precheck | smoke | paired.
Strictly serialized: never >1 compression/decompression process concurrently.
Strictly ONLY uses /root/benchmark/enwik8_1mb.dat (1,000,000 B)."""
import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess

S2_PROD = "/root/cmix-neif-2.0-neural-stage2"
SV = "/root/cmix-neif-2.0-neural-stage2-validation"
CORPUS = "/root/benchmark/enwik8_1mb.dat"
DICT = "/root/cmix-neif-2.0-src/dictionary/english.dic"
WEIGHTS = f"{SV}/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5"

EXPECTED_FILES = [
    (CORPUS, 1000000, "369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad"),
    (DICT, 520804, "0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535"),
    (WEIGHTS, 3744629, "729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563"),
    ("/root/cmix-neif-2.0-neural/cmix_neural", 480248, "5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe"),
    ("/root/cmix-neif-2.0-neural-stage1/cmix_neural_r0b", 480248, "5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe"),
    ("/root/cmix-neif-2.0-neural-stage1/cmix_neural_r1", 433080, "aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8"),
    (f"{S2_PROD}/cmix_neural_r0b", 480248, "5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe"),
    (f"{S2_PROD}/cmix_neural_r1", 433080, "aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8"),
    (f"{S2_PROD}/cmix_neural_r2", 444344, "3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea"),
    (f"{SV}/cmix_neural_r1_diag", 443320, "e48c4b7b6ed8172adaf17b2d66a9fc1741a5370f598f5f412608e7d1383f8cd6"),
    (f"{SV}/cmix_neural_r2_diag", 455800, "b0f66c74532644aea9513e6af307286ef7224c05170903f526773307c173d5e8"),
    (f"{SV}/neural_fastweights_diagnostics.patch", 59305, "05ca997bc32b46054546f13d018b051c757c0f0078ea3d3afea9aa1fe2b1af77"),
]

HIST_R1_BYTES = 120039
HIST_R1_SHA256 = "6556e80635f8e5a1d412ad5008e9e2da9cdc76ed7413404377c2a3bfd093b4b2"
HIST_WRT_BYTES = 599778
HIST_WRT_SHA256 = "fa663ba0994b63b6c99fdb280f3793f913a4bd3b6d576754c779457dfbe076c9"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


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


def parse_diag_stderr(txt):
    out = {}
    for line in txt.splitlines():
        m = re.match(r"^\[(DIAG_[A-Z0-9_]+)\]\s+(.*)$", line.strip())
        if not m:
            continue
        tag, rest = m.group(1), m.group(2)
        d = {}
        for tok in rest.split():
            if "=" in tok:
                k, v = tok.split("=", 1)
                d[k] = v
        out[tag] = d
    return out


def check_idle_and_mem():
    ps = subprocess.run(["pgrep", "-af", "cmix"], text=True, capture_output=True)
    active = [
        l for l in ps.stdout.splitlines()
        if "cmix" in l and "run_012c2" not in l and "pgrep" not in l
    ]
    if active:
        raise RuntimeError(f"Active cmix processes found: {active}")
    mem = subprocess.run(["free", "-m"], text=True, capture_output=True, check=True).stdout
    avail_mb = None
    swap_used_mb = None
    for l in mem.splitlines():
        if l.startswith("Mem:"):
            avail_mb = int(l.split()[-1])
        elif l.startswith("Swap:"):
            swap_used_mb = int(l.split()[2])
    if avail_mb is None or avail_mb < 7000:
        raise RuntimeError(f"Available RAM below 7000 MiB threshold: {avail_mb}")
    if swap_used_mb is None or swap_used_mb != 0:
        raise RuntimeError(f"Swap used is non-zero: {swap_used_mb} MiB")
    return avail_mb


def run_precheck():
    print("=== PRE-RUN ASSET & HASH VERIFICATION ===")
    for p, exp_sz, exp_sha in EXPECTED_FILES:
        if not os.path.exists(p):
            raise RuntimeError(f"Missing required path: {p}")
        sz = os.path.getsize(p)
        sha = sha256_file(p)
        if sz != exp_sz or sha != exp_sha:
            raise RuntimeError(f"Mismatch on {p}: size={sz}/{exp_sz}, sha={sha}/{exp_sha}")
        print(f"OK | {p} | {sz} | {sha}")

    g_head = subprocess.check_output(
        ["git", "-C", "/root/cmix-neif-2.0-src", "rev-parse", "HEAD"], text=True
    ).strip()
    g_st = subprocess.check_output(
        ["git", "-C", "/root/cmix-neif-2.0-src", "status", "-s"], text=True
    )
    if g_head != "35d1957a5074db802fc134126afc77b76d931761" or g_st != "":
        raise RuntimeError(f"Upstream dirty or wrong commit: {g_head} {g_st!r}")
    print(f"OK | upstream /root/cmix-neif-2.0-src HEAD={g_head} clean=True")

    avail = check_idle_and_mem()
    print(f"OK | available_mb={avail} swap_used_mb=0 active_cmix_procs=0")
    print("=== /proc/meminfo ===")
    with open("/proc/meminfo", encoding="utf-8") as f:
        for l in f:
            if any(l.startswith(k) for k in ["MemTotal", "MemFree", "MemAvailable", "SwapTotal", "SwapFree", "SwapCached"]):
                print(" ", l.rstrip())

    # Inspect startup bit pattern on 100KB R1 vs R2 p32 (bits 0..31)
    p1 = f"{SV}/results/paired_100kb/r1_diag_comp/r1_enc.p32"
    p2 = f"{SV}/results/paired_100kb/r2_diag_comp/r2_enc.p32"
    if os.path.exists(p1) and os.path.exists(p2):
        b1 = open(p1, "rb").read(128)
        b2 = open(p2, "rb").read(128)
        a1 = struct.unpack("<32I", b1)
        a2 = struct.unpack("<32I", b2)
        diffs_0_31 = [(i, a1[i], a2[i]) for i in range(32) if a1[i] != a2[i]]
        print("=== 100KB p32 STARTUP CHECK (bits 0..31) ===")
        print("  first diffs in bits 0..31:", diffs_0_31[:10])


def run_one(run_dir, bin_path, mode_flag, in_path, out_path, extra_env=None):
    avail_before = check_idle_and_mem()
    os.makedirs(run_dir, exist_ok=True)
    wlink = os.path.join(run_dir, os.path.basename(WEIGHTS))
    if not os.path.exists(wlink):
        os.symlink(WEIGHTS, wlink)

    base_name = f"{mode_flag.lstrip('-')}"
    time_file = os.path.join(run_dir, f"{base_name}.time.txt")
    stdout_file = os.path.join(run_dir, f"{base_name}.stdout.txt")
    stderr_file = os.path.join(run_dir, f"{base_name}.stderr.txt")

    env = os.environ.copy()
    env["CMIX_NEURAL_VOCAB"] = "208"
    for k in ["CMIX_DIAG_P32_OUT", "CMIX_DIAG_TRACE_OUT", "CMIX_DIAG_WRT_OUT"]:
        env.pop(k, None)
    if extra_env:
        env.update(extra_env)

    cmd = ["/usr/bin/time", "-v", "-o", time_file, bin_path, mode_flag, DICT, in_path, out_path]
    proc = subprocess.run(cmd, cwd=run_dir, env=env, text=True, capture_output=True)
    with open(stdout_file, "w", encoding="utf-8") as f:
        f.write(proc.stdout)
    with open(stderr_file, "w", encoding="utf-8") as f:
        f.write(proc.stderr)

    tv = parse_time_v(time_file)
    diag = parse_diag_stderr(proc.stderr)
    out_bytes = os.path.getsize(out_path) if os.path.exists(out_path) else -1
    out_sha = sha256_file(out_path) if os.path.exists(out_path) else ""
    res = {
        "bin": bin_path,
        "flag": mode_flag,
        "run_dir": run_dir,
        "avail_mb_before": avail_before,
        "rc": proc.returncode,
        "out_path": out_path,
        "out_bytes": out_bytes,
        "out_sha256": out_sha,
        "time_v": tv,
        "diag": diag,
    }
    for k, p in (extra_env or {}).items():
        if os.path.exists(p):
            res[f"{k}_bytes"] = os.path.getsize(p)
            res[f"{k}_sha256"] = sha256_file(p)
    return res


def assert_common_resource(res, label):
    assert res["rc"] == 0, f"{label}: rc={res['rc']}"
    tv = res["time_v"]
    assert tv["max_rss_kb"] < 8 * 1024 * 1024, f"{label}: rss {tv['max_rss_kb']} KB >= 8 GiB"
    assert tv["swaps"] == 0, f"{label}: swaps={tv['swaps']}"


def assert_diag_sanity(diag_res, label):
    assert_common_resource(diag_res, label)
    d = diag_res["diag"]
    assert "DIAG_INIT" in d and "DIAG_EXEC" in d and "DIAG_SYNC_ISO" in d, f"{label}: missing DIAG sections"
    assert d["DIAG_EXEC"]["head_nan"] == "0" and d["DIAG_EXEC"]["head_inf"] == "0", f"{label}: head NaN/Inf"
    assert d["DIAG_LEARN"]["dW_nan"] == "0" and d["DIAG_LEARN"]["dW_inf"] == "0", f"{label}: dW NaN/Inf"
    assert d["DIAG_LEARN"]["v_nan"] == "0" and d["DIAG_LEARN"]["sq_nan"] == "0", f"{label}: v/sq NaN"
    assert d["DIAG_TF1"]["fwrow_nan"] == "0", f"{label}: fwrow NaN"
    iso = d["DIAG_SYNC_ISO"]
    assert iso["fw_ret_viol"] == "0" and iso["kv_clr_viol"] == "0", f"{label}: boundary violation"
    for k in [
        "iso_bitl_adj", "iso_bitl_obs", "iso_bb_bitl",
        "iso_sem_ov", "iso_sem_lrn", "iso_sem_prd", "iso_sem_bs",
        "iso_gate_msk", "iso_gate_nofeed", "iso_z3", "iso_prompt"
    ]:
        assert iso[k] == "0", f"{label}: isolation violation {k}={iso[k]}"


def run_smoke():
    run_precheck()
    base = f"{SV}/results_012c2/smoke_r2_diag"
    if os.path.exists(base):
        shutil.rmtree(base)
    os.makedirs(base, exist_ok=True)
    enc_dir = f"{base}/enc"
    dec_dir = f"{base}/dec"
    arc = f"{enc_dir}/smoke_r2_1mb.cmix"
    rest = f"{dec_dir}/smoke_r2_1mb_restored.dat"

    enc_env = {
        "CMIX_DIAG_P32_OUT": f"{enc_dir}/enc.p32",
        "CMIX_DIAG_TRACE_OUT": f"{enc_dir}/enc.trace",
        "CMIX_DIAG_WRT_OUT": f"{enc_dir}/enc.wrt",
    }
    enc_res = run_one(enc_dir, f"{SV}/cmix_neural_r2_diag", "-c", CORPUS, arc, enc_env)
    assert_diag_sanity(enc_res, "smoke_r2_1mb_enc")

    dec_env = {
        "CMIX_DIAG_P32_OUT": f"{dec_dir}/dec.p32",
        "CMIX_DIAG_TRACE_OUT": f"{dec_dir}/dec.trace",
        "CMIX_DIAG_WRT_OUT": f"{dec_dir}/dec.wrt",
    }
    dec_res = run_one(dec_dir, f"{SV}/cmix_neural_r2_diag", "-d", arc, rest, dec_env)
    assert_diag_sanity(dec_res, "smoke_r2_1mb_dec")

    assert dec_res["out_bytes"] == 1000000, f"restored size {dec_res['out_bytes']}"
    assert dec_res["out_sha256"] == EXPECTED_FILES[0][2], "restored SHA mismatch"
    assert subprocess.run(["cmp", "-s", CORPUS, rest]).returncode == 0, "cmp -s mismatch"
    assert enc_res["CMIX_DIAG_P32_OUT_sha256"] == dec_res["CMIX_DIAG_P32_OUT_sha256"], "enc/dec p32 mismatch"
    assert enc_res["CMIX_DIAG_TRACE_OUT_sha256"] == dec_res["CMIX_DIAG_TRACE_OUT_sha256"], "enc/dec trace mismatch"
    assert enc_res["CMIX_DIAG_WRT_OUT_sha256"] == dec_res["CMIX_DIAG_WRT_OUT_sha256"], "enc/dec WRT mismatch"
    assert enc_res["diag"]["DIAG_SYNC_ISO"]["p32_fnv1a"] == dec_res["diag"]["DIAG_SYNC_ISO"]["p32_fnv1a"]
    assert int(enc_res["diag"]["DIAG_TF1"]["opt_fw_upd"]) > 500000
    assert float(enc_res["diag"]["DIAG_LEARN"]["mat_l2"]) > 0.0

    with open(f"{SV}/results_012c2/smoke_r2_1mb_summary.json", "w") as f:
        json.dump({"enc": enc_res, "dec": dec_res}, f, indent=2)

    print("1MB R2 SMOKE TEST PASSED!")
    print(f"  archive_bytes={enc_res['out_bytes']} sha256={enc_res['out_sha256']}")
    print(f"  wrt_bytes={enc_res['CMIX_DIAG_WRT_OUT_bytes']} wrt_sha256={enc_res['CMIX_DIAG_WRT_OUT_sha256']}")
    print(f"  enc wall_s={enc_res['time_v']['wall_s']} rss_kb={enc_res['time_v']['max_rss_kb']} majflt={enc_res['time_v']['majflt']} fs_in={enc_res['time_v']['fs_inputs']} swaps={enc_res['time_v']['swaps']}")
    print(f"  dec wall_s={dec_res['time_v']['wall_s']} rss_kb={dec_res['time_v']['max_rss_kb']} majflt={dec_res['time_v']['majflt']} fs_in={dec_res['time_v']['fs_inputs']} swaps={dec_res['time_v']['swaps']}")
    print(f"  DIAG_EXEC={enc_res['diag']['DIAG_EXEC']}")
    print(f"  DIAG_LEARN={enc_res['diag']['DIAG_LEARN']}")
    print(f"  DIAG_CONTRIB={enc_res['diag']['DIAG_CONTRIB']}")
    print(f"  DIAG_SYNC_ISO={enc_res['diag']['DIAG_SYNC_ISO']}")


def compare_p32_files(p1_path, p2_path):
    with open(p1_path, "rb") as f1, open(p2_path, "rb") as f2:
        b1 = f1.read()
        b2 = f2.read()
    assert len(b1) == len(b2), f"p32 length mismatch: {len(b1)} vs {len(b2)}"
    n = len(b1) // 4
    arr1 = struct.unpack(f"<{n}I", b1)
    arr2 = struct.unpack(f"<{n}I", b2)
    diff_cnt = 0
    first_diff = -1
    max_abs = 0
    sum_abs = 0
    first_24 = []
    startup_diffs_lt8 = 0
    post_byte0_first_diff = -1
    for i, (x, y) in enumerate(zip(arr1, arr2)):
        if x != y:
            diff_cnt += 1
            if first_diff < 0:
                first_diff = i
            if i < 8:
                startup_diffs_lt8 += 1
            elif post_byte0_first_diff < 0:
                post_byte0_first_diff = i
            d = abs(x - y)
            if d > max_abs:
                max_abs = d
            sum_abs += d
            if len(first_24) < 24:
                first_24.append({"bit": i, "r1_p32": x, "r2_p32": y, "delta": y - x})
    return {
        "n_coded_bits": n,
        "diff_count": diff_cnt,
        "diff_pct": (100.0 * diff_cnt / n) if n else 0.0,
        "first_diff_bit": first_diff,
        "startup_diffs_bits_0_7": startup_diffs_lt8,
        "post_byte0_first_diff_bit": post_byte0_first_diff,
        "max_abs_delta_u32": max_abs,
        "mean_abs_delta_u32_all": (sum_abs / n) if n else 0.0,
        "mean_abs_delta_u32_diff": (sum_abs / diff_cnt) if diff_cnt else 0.0,
        "first_24_diffs": first_24,
    }


def run_paired():
    run_precheck()
    base = f"{SV}/results_012c2/paired_1mb"
    if os.path.exists(base):
        shutil.rmtree(base)
    os.makedirs(base, exist_ok=True)
    os.makedirs(f"{SV}/results_012c2/traces", exist_ok=True)

    runs = {}
    for cfg in ["r1", "r2"]:
        prod_bin = f"{S2_PROD}/cmix_neural_{cfg}"
        diag_bin = f"{SV}/cmix_neural_{cfg}_diag"

        cdir1 = f"{base}/{cfg}_clean_comp1"
        r_c1 = run_one(cdir1, prod_bin, "-c", CORPUS, f"{cdir1}/{cfg}.cmix")
        assert_common_resource(r_c1, f"{cfg}_clean_comp1")

        if cfg == "r1":
            if r_c1["out_bytes"] != HIST_R1_BYTES or r_c1["out_sha256"] != HIST_R1_SHA256:
                raise RuntimeError(
                    f"R1 control mismatch! got bytes={r_c1['out_bytes']} sha={r_c1['out_sha256']} "
                    f"expected bytes={HIST_R1_BYTES} sha={HIST_R1_SHA256}"
                )

        ddir_enc = f"{base}/{cfg}_diag_comp"
        r_denc = run_one(
            ddir_enc,
            diag_bin,
            "-c",
            CORPUS,
            f"{ddir_enc}/{cfg}.cmix",
            {
                "CMIX_DIAG_P32_OUT": f"{ddir_enc}/{cfg}_enc.p32",
                "CMIX_DIAG_TRACE_OUT": f"{ddir_enc}/{cfg}_enc.trace",
                "CMIX_DIAG_WRT_OUT": f"{ddir_enc}/{cfg}_enc.wrt",
            },
        )
        assert_diag_sanity(r_denc, f"{cfg}_diag_comp")

        if cfg == "r1":
            assert r_denc["CMIX_DIAG_WRT_OUT_bytes"] == HIST_WRT_BYTES
            assert r_denc["CMIX_DIAG_WRT_OUT_sha256"] == HIST_WRT_SHA256

        ddir_dec = f"{base}/{cfg}_diag_dec"
        r_ddec = run_one(
            ddir_dec,
            diag_bin,
            "-d",
            f"{ddir_enc}/{cfg}.cmix",
            f"{ddir_dec}/{cfg}_restored.dat",
            {
                "CMIX_DIAG_P32_OUT": f"{ddir_dec}/{cfg}_dec.p32",
                "CMIX_DIAG_TRACE_OUT": f"{ddir_dec}/{cfg}_dec.trace",
                "CMIX_DIAG_WRT_OUT": f"{ddir_dec}/{cfg}_dec.wrt",
            },
        )
        assert_diag_sanity(r_ddec, f"{cfg}_diag_dec")
        assert r_ddec["out_bytes"] == 1000000 and r_ddec["out_sha256"] == EXPECTED_FILES[0][2]
        assert subprocess.run(["cmp", "-s", CORPUS, f"{ddir_dec}/{cfg}_restored.dat"]).returncode == 0

        cdir2 = f"{base}/{cfg}_clean_comp2"
        r_c2 = run_one(cdir2, prod_bin, "-c", CORPUS, f"{cdir2}/{cfg}.cmix")
        assert_common_resource(r_c2, f"{cfg}_clean_comp2")

        cdir_dec = f"{base}/{cfg}_clean_dec"
        r_cdec = run_one(cdir_dec, prod_bin, "-d", f"{cdir1}/{cfg}.cmix", f"{cdir_dec}/{cfg}_restored.dat")
        assert_common_resource(r_cdec, f"{cfg}_clean_dec")
        assert r_cdec["out_bytes"] == 1000000 and r_cdec["out_sha256"] == EXPECTED_FILES[0][2]
        assert subprocess.run(["cmp", "-s", CORPUS, f"{cdir_dec}/{cfg}_restored.dat"]).returncode == 0

        assert r_c1["out_sha256"] == r_c2["out_sha256"], f"{cfg}: clean comp1 vs comp2 mismatch"
        assert r_c1["out_sha256"] == r_denc["out_sha256"], f"{cfg}: clean vs diag archive mismatch"
        assert r_denc["CMIX_DIAG_P32_OUT_sha256"] == r_ddec["CMIX_DIAG_P32_OUT_sha256"], f"{cfg}: enc vs dec p32 mismatch"
        assert r_denc["CMIX_DIAG_TRACE_OUT_sha256"] == r_ddec["CMIX_DIAG_TRACE_OUT_sha256"], f"{cfg}: enc vs dec trace mismatch"
        assert r_denc["CMIX_DIAG_WRT_OUT_sha256"] == r_ddec["CMIX_DIAG_WRT_OUT_sha256"], f"{cfg}: enc vs dec WRT mismatch"

        shutil.copy2(f"{ddir_enc}/{cfg}_enc.trace", f"{SV}/results_012c2/traces/{cfg}_enc.trace")
        shutil.copy2(f"{ddir_dec}/{cfg}_dec.trace", f"{SV}/results_012c2/traces/{cfg}_dec.trace")

        runs[cfg] = {
            "clean_comp1": r_c1,
            "diag_comp": r_denc,
            "diag_dec": r_ddec,
            "clean_comp2": r_c2,
            "clean_dec": r_cdec,
        }

    assert (
        runs["r1"]["diag_comp"]["CMIX_DIAG_WRT_OUT_sha256"]
        == runs["r2"]["diag_comp"]["CMIX_DIAG_WRT_OUT_sha256"]
    ), "WRT stream mismatch between R1 and R2!"

    p32_cmp = compare_p32_files(
        f"{base}/r1_diag_comp/r1_enc.p32",
        f"{base}/r2_diag_comp/r2_enc.p32",
    )

    r1_b = runs["r1"]["clean_comp1"]["out_bytes"]
    r2_b = runs["r2"]["clean_comp1"]["out_bytes"]
    delta_b = r2_b - r1_b
    delta_pct = 100.0 * delta_b / r1_b
    r1_bpb = 8.0 * r1_b / 1000000.0
    r2_bpb = 8.0 * r2_b / 1000000.0
    delta_bpb = 8.0 * delta_b / 1000000.0

    summary = {
        "corpus": CORPUS,
        "corpus_bytes": 1000000,
        "corpus_sha256": EXPECTED_FILES[0][2],
        "r1_archive_bytes": r1_b,
        "r1_archive_sha256": runs["r1"]["clean_comp1"]["out_sha256"],
        "r2_archive_bytes": r2_b,
        "r2_archive_sha256": runs["r2"]["clean_comp1"]["out_sha256"],
        "delta_archive_bytes": delta_b,
        "delta_pct": delta_pct,
        "r1_bpb": r1_bpb,
        "r2_bpb": r2_bpb,
        "delta_bpb": delta_bpb,
        "p32_comparison": p32_cmp,
        "runs": runs,
    }
    with open(f"{SV}/results_012c2/TASK012C2_RUN_SUMMARY.json", "w") as f:
        json.dump(summary, f, indent=2)

    csv_path = f"{SV}/results_012c2/TASK012C2_RAW_RESULTS.csv"
    with open(csv_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "run_id", "config", "variant", "mode", "rc", "out_bytes", "out_sha256",
            "wall_s", "user_s", "sys_s", "cpu_pct", "max_rss_kb", "majflt", "minflt",
            "fs_inputs", "fs_outputs", "swaps", "p32_fnv1a", "wrt_bytes", "wrt_fnv1a"
        ])
        for cfg in ["r1", "r2"]:
            for phase in ["clean_comp1", "diag_comp", "diag_dec", "clean_comp2", "clean_dec"]:
                rr = runs[cfg][phase]
                tv = rr["time_v"]
                iso = rr["diag"].get("DIAG_SYNC_ISO", {})
                w.writerow([
                    f"{cfg}_{phase}", cfg.upper(), "diag" if "diag" in phase else "prod",
                    rr["flag"], rr["rc"], rr["out_bytes"], rr["out_sha256"],
                    tv["wall_s"], tv["user_s"], tv["sys_s"], tv["cpu_pct"],
                    tv["max_rss_kb"], tv["majflt"], tv["minflt"],
                    tv["fs_inputs"], tv["fs_outputs"], tv["swaps"],
                    iso.get("p32_fnv1a", ""), iso.get("wrt_bytes", ""), iso.get("wrt_fnv1a", ""),
                ])

    print("PAIRED 1MB COMPARISON PASSED!")
    print(f"  R1 archive: {r1_b} B  sha256={summary['r1_archive_sha256']}")
    print(f"  R2 archive: {r2_b} B  sha256={summary['r2_archive_sha256']}")
    print(f"  Delta (R2 - R1): {delta_b} B ({delta_pct:.4f}%, {delta_bpb:.6f} bpb)")
    print(f"  p32 diff bits: {p32_cmp['diff_count']}/{p32_cmp['n_coded_bits']} ({p32_cmp['diff_pct']:.2f}%), first_diff_bit={p32_cmp['first_diff_bit']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["precheck", "smoke", "paired"], required=True)
    args = ap.parse_args()
    if args.mode == "precheck":
        run_precheck()
    elif args.mode == "smoke":
        run_smoke()
    else:
        run_paired()


if __name__ == "__main__":
    main()
