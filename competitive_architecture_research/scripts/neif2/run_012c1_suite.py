#!/usr/bin/env python3
"""Controlled Task 012C1 100KB validation runner.
Supports --mode smoke and --mode paired. Never runs >1 process concurrently.
Strictly ONLY touches /root/benchmark/enwik8_100kb.dat (100,000 B)."""
import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys

S2_PROD = "/root/cmix-neif-2.0-neural-stage2"
SV = "/root/cmix-neif-2.0-neural-stage2-validation"
CORPUS = "/root/benchmark/enwik8_100kb.dat"
DICT = "/root/cmix-neif-2.0-src/dictionary/english.dic"
WEIGHTS = f"{SV}/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5"

EXPECTED_CORPUS_SHA = "581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072"
EXPECTED_CORPUS_BYTES = 100000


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
    active = [l for l in ps.stdout.splitlines() if "cmix" in l and "run_012c1" not in l and "pgrep" not in l]
    if active:
        raise RuntimeError(f"Active cmix processes found: {active}")
    mem = subprocess.run(["free", "-m"], text=True, capture_output=True, check=True).stdout
    avail_mb = None
    for l in mem.splitlines():
        if l.startswith("Mem:"):
            avail_mb = int(l.split()[-1])
    if avail_mb is None or avail_mb < 7000:
        raise RuntimeError(f"Available RAM below 7000 MiB threshold: {avail_mb}")
    return avail_mb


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


def assert_diag_sanity(diag_res, label):
    d = diag_res["diag"]
    assert diag_res["rc"] == 0, f"{label}: rc={diag_res['rc']}"
    tv = diag_res["time_v"]
    assert tv["max_rss_kb"] < 8 * 1024 * 1024, f"{label}: rss {tv['max_rss_kb']} KB"
    assert tv["swaps"] == 0, f"{label}: swaps={tv['swaps']}"
    assert tv["majflt"] <= 16, f"{label}: excessive majflt={tv['majflt']}"
    assert "DIAG_INIT" in d and "DIAG_EXEC" in d and "DIAG_SYNC_ISO" in d, f"{label}: missing DIAG sections"
    assert d["DIAG_EXEC"]["head_nan"] == "0" and d["DIAG_EXEC"]["head_inf"] == "0", f"{label}: head NaN/Inf"
    assert d["DIAG_LEARN"]["dW_nan"] == "0" and d["DIAG_LEARN"]["dW_inf"] == "0", f"{label}: dW NaN/Inf"
    assert d["DIAG_LEARN"]["v_nan"] == "0" and d["DIAG_LEARN"]["sq_nan"] == "0", f"{label}: v/sq NaN"
    assert d["DIAG_TF1"]["fwrow_nan"] == "0", f"{label}: fwrow NaN"
    iso = d["DIAG_SYNC_ISO"]
    for k in ["iso_bitl_adj", "iso_bitl_obs", "iso_bb_bitl", "iso_sem_ov", "iso_sem_lrn", "iso_sem_prd", "iso_sem_bs", "iso_gate_msk", "iso_gate_nofeed", "iso_z3", "iso_prompt"]:
        assert iso[k] == "0", f"{label}: isolation violation {k}={iso[k]}"


def run_smoke():
    assert os.path.getsize(CORPUS) == EXPECTED_CORPUS_BYTES
    assert sha256_file(CORPUS) == EXPECTED_CORPUS_SHA
    base = f"{SV}/results/smoke_r2_diag"
    if os.path.exists(base):
        shutil.rmtree(base)
    os.makedirs(base, exist_ok=True)
    enc_dir = f"{base}/enc"
    dec_dir = f"{base}/dec"
    arc = f"{enc_dir}/smoke_r2.cmix"
    rest = f"{dec_dir}/smoke_r2_restored.dat"

    enc_env = {
        "CMIX_DIAG_P32_OUT": f"{enc_dir}/enc.p32",
        "CMIX_DIAG_TRACE_OUT": f"{enc_dir}/enc.trace",
        "CMIX_DIAG_WRT_OUT": f"{enc_dir}/enc.wrt",
    }
    enc_res = run_one(enc_dir, f"{SV}/cmix_neural_r2_diag", "-c", CORPUS, arc, enc_env)
    assert_diag_sanity(enc_res, "smoke_r2_enc")

    dec_env = {
        "CMIX_DIAG_P32_OUT": f"{dec_dir}/dec.p32",
        "CMIX_DIAG_TRACE_OUT": f"{dec_dir}/dec.trace",
        "CMIX_DIAG_WRT_OUT": f"{dec_dir}/dec.wrt",
    }
    dec_res = run_one(dec_dir, f"{SV}/cmix_neural_r2_diag", "-d", arc, rest, dec_env)
    assert_diag_sanity(dec_res, "smoke_r2_dec")

    cmp_res = subprocess.run(["cmp", "-s", CORPUS, rest])
    assert cmp_res.returncode == 0, "smoke_r2_dec restored byte mismatch!"
    assert enc_res["CMIX_DIAG_P32_OUT_sha256"] == dec_res["CMIX_DIAG_P32_OUT_sha256"], "smoke enc/dec p32 mismatch!"
    assert enc_res["CMIX_DIAG_TRACE_OUT_sha256"] == dec_res["CMIX_DIAG_TRACE_OUT_sha256"], "smoke enc/dec trace mismatch!"
    assert enc_res["CMIX_DIAG_WRT_OUT_sha256"] == dec_res["CMIX_DIAG_WRT_OUT_sha256"], "smoke enc/dec WRT mismatch!"
    assert enc_res["diag"]["DIAG_SYNC_ISO"]["p32_fnv1a"] == dec_res["diag"]["DIAG_SYNC_ISO"]["p32_fnv1a"]
    assert enc_res["diag"]["DIAG_SYNC_ISO"]["fw_ret_viol"] == "0"
    assert enc_res["diag"]["DIAG_SYNC_ISO"]["kv_clr_viol"] == "0"

    out_json = f"{SV}/results/smoke_r2_summary.json"
    with open(out_json, "w") as f:
        json.dump({"enc": enc_res, "dec": dec_res}, f, indent=2)
    print(f"SMOKE TEST PASSED! archive_bytes={enc_res['out_bytes']} sha256={enc_res['out_sha256']}")
    print(f"  enc wall_s={enc_res['time_v']['wall_s']} rss_kb={enc_res['time_v']['max_rss_kb']} swaps={enc_res['time_v']['swaps']} majflt={enc_res['time_v']['majflt']}")
    print(f"  dec wall_s={dec_res['time_v']['wall_s']} rss_kb={dec_res['time_v']['max_rss_kb']} swaps={dec_res['time_v']['swaps']} majflt={dec_res['time_v']['majflt']}")
    print(f"  coded_bits={enc_res['diag']['DIAG_SYNC_ISO']['coded_bits']} forced_bits={enc_res['diag']['DIAG_SYNC_ISO']['forced_bits']} p32_fnv1a={enc_res['diag']['DIAG_SYNC_ISO']['p32_fnv1a']}")
    print(f"  fw_apply={enc_res['diag']['DIAG_EXEC']['fw_apply']} fw_head={enc_res['diag']['DIAG_EXEC']['fw_head']} fw_upd={enc_res['diag']['DIAG_TF1']['opt_fw_upd']} first_div_step={enc_res['diag']['DIAG_EXEC']['first_div']}")
    print(f"  DIAG_CONTRIB: {enc_res['diag']['DIAG_CONTRIB']}")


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
    first_10 = []
    for i, (x, y) in enumerate(zip(arr1, arr2)):
        if x != y:
            diff_cnt += 1
            if first_diff < 0:
                first_diff = i
            d = abs(x - y)
            if d > max_abs:
                max_abs = d
            sum_abs += d
            if len(first_10) < 10:
                first_10.append({"bit": i, "r1_p32": x, "r2_p32": y, "delta": y - x})
    return {
        "n_coded_bits": n,
        "diff_count": diff_cnt,
        "diff_pct": (100.0 * diff_cnt / n) if n else 0.0,
        "first_diff_bit": first_diff,
        "max_abs_delta_u32": max_abs,
        "mean_abs_delta_u32_all": (sum_abs / n) if n else 0.0,
        "mean_abs_delta_u32_diff": (sum_abs / diff_cnt) if diff_cnt else 0.0,
        "first_10_diffs": first_10,
    }


def run_paired():
    assert os.path.getsize(CORPUS) == EXPECTED_CORPUS_BYTES
    assert sha256_file(CORPUS) == EXPECTED_CORPUS_SHA
    base = f"{SV}/results/paired_100kb"
    if os.path.exists(base):
        shutil.rmtree(base)
    os.makedirs(base, exist_ok=True)
    os.makedirs(f"{SV}/artifacts/traces", exist_ok=True)
    os.makedirs(f"{SV}/artifacts/runs", exist_ok=True)

    runs = {}
    for cfg in ["r1", "r2"]:
        prod_bin = f"{S2_PROD}/cmix_neural_{cfg}"
        diag_bin = f"{SV}/cmix_neural_{cfg}_diag"

        cdir1 = f"{base}/{cfg}_clean_comp1"
        r_c1 = run_one(cdir1, prod_bin, "-c", CORPUS, f"{cdir1}/{cfg}.cmix")
        assert r_c1["rc"] == 0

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
        assert subprocess.run(["cmp", "-s", CORPUS, f"{ddir_dec}/{cfg}_restored.dat"]).returncode == 0

        cdir2 = f"{base}/{cfg}_clean_comp2"
        r_c2 = run_one(cdir2, prod_bin, "-c", CORPUS, f"{cdir2}/{cfg}.cmix")
        assert r_c2["rc"] == 0

        cdir_dec = f"{base}/{cfg}_clean_dec"
        r_cdec = run_one(cdir_dec, prod_bin, "-d", f"{cdir1}/{cfg}.cmix", f"{cdir_dec}/{cfg}_restored.dat")
        assert r_cdec["rc"] == 0
        assert subprocess.run(["cmp", "-s", CORPUS, f"{cdir_dec}/{cfg}_restored.dat"]).returncode == 0

        # Exact parity checks
        assert r_c1["out_sha256"] == r_c2["out_sha256"], f"{cfg}: clean comp1 vs comp2 mismatch"
        assert r_c1["out_sha256"] == r_denc["out_sha256"], f"{cfg}: clean vs diag archive mismatch"
        assert r_denc["CMIX_DIAG_P32_OUT_sha256"] == r_ddec["CMIX_DIAG_P32_OUT_sha256"], f"{cfg}: enc vs dec p32 mismatch"
        assert r_denc["CMIX_DIAG_TRACE_OUT_sha256"] == r_ddec["CMIX_DIAG_TRACE_OUT_sha256"], f"{cfg}: enc vs dec trace mismatch"
        assert r_denc["CMIX_DIAG_WRT_OUT_sha256"] == r_ddec["CMIX_DIAG_WRT_OUT_sha256"], f"{cfg}: enc vs dec WRT mismatch"

        # Copy canonical trace files to artifacts/traces
        shutil.copy2(f"{ddir_enc}/{cfg}_enc.trace", f"{SV}/artifacts/traces/{cfg}_enc.trace")
        shutil.copy2(f"{ddir_dec}/{cfg}_dec.trace", f"{SV}/artifacts/traces/{cfg}_dec.trace")

        runs[cfg] = {
            "clean_comp1": r_c1,
            "diag_comp": r_denc,
            "diag_dec": r_ddec,
            "clean_comp2": r_c2,
            "clean_dec": r_cdec,
        }

    # Cross-configuration parity and divergence analysis
    assert (
        runs["r1"]["diag_comp"]["CMIX_DIAG_WRT_OUT_sha256"]
        == runs["r2"]["diag_comp"]["CMIX_DIAG_WRT_OUT_sha256"]
    ), "WRT stream mismatch between R1 and R2!"

    p32_cmp = compare_p32_files(
        f"{base}/r1_diag_comp/r1_enc.p32",
        f"{base}/r2_diag_comp/r2_enc.p32",
    )

    summary = {
        "corpus": CORPUS,
        "corpus_bytes": EXPECTED_CORPUS_BYTES,
        "corpus_sha256": EXPECTED_CORPUS_SHA,
        "r1_archive_bytes": runs["r1"]["clean_comp1"]["out_bytes"],
        "r1_archive_sha256": runs["r1"]["clean_comp1"]["out_sha256"],
        "r2_archive_bytes": runs["r2"]["clean_comp1"]["out_bytes"],
        "r2_archive_sha256": runs["r2"]["clean_comp1"]["out_sha256"],
        "delta_archive_bytes": runs["r2"]["clean_comp1"]["out_bytes"] - runs["r1"]["clean_comp1"]["out_bytes"],
        "p32_comparison": p32_cmp,
        "runs": runs,
    }
    with open(f"{SV}/results/TASK012C1_RUN_SUMMARY.json", "w") as f:
        json.dump(summary, f, indent=2)

    csv_path = f"{SV}/results/TASK012C1_RAW_RESULTS.csv"
    with open(csv_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "run_id", "config", "variant", "mode", "rc", "out_bytes", "out_sha256",
            "wall_s", "user_s", "sys_s", "cpu_pct", "max_rss_kb", "majflt", "minflt", "swaps",
            "p32_fnv1a", "wrt_bytes", "wrt_fnv1a"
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
                    tv["max_rss_kb"], tv["majflt"], tv["minflt"], tv["swaps"],
                    iso.get("p32_fnv1a", ""), iso.get("wrt_bytes", ""), iso.get("wrt_fnv1a", ""),
                ])

    print("PAIRED 100KB COMPARISON PASSED!")
    print(f"  R1 archive: {summary['r1_archive_bytes']} B  sha256={summary['r1_archive_sha256']}")
    print(f"  R2 archive: {summary['r2_archive_bytes']} B  sha256={summary['r2_archive_sha256']}")
    print(f"  Delta (R2 - R1): {summary['delta_archive_bytes']} B")
    print(f"  WRT stream: {runs['r1']['diag_comp']['diag']['DIAG_SYNC_ISO']['wrt_bytes']} B sha256={runs['r1']['diag_comp']['CMIX_DIAG_WRT_OUT_sha256']}")
    print(f"  p32 diff bits: {p32_cmp['diff_count']}/{p32_cmp['n_coded_bits']} ({p32_cmp['diff_pct']:.2f}%), first_diff_bit={p32_cmp['first_diff_bit']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["smoke", "paired"], required=True)
    args = ap.parse_args()
    if args.mode == "smoke":
        run_smoke()
    else:
        run_paired()


if __name__ == "__main__":
    main()
