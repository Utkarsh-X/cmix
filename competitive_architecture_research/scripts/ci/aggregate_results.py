#!/usr/bin/env python3
"""Aggregate encode & decode provenance and telemetry artifacts with strict verification."""
import glob
import json
import os
import sys


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    art_root = sys.argv[1] if len(sys.argv) > 1 else "artifacts"
    variants = json.loads(sys.argv[2]) if len(sys.argv) > 2 else []
    expected_repeats = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    expect_decode = (sys.argv[4].lower() == "true") if len(sys.argv) > 4 else True

    enc_by_var = {v: [] for v in variants}
    dec_by_var = {}

    for p in sorted(glob.glob(os.path.join(art_root, "enc-*", "provenance.json"))):
        d = os.path.dirname(p)
        prov = load_json(p)
        tel_p = os.path.join(d, "telemetry.json")
        tel = load_json(tel_p) if os.path.exists(tel_p) else None
        v = prov.get("variant")
        if v in enc_by_var:
            enc_by_var[v].append({"prov": prov, "tel": tel})

    for p in sorted(glob.glob(os.path.join(art_root, "dec-*", "decode_provenance.json"))):
        d = os.path.dirname(p)
        prov = load_json(p)
        tel_p = os.path.join(d, "telemetry_dec.json")
        tel = load_json(tel_p) if os.path.exists(tel_p) else None
        v = prov.get("variant")
        dec_by_var[v] = {"prov": prov, "tel": tel}

    overall_pass = True
    report = {"variants": {}, "overall_status": "PASS"}
    md_lines = [
        "# NEIF 2.0 Remote Benchmark Aggregate Report",
        "",
        "| Variant | Repeats | Deterministic | Lossless Dec | Max VmRSS (KiB) | Max RssShmem (KiB) | VmSwap / SysSwap | Status |",
        "|---|---:|---|---|---:|---:|---|---|",
    ]

    for v in variants:
        encs = sorted(enc_by_var.get(v, []), key=lambda x: x["prov"].get("repeat", 0))
        dec = dec_by_var.get(v)
        reasons = []

        if len(encs) != expected_repeats:
            reasons.append(f"missing_encodes:{len(encs)}!={expected_repeats}")

        hashes = set()
        sizes = set()
        max_rss = 0
        max_shmem = 0
        max_swap = 0
        max_sysswap = 0
        for item in encs:
            pr, tl = item["prov"], item["tel"]
            if tl is None:
                reasons.append(f"missing_enc_telemetry_r{pr.get('repeat')}")
                continue
            if tl.get("exit_code") != 0 or tl.get("aborted"):
                reasons.append(f"enc_failed_r{pr.get('repeat')}:{tl.get('termination_reason')}")
            if not pr.get("archive_sha256") or pr.get("archive_bytes") is None:
                reasons.append(f"missing_archive_hash_r{pr.get('repeat')}")
            else:
                hashes.add(pr["archive_sha256"])
                sizes.add(pr["archive_bytes"])
            pk = tl.get("peak", {})
            max_rss = max(max_rss, pk.get("VmRSS_kib", 0))
            max_shmem = max(max_shmem, pk.get("RssShmem_kib", 0))
            max_swap = max(max_swap, pk.get("VmSwap_kib", 0))
            max_sysswap = max(max_sysswap, (tl.get("sys_pswpin_delta") or 0) + (tl.get("sys_pswpout_delta") or 0))
            if pk.get("VmSwap_kib", 0) > 0:
                reasons.append(f"enc_swap_r{pr.get('repeat')}")

        deterministic = (len(encs) == expected_repeats and len(hashes) == 1 and len(sizes) == 1)
        if not deterministic and len(encs) == expected_repeats:
            reasons.append("non_deterministic_archives")

        lossless = None
        if expect_decode:
            if not dec or not dec.get("tel"):
                reasons.append("missing_decode_evidence")
                lossless = False
            else:
                dpr, dtl = dec["prov"], dec["tel"]
                if dtl.get("exit_code") != 0 or dtl.get("aborted"):
                    reasons.append(f"dec_failed:{dtl.get('termination_reason')}")
                lossless = bool(dpr.get("lossless"))
                if not lossless:
                    reasons.append("decode_not_lossless")
                pk = dtl.get("peak", {})
                max_rss = max(max_rss, pk.get("VmRSS_kib", 0))
                max_shmem = max(max_shmem, pk.get("RssShmem_kib", 0))
                max_swap = max(max_swap, pk.get("VmSwap_kib", 0))
                max_sysswap = max(max_sysswap, (dtl.get("sys_pswpin_delta") or 0) + (dtl.get("sys_pswpout_delta") or 0))

        v_status = "PASS" if not reasons else "FAIL"
        if v_status != "PASS":
            overall_pass = False

        report["variants"][v] = {
            "status": v_status,
            "reasons": reasons,
            "deterministic": deterministic,
            "archive_bytes": next(iter(sizes)) if len(sizes) == 1 else list(sizes),
            "archive_sha256": next(iter(hashes)) if len(hashes) == 1 else list(hashes),
            "lossless": lossless,
            "max_VmRSS_kib": max_rss,
            "max_RssShmem_kib": max_shmem,
            "max_VmSwap_kib": max_swap,
            "max_sys_swap_delta": max_sysswap,
            "encodes": encs,
            "decode": dec,
        }
        md_lines.append(
            f"| `{v}` | {len(encs)}/{expected_repeats} | {deterministic} | {lossless} | {max_rss:,} | {max_shmem:,} | {max_swap} / {max_sysswap} | **{v_status}** {('(' + ','.join(reasons) + ')') if reasons else ''} |"
        )

    report["overall_status"] = "PASS" if overall_pass else "FAIL"
    with open("aggregate_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    with open("aggregate_summary.md", "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines) + "\n")

    print("\n".join(md_lines))
    if not overall_pass:
        sys.exit(1)


if __name__ == "__main__":
    main()
