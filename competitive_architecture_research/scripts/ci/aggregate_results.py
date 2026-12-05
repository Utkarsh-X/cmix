#!/usr/bin/env python3
"""Strictly validate NEIF 2.0 encode/decode artifacts, hashes, and resource telemetry."""
import glob
import hashlib
import json
import os
import sys


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def require_file(directory, name, reasons, label):
    path = os.path.join(directory, name)
    if not os.path.isfile(path):
        reasons.append(f"missing_{label}:{name}")
        return None
    return path


def telemetry_reasons(tel, label):
    reasons = []
    if tel is None:
        return [f"missing_{label}_telemetry"]
    if tel.get("exit_code") != 0 or tel.get("aborted"):
        reasons.append(f"{label}_failed:{tel.get('termination_reason')}")
    peak = tel.get("peak", {})
    if peak.get("VmSwap_kib") is None or peak.get("VmSwap_kib", 0) > 0:
        reasons.append(f"{label}_process_swap_nonzero_or_missing")
    sys_delta = tel.get("sys_swap_total_delta_pages")
    if sys_delta is None:
        swap_in, swap_out = tel.get("sys_pswpin_delta"), tel.get("sys_pswpout_delta")
        sys_delta = None if swap_in is None or swap_out is None else swap_in + swap_out
    if sys_delta is None or sys_delta != 0:
        reasons.append(f"{label}_system_swap_nonzero_or_missing:{sys_delta}")
    if peak.get("VmRSS_kib") is None or peak.get("RssShmem_kib") is None:
        reasons.append(f"{label}_memory_telemetry_incomplete")
    return reasons


def main():
    art_root = sys.argv[1] if len(sys.argv) > 1 else "artifacts"
    variants = json.loads(sys.argv[2]) if len(sys.argv) > 2 else []
    expected_repeats = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    expect_decode = (sys.argv[4].lower() == "true") if len(sys.argv) > 4 else True
    if not isinstance(variants, list) or not variants or expected_repeats < 1:
        raise SystemExit("Invalid aggregation inputs")
    if any(not isinstance(v, str) for v in variants) or len(set(variants)) != len(variants):
        raise SystemExit("Invalid variant list")

    enc_by_var = {v: [] for v in variants}
    dec_by_var = {}
    unexpected_artifacts = []
    for p in sorted(glob.glob(os.path.join(art_root, "enc-*", "provenance.json"))):
        d = os.path.dirname(p)
        prov = load_json(p)
        tel_p = os.path.join(d, "telemetry.json")
        tel = load_json(tel_p) if os.path.exists(tel_p) else None
        v = prov.get("variant")
        if v in enc_by_var:
            enc_by_var[v].append({"dir": d, "prov": prov, "tel": tel})
        else:
            unexpected_artifacts.append(f"unexpected_encode_variant:{v}")
    for p in sorted(glob.glob(os.path.join(art_root, "dec-*", "decode_provenance.json"))):
        d = os.path.dirname(p)
        prov = load_json(p)
        tel_p = os.path.join(d, "telemetry_dec.json")
        tel = load_json(tel_p) if os.path.exists(tel_p) else None
        v = prov.get("variant")
        if v in enc_by_var:
            dec_by_var[v] = {"dir": d, "prov": prov, "tel": tel}
        else:
            unexpected_artifacts.append(f"unexpected_decode_variant:{v}")

    overall_pass = not unexpected_artifacts
    report = {"variants": {}, "overall_status": "PASS", "unexpected_artifacts": unexpected_artifacts}
    md_lines = [
        "# NEIF 2.0 Remote Benchmark Aggregate Report",
        "",
        "| Variant | Repeats | Deterministic | Lossless Dec | Max VmRSS (KiB) | Max RssShmem (KiB) | Process/System Swap | Status |",
        "|---|---:|---|---|---:|---:|---|---|",
    ]

    for v in variants:
        encs = sorted(enc_by_var.get(v, []), key=lambda x: x["prov"].get("repeat", 0))
        dec = dec_by_var.get(v)
        reasons = []
        expected_numbers = list(range(1, expected_repeats + 1))
        actual_numbers = [x["prov"].get("repeat") for x in encs]
        if len(encs) != expected_repeats or sorted(actual_numbers) != expected_numbers:
            reasons.append(f"missing_or_duplicate_encodes:{actual_numbers}!={expected_numbers}")

        hashes, sizes = set(), set()
        max_rss = max_shmem = max_swap = max_sysswap = 0
        reference = None
        archive_by_repeat = {}
        for item in encs:
            pr, tl, d = item["prov"], item["tel"], item["dir"]
            label = f"encode_r{pr.get('repeat')}"
            reasons.extend(telemetry_reasons(tl, label))
            archive_path = require_file(d, "archive.cmix", reasons, f"{label}_archive")
            require_file(d, "runner_env.json", reasons, f"{label}_runner_env")
            require_file(d, "time_comp.txt", reasons, f"{label}_time")
            require_file(d, "stderr_comp.txt", reasons, f"{label}_stderr")
            if archive_path:
                actual_hash, actual_size = sha256_file(archive_path), os.path.getsize(archive_path)
                if pr.get("archive_sha256") != actual_hash:
                    reasons.append(f"archive_sha256_mismatch_r{pr.get('repeat')}")
                if pr.get("archive_bytes") != actual_size:
                    reasons.append(f"archive_size_mismatch_r{pr.get('repeat')}")
                hashes.add(actual_hash)
                sizes.add(actual_size)
                archive_by_repeat[pr.get("repeat")] = actual_hash
            if not pr.get("input_sha256") or not pr.get("binary_sha256"):
                reasons.append(f"missing_encode_provenance_r{pr.get('repeat')}")
            if reference is None:
                reference = pr
            else:
                for field in ("experiment_id", "workflow_commit_sha", "prefix_bytes",
                              "input_sha256", "binary_sha256", "dictionary_sha256",
                              "weights_sha256", "patch_sha256s"):
                    if pr.get(field) != reference.get(field):
                        reasons.append(f"encode_provenance_mismatch_{field}_r{pr.get('repeat')}")
            if tl:
                peak = tl.get("peak", {})
                max_rss = max(max_rss, peak.get("VmRSS_kib", 0) or 0)
                max_shmem = max(max_shmem, peak.get("RssShmem_kib", 0) or 0)
                max_swap = max(max_swap, peak.get("VmSwap_kib", 0) or 0)
                sd = tl.get("sys_swap_total_delta_pages")
                if sd is None:
                    si, so = tl.get("sys_pswpin_delta"), tl.get("sys_pswpout_delta")
                    sd = None if si is None or so is None else si + so
                if sd is not None:
                    max_sysswap = max(max_sysswap, sd)

        deterministic = (
            len(encs) == expected_repeats and
            sorted(actual_numbers) == expected_numbers and
            len(hashes) == 1 and len(sizes) == 1
        )
        if not deterministic:
            reasons.append("encode_archives_not_proven_deterministic")

        lossless = None
        if expect_decode:
            decode_reasons = []
            if not dec:
                decode_reasons.append("missing_decode_evidence")
                lossless = False
            else:
                dpr, dtl, dd = dec["prov"], dec["tel"], dec["dir"]
                decode_reasons.extend(telemetry_reasons(dtl, "decode"))
                archive_path = require_file(dd, "archive.cmix", decode_reasons, "decode_archive")
                restored_path = require_file(dd, "restored.dat", decode_reasons, "restored_fixture")
                require_file(dd, "runner_env.json", decode_reasons, "decode_runner_env")
                require_file(dd, "time_dec.txt", decode_reasons, "decode_time")
                require_file(dd, "stderr_dec.txt", decode_reasons, "decode_stderr")
                if dpr.get("experiment_id") != (reference or {}).get("experiment_id"):
                    decode_reasons.append("decode_experiment_id_mismatch")
                if archive_path:
                    actual_decode_archive_sha = sha256_file(archive_path)
                    if dpr.get("archive_sha256") != actual_decode_archive_sha:
                        decode_reasons.append("decode_archive_provenance_hash_mismatch")
                    if archive_by_repeat.get(1) != actual_decode_archive_sha:
                        decode_reasons.append("decode_archive_differs_from_encode_repeat_1")
                if reference and dpr.get("input_sha256") != reference.get("input_sha256"):
                    decode_reasons.append("decode_input_hash_mismatch")
                if restored_path:
                    restored_sha = sha256_file(restored_path)
                    restored_size = os.path.getsize(restored_path)
                    if dpr.get("restored_sha256") != restored_sha:
                        decode_reasons.append("restored_sha256_mismatch")
                    if dpr.get("restored_bytes") != restored_size:
                        decode_reasons.append("restored_size_mismatch")
                    if reference and restored_size != reference.get("prefix_bytes"):
                        decode_reasons.append("restored_prefix_size_mismatch")
                    if restored_sha != (reference or {}).get("input_sha256"):
                        decode_reasons.append("restored_input_sha256_mismatch")
                lossless = bool(dpr.get("lossless")) and not decode_reasons
                if not lossless:
                    decode_reasons.append("decode_not_proven_lossless")
                reasons.extend(decode_reasons)
                if dtl:
                    peak = dtl.get("peak", {})
                    max_rss = max(max_rss, peak.get("VmRSS_kib", 0) or 0)
                    max_shmem = max(max_shmem, peak.get("RssShmem_kib", 0) or 0)
                    max_swap = max(max_swap, peak.get("VmSwap_kib", 0) or 0)
                    sd = dtl.get("sys_swap_total_delta_pages")
                    if sd is None:
                        si, so = dtl.get("sys_pswpin_delta"), dtl.get("sys_pswpout_delta")
                        sd = None if si is None or so is None else si + so
                    if sd is not None:
                        max_sysswap = max(max_sysswap, sd)

        v_status = "PASS" if not reasons else "FAIL"
        if v_status != "PASS":
            overall_pass = False
        report["variants"][v] = {
            "status": v_status,
            "reasons": reasons,
            "deterministic": deterministic,
            "archive_bytes": next(iter(sizes)) if len(sizes) == 1 else sorted(sizes),
            "archive_sha256": next(iter(hashes)) if len(hashes) == 1 else sorted(hashes),
            "lossless": lossless,
            "max_VmRSS_kib": max_rss,
            "max_RssShmem_kib": max_shmem,
            "max_VmSwap_kib": max_swap,
            "max_sys_swap_delta_pages": max_sysswap,
            "encodes": [{"provenance": x["prov"], "telemetry": x["tel"]} for x in encs],
            "decode": {"provenance": dec["prov"], "telemetry": dec["tel"]} if dec else None,
        }
        md_lines.append(
            f"| `{v}` | {len(encs)}/{expected_repeats} | {deterministic} | {lossless} | "
            f"{max_rss:,} | {max_shmem:,} | {max_swap} / {max_sysswap} | "
            f"**{v_status}** {('(' + ','.join(reasons) + ')') if reasons else ''} |"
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
