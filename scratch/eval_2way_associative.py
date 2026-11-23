import os, json, subprocess, time

ZENITH_BIN = r"zenith\target\release\zenith.exe"
CFG_1WAY = "scratch/test_cfg_1way.json"
CFG_2WAY = "scratch/test_cfg_2way.json"

def run_eval(file_path, limit, cfg_path):
    cmd = [ZENITH_BIN, "mix-eval", file_path, "--config", cfg_path]
    if limit:
        cmd.extend(["--limit", str(limit)])
    t0 = time.time()
    res = subprocess.run(cmd, capture_output=True, text=True)
    dt = time.time() - t0
    out = res.stdout
    sz = None
    inv = "PASS!" in out
    for line in out.splitlines():
        if "Compressed size:" in line:
            sz = int(line.split(":")[1].strip().split()[0])
    return sz, inv, dt

# 1. Enwik8 Scaling Tiers
tiers = [
    ("100 KB", "corpora/enwik8/enwik8", 100_000),
    ("1 MB", "corpora/enwik8/enwik8", 1_000_000),
    ("5 MB", "scratch/scaling_eval/slice_5_mb.dat", None),
    ("10 MB", "corpora/enwik8/enwik8", 10_000_000),
]

print("=" * 80)
print("STAGE D: EVALUATING 2-WAY SET-ASSOCIATIVE RETRIEVAL (INV-033) UNDER 4.00 MiB PARITY")
print("=" * 80)
print(f"{'Tier':<10} | {'1-Way Baseline':<16} | {'2-Way Associative':<18} | {'Delta (Bytes)':<14} | {'Outcome':<8} | {'Speedup':<10}")
print("-" * 80)

tier_results = []
for label, path, lim in tiers:
    sz1, inv1, dt1 = run_eval(path, lim, CFG_1WAY)
    sz2, inv2, dt2 = run_eval(path, lim, CFG_2WAY)
    delta = sz2 - sz1
    pct = (delta / sz1) * 100.0
    outcome = "WIN" if delta < 0 else "LOSS" if delta > 0 else "TIE"
    speed = dt1 / max(dt2, 1e-9)
    print(f"{label:<10} | {sz1:>10} B ({dt1:.1f}s) | {sz2:>10} B ({dt2:.1f}s)   | {delta:>+8} B ({pct:+.2f}%) | {outcome:<8} | {speed:.2f}x")
    tier_results.append({
        "tier": label, "1way_size": sz1, "2way_size": sz2, "delta": delta,
        "outcome": outcome, "inv1": inv1, "inv2": inv2, "dt1": dt1, "dt2": dt2
    })

print("-" * 80)

# 2. 10 Canonical Fixtures
SCRATCH_DIR = "scratch/rcpp_k_sweep"
fixtures = [
    ("enwik8_0_1mb", "scratch/scaling_eval/slice_1_mb.dat", 1000000),
    ("enwik8_25_26mb", f"{SCRATCH_DIR}/enwik8_25mb_1mb.dat", 1000000),
    ("enwik8_50_51mb", f"{SCRATCH_DIR}/enwik8_50mb_1mb.dat", 1000000),
    ("alice29", "corpora/canterbury/alice29.txt", None),
    ("silesia_xml", f"{SCRATCH_DIR}/silesia_xml_1mb.dat", 1000000),
    ("silesia_dickens", f"{SCRATCH_DIR}/silesia_dickens_1mb.dat", 1000000),
    ("silesia_ooffice", f"{SCRATCH_DIR}/silesia_ooffice_1mb.dat", 1000000),
    ("silesia_mr", f"{SCRATCH_DIR}/silesia_mr_1mb.dat", 1000000),
    ("silesia_mozilla", f"{SCRATCH_DIR}/silesia_mozilla_1mb.dat", 1000000),
    ("silesia_webster", f"{SCRATCH_DIR}/silesia_webster_1mb.dat", 1000000)
]

print("\n10 CANONICAL FIXTURES SUITE:")
print(f"{'Fixture':<18} | {'1-Way Baseline':<14} | {'2-Way Associative':<18} | {'Delta (Bytes)':<14} | {'Outcome':<8}")
print("-" * 80)

tot1 = 0
tot2 = 0
wins = 0
losses = 0
ties = 0
fix_results = []

for name, path, lim in fixtures:
    sz1, inv1, dt1 = run_eval(path, lim, CFG_1WAY)
    sz2, inv2, dt2 = run_eval(path, lim, CFG_2WAY)
    delta = sz2 - sz1
    pct = (delta / sz1) * 100.0
    outcome = "WIN" if delta < 0 else "LOSS" if delta > 0 else "TIE"
    if outcome == "WIN": wins += 1
    elif outcome == "LOSS": losses += 1
    else: ties += 1
    tot1 += sz1
    tot2 += sz2
    print(f"{name:<18} | {sz1:>10} B   | {sz2:>10} B         | {delta:>+8} B ({pct:+.2f}%) | {outcome:<8}")
    fix_results.append({
        "fixture": name, "1way_size": sz1, "2way_size": sz2, "delta": delta,
        "outcome": outcome, "inv1": inv1, "inv2": inv2
    })

tot_delta = tot2 - tot1
tot_pct = (tot_delta / tot1) * 100.0
print("-" * 80)
print(f"TOTAL SUITE        | {tot1:>10} B   | {tot2:>10} B         | {tot_delta:>+8} B ({tot_pct:+.2f}%) | W:{wins}/L:{losses}/T:{ties}")
print("=" * 80)

summary = {
    "tier_results": tier_results,
    "fixture_results": fix_results,
    "total_1way": tot1,
    "total_2way": tot2,
    "total_delta": tot_delta,
    "wins": wins,
    "losses": losses,
    "ties": ties
}

with open("scratch/eval_2way_associative_results.json", "w") as f:
    json.dump(summary, f, indent=2)
