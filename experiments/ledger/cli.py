"""
Unified CLI interface for ChronoCompress (python -m ledger / cmix-ledger).
"""

import sys
import argparse
import json
import sqlite3
from pathlib import Path
from typing import List, Optional

from .db import get_db, init_db, get_reigning_champions, DEFAULT_DB_PATH
from .compiler import compile_ledger_markdown, DEFAULT_LEDGER_MD
from .schema import GOLDEN_HASHES, STOCK_BASELINE

def cmd_status(args):
    conn = get_db()
    champs = get_reigning_champions(conn)
    print("=" * 88)
    print("CMIX BENCHMARK & EXPERIMENT ORCHESTRATION STATUS")
    print("=" * 88)
    print("[REIGNING CHAMPIONS]")
    tier_labels = {
        1: "Tier 1 (15KB) ",
        2: "Tier 2 (100KB)",
        3: "Tier 3 (1MB)  ",
    }
    for c in champs:
        t_str = tier_labels.get(c['tier_level'], f"Tier {c['tier_level']}     ")
        sha_short = c['golden_sha256'][:8] + "..."
        print(f"  {t_str}: {c['current_experiment_id']} | {c['best_compressed_bytes']:,} B | {c['best_bpc']:.4f} bpc | SHA: {sha_short} (Pass)")
    
    # Active and recent champion experiments
    active = conn.execute("""
        SELECT e.experiment_id, e.git_branch, e.decision_status, br.github_run_id
        FROM experiments e
        LEFT JOIN benchmark_runs br ON br.run_uuid = (
            SELECT br2.run_uuid FROM benchmark_runs br2
            WHERE br2.experiment_id = e.experiment_id
            ORDER BY br2.executed_at DESC LIMIT 1
        )
        WHERE e.decision_status LIKE '%ACTIVE%' OR e.decision_status LIKE '%ACCEPTED%' OR e.decision_status LIKE '%CONFIRMED%'
        ORDER BY e.created_at DESC LIMIT 10
    """).fetchall()
    print("\n[RECENT CHAMPIONS & ACTIVE CLOUD BRANCHES]")
    for a in active:
        rid = a['github_run_id'] or '-'
        print(f"  {a['experiment_id']:<10} | Branch: {a['git_branch']:<24} | Run: {rid:<12} | Status: {a['decision_status']}")
    print("=" * 88)
    conn.close()

def cmd_records(args):
    conn = get_db()
    champs = get_reigning_champions(conn)
    print("-" * 80)
    print(f"{'Tier':<16} | {'Fixture':<15} | {'Champion':<10} | {'Bytes':<10} | {'BPC':<8} | {'SHA-256':<16}")
    print("-" * 80)
    for c in champs:
        sha_short = c['golden_sha256'][:14] + ".."
        print(f"Tier {c['tier_level']:<11} | {c['fixture_name']:<15} | {c['current_experiment_id']:<10} | {c['best_compressed_bytes']:<10} | {c['best_bpc']:<8.4f} | {sha_short:<16}")
    print("-" * 80)
    conn.close()

def cmd_show(args):
    exp_id = args.experiment_id.upper()
    conn = get_db()
    exp = conn.execute("SELECT * FROM experiments WHERE experiment_id = ?", (exp_id,)).fetchone()
    if not exp:
        print(f"Error: Experiment {exp_id} not found in database.")
        conn.close()
        return 1
    print("=" * 80)
    print(f"EXPERIMENT DOSSIER: {exp['experiment_id']}")
    print("=" * 80)
    print(f"Target Pillar  : {exp['target_pillar']}")
    print(f"Created At     : {exp['created_at']}")
    print(f"Git Branch     : {exp['git_branch']}")
    print(f"Git Commit     : {exp['git_commit_sha']}")
    print(f"Decision Status: {exp['decision_status']}")
    if exp['decision_reason']:
        print(f"Reason / Notes : {exp['decision_reason']}")
    print(f"\nHypothesis:\n  {exp['hypothesis']}")
    
    # Query tier metrics
    metrics = conn.execute("""
        SELECT tm.* FROM tier_metrics tm
        JOIN benchmark_runs br ON tm.run_uuid = br.run_uuid
        WHERE br.experiment_id = ?
        ORDER BY tm.tier_level ASC
    """, (exp_id,)).fetchall()
    if metrics:
        print("\nBenchmark Results:")
        print(f"  {'Tier':<8} | {'Fixture':<14} | {'Compressed':<10} | {'Delta Champ':<12} | {'Decomp SHA-256':<16} | {'Pass'}")
        print("  " + "-" * 75)
        for m in metrics:
            sha_short = m['decomp_sha256'][:14] + ".."
            pass_str = "PASS" if m['sha256_match'] else "FAIL"
            print(f"  Tier {m['tier_level']:<3} | {m['fixture_name']:<14} | {m['compressed_size_bytes']:<10} | {m['delta_vs_reigning_champ']:<+12} | {sha_short:<16} | {pass_str}")
    print("=" * 80)
    conn.close()

def cmd_compile(args):
    out = compile_ledger_markdown()
    print(f"Successfully compiled {DEFAULT_LEDGER_MD} ({len(out)} bytes).")

def main(args: Optional[List[str]] = None):
    parser = argparse.ArgumentParser(prog="ledger", description="ChronoCompress Experiment Ledger CLI")
    subparsers = parser.add_subparsers(dest="subcommand", required=True)

    # status
    p_status = subparsers.add_parser("status", help="Show current system status & champions")
    p_status.set_defaults(func=cmd_status)

    # records
    p_records = subparsers.add_parser("records", help="List all reigning world records")
    p_records.set_defaults(func=cmd_records)

    # show
    p_show = subparsers.add_parser("show", help="Show details for a specific experiment")
    p_show.add_argument("experiment_id", help="e.g. EXP-067 or EXP-071")
    p_show.set_defaults(func=cmd_show)

    # compile
    p_compile = subparsers.add_parser("compile", help="Compile experiments/LEDGER.md from database")
    p_compile.set_defaults(func=cmd_compile)

    parsed = parser.parse_args(args)
    return parsed.func(parsed)

if __name__ == "__main__":
    sys.exit(main())
