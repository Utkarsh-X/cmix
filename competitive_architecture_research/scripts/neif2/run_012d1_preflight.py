#!/usr/bin/env python3
"""Build isolated WRT/IP preflight binary, validate on 100KB and 1MB, then run 10MB and 4MB preflight."""
import hashlib
import json
import os
import shutil
import subprocess

SV = "/root/cmix-neif-2.0-neural-stage2-validation"
SRC = f"{SV}/src"
RES = f"{SV}/results_012d1"
DICT = "/root/cmix-neif-2.0-src/dictionary/english.dic"
BIN = f"{RES}/wrt_preflight"

FIXTURES = {
    "100kb": ("/root/benchmark/enwik8_100kb.dat", 100000, "581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072"),
    "1mb": ("/root/benchmark/enwik8_1mb.dat", 1000000, "369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad"),
    "10mb": ("/root/benchmark/enwik8_10mb.dat", 10000000, "5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97"),
}

REF_FINAL = {
    "100kb": (55608, "a93d0246bb0c7da6828f4e2055fbd75e09f34fc1bfc466016f88c62b502dc970"),
    "1mb": (599778, "fa663ba0994b63b6c99fdb280f3793f913a4bd3b6d576754c779457dfbe076c9"),
}


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(65536), b""):
            h.update(ch)
    return h.hexdigest()


def build_preflight():
    os.makedirs(RES, exist_ok=True)
    cpp_src = f"{RES}/wrt_preflight.cpp"
    shutil.copy2("/mnt/c/Users/Utkarsh/.gemini/antigravity/brain/8fe24b79-10b4-422c-9512-0cea510736a2/scratch/wrt_preflight.cpp", cpp_src)
    cmd = [
        "clang++-18", "-O2", "-std=c++17", "-march=x86-64-v3", "-mtune=znver2", "-DNDEBUG",
        "-DAUX_BUILD=1", "-DNEURAL_HARNESS=1", "-DNEURAL_TF1_ONLY=1",
        f"-I{SRC}",
        cpp_src,
        f"{SRC}/preprocess/preprocessor.cpp",
        f"{SRC}/preprocess/dictionary.cpp",
        "-o", BIN,
    ]
    r = subprocess.run(cmd, text=True, capture_output=True)
    if r.returncode != 0:
        print("BUILD STDOUT:\n" + r.stdout)
        print("BUILD STDERR:\n" + r.stderr)
        raise SystemExit(r.returncode)
    print(f"BUILT {BIN} | {os.path.getsize(BIN)} B | {sha256_file(BIN)}")


def run_stage_case(name, path):
    wdir = f"{RES}/preflight_{name}"
    if os.path.exists(wdir):
        shutil.rmtree(wdir)
    os.makedirs(wdir, exist_ok=True)
    pref = f"{wdir}/{name}"
    r = subprocess.run([BIN, DICT, path, pref], cwd=wdir, text=True, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"preflight {name} failed rc={r.returncode}: {r.stderr}")
    stages = {}
    for st in ["post_wrt", "post_mbf", "post_ip", "post_ts"]:
        fp = f"{pref}.{st}"
        stages[st] = {"bytes": os.path.getsize(fp), "sha256": sha256_file(fp)}
    return stages


def main():
    # Verify immutable fixtures
    for k, (p, sz, sha) in FIXTURES.items():
        asz, asha = os.path.getsize(p), sha256_file(p)
        assert asz == sz and asha == sha, f"{k} mismatch: {asz}/{sz} {asha}/{sha}"
        print(f"OK | {p} | {asz} | {asha}")

    build_preflight()

    # Probe host kernel MADV_COLLAPSE and THP sysfs settings
    pr = subprocess.run([BIN, "--probe-thp"], text=True, capture_output=True, check=True)
    uname_r = subprocess.check_output(["uname", "-r"], text=True).strip()
    thp_en = open("/sys/kernel/mm/transparent_hugepage/enabled").read().strip()
    thp_def = open("/sys/kernel/mm/transparent_hugepage/defrag").read().strip()
    print(f"KERNEL: {uname_r} | THP enabled={thp_en} | defrag={thp_def}")
    print(pr.stdout.strip())

    out = {"kernel": uname_r, "thp_enabled": thp_en, "thp_defrag": thp_def, "madv_probe": pr.stdout.strip(), "cases": {}}

    for name in ["100kb", "1mb"]:
        st = run_stage_case(name, FIXTURES[name][0])
        out["cases"][name] = st
        fin = st["post_ts"]
        exp_b, exp_sha = REF_FINAL[name]
        assert fin["bytes"] == exp_b and fin["sha256"] == exp_sha, f"{name} mismatch: {fin} vs {(exp_b, exp_sha)}"
        print(f"VALIDATED {name}: final={fin['bytes']} B sha256={fin['sha256']} | stages={st}")

    # Run 10MB preflight ONLY after 100KB & 1MB matched identically
    st10 = run_stage_case("10mb", FIXTURES["10mb"][0])
    out["cases"]["10mb"] = st10
    fin10 = st10["post_ts"]
    print(f"10MB PREFLIGHT RESULT: final={fin10['bytes']} B sha256={fin10['sha256']}")
    for k, v in st10.items():
        print(f"  10mb.{k}: {v['bytes']} B | {v['sha256']}")

    if fin10["bytes"] >= 8000000:
        out["hard_gate_8m_passed"] = False
        with open(f"{RES}/preflight_summary.json", "w") as f:
            json.dump(out, f, indent=2)
        raise SystemExit(f"HARD GATE FAILED: 10MB stream {fin10['bytes']} >= 8,000,000")
    out["hard_gate_8m_passed"] = True

    # Create deterministic 4MB prefix from 10MB and run WRT/IP preflight on it too
    p4 = f"{RES}/enwik8_4mb_prefix.dat"
    with open(FIXTURES["10mb"][0], "rb") as src, open(p4, "wb") as dst:
        dst.write(src.read(4000000))
    # Verify original 10MB unchanged
    assert os.path.getsize(FIXTURES["10mb"][0]) == 10000000
    assert sha256_file(FIXTURES["10mb"][0]) == FIXTURES["10mb"][2]
    p4_sha = sha256_file(p4)
    st4 = run_stage_case("4mb", p4)
    out["4mb_prefix"] = {"path": p4, "bytes": os.path.getsize(p4), "sha256": p4_sha}
    out["cases"]["4mb"] = st4
    print(f"4MB PREFIX: {p4} | 4000000 B | {p4_sha}")
    print(f"4MB PREFLIGHT RESULT: final={st4['post_ts']['bytes']} B sha256={st4['post_ts']['sha256']}")
    for k, v in st4.items():
        print(f"  4mb.{k}: {v['bytes']} B | {v['sha256']}")

    with open(f"{RES}/preflight_summary.json", "w") as f:
        json.dump(out, f, indent=2)


if __name__ == "__main__":
    main()
