import os
import sys
import json
import sqlite3
import subprocess
import datetime
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "experiments"))

from ledger.db import get_db, record_benchmark_run, record_tier_metric, set_reigning_champion
from ledger.schema import GOLDEN_HASHES

def ingest():
    conn = get_db()
    c = conn.cursor()
    
    # Check completed runs via gh cli
    res = subprocess.run(["gh", "run", "list", "--repo", "Utkarsh-X/cmix", "--limit", "15", "--json", "databaseId,status,conclusion,headBranch,name,workflowName,createdAt,updatedAt"], capture_output=True, text=True)
    if res.returncode != 0:
        print(f"Error querying gh run list: {res.stderr}")
        return
        
    runs = json.loads(res.stdout)
    
    for r in runs:
        run_id = str(r["databaseId"])
        status = r["status"]
        conclusion = r.get("conclusion")
        branch = r["headBranch"]
        
        if status != "completed":
            continue
            
        # Check if run already recorded
        c.execute("SELECT run_uuid FROM benchmark_runs WHERE github_run_id = ?", (run_id,))
        if c.fetchone():
            continue
            
        print(f"\nProcessing completed run: {run_id} on branch {branch} (conclusion: {conclusion})")
        
        # Download artifacts
        art_dir = ROOT / "scratch" / f"run_{run_id}"
        summary_file = None
        if art_dir.exists():
            for path in art_dir.rglob("summary.json"):
                summary_file = path
                break

        if not summary_file:
            if art_dir.exists():
                shutil.rmtree(art_dir, ignore_errors=True)
            os.makedirs(art_dir, exist_ok=True)
            dl_res = subprocess.run(["gh", "run", "download", run_id, "--repo", "Utkarsh-X/cmix", "--dir", str(art_dir)], capture_output=True, text=True)
            if dl_res.returncode != 0:
                print(f"Failed to download artifacts for {run_id}: {dl_res.stderr}")
                continue
            for path in art_dir.rglob("summary.json"):
                summary_file = path
                break
            
        if not summary_file or not summary_file.exists():
            print(f"No summary.json found in artifacts for {run_id}")
            continue
            
        with open(summary_file, "r") as f:
            summary = json.load(f)
            
        exp_id = summary.get("experiment", "UNKNOWN")
        overall_pass = 1 if summary.get("overall_pass", False) else 0
        timestamp = summary.get("timestamp", datetime.datetime.now(datetime.timezone.utc).isoformat())
        
        print(f"Loaded summary for {exp_id}: overall_pass={overall_pass}")
        
        # Ensure experiment exists in experiments table to satisfy foreign key constraint
        c.execute("SELECT experiment_id FROM experiments WHERE experiment_id = ?", (exp_id,))
        if not c.fetchone():
            target_pillar = "Pillar 1" if ("syntax" in branch or "preproc" in branch or "meta" in branch) else "Pillar 2"
            c.execute("""
            INSERT INTO experiments (experiment_id, parent_id, created_at, target_pillar, hypothesis, decision_status, git_commit_sha, git_branch, author)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                exp_id,
                "EXP-167",
                datetime.datetime.now(datetime.timezone.utc).isoformat(),
                target_pillar,
                f"Automated benchmark run for {exp_id} on {branch}",
                "PENDING",
                "HEAD",
                branch,
                "autonomous-agent"
            ))
            conn.commit()

        # Record benchmark run
        import uuid
        run_uuid = str(uuid.uuid4())
        
        c.execute("""
        INSERT INTO benchmark_runs (run_uuid, experiment_id, github_run_id, runner_environment, executed_at, total_wall_clock_sec, overall_pass, record_file_path)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            run_uuid,
            exp_id,
            run_id,
            "GitHub Actions Azure VM (windows-latest)",
            datetime.datetime.now(datetime.timezone.utc).isoformat(),
            0.0,
            overall_pass,
            str(summary_file)
        ))
        conn.commit()
        
        # Process tier metrics
        tiers = summary.get("tiers", {})
        tier_mapping = {
            "Tier 1 (15KB)": (1, "test_15k.dat", 15000),
            "Tier 2 (100KB)": (2, "enwik8_100kb", 100000),
            "Tier 3 (1MB)": (3, "enwik8_1mb", 1000000)
        }
        
        is_all_wr = True
        for tier_name, t_data in tiers.items():
            if tier_name not in tier_mapping:
                continue
            t_level, fixture, raw_sz = tier_mapping[tier_name]
            comp_sz = t_data.get("comp_size", 0)
            bpc = (comp_sz * 8.0) / raw_sz if raw_sz > 0 else 0.0
            decomp_sha256 = t_data.get("decomp_sha256", "")
            expected_sha256 = GOLDEN_HASHES.get(fixture, "")
            sha_match = 1 if (decomp_sha256.upper() == expected_sha256.upper() and expected_sha256 != "") else 0
            
            # Query current champion
            c.execute("SELECT best_compressed_bytes FROM reigning_champions WHERE tier_level = ?", (t_level,))
            champ_row = c.fetchone()
            current_champ_sz = champ_row[0] if champ_row else 999999999
            
            delta_champ = comp_sz - current_champ_sz
            delta_stock = t_data.get("delta", 0)
            
            is_wr = 1 if (comp_sz < current_champ_sz and sha_match == 1) else 0
            if not is_wr:
                is_all_wr = False
                
            c.execute("""
            INSERT INTO tier_metrics (run_uuid, tier_level, fixture_name, raw_size_bytes, compressed_size_bytes, bpc, delta_vs_reigning_champ, delta_vs_stock_baseline, compress_time_sec, decompress_time_sec, peak_rss_mb, decomp_sha256, expected_sha256, sha256_match, is_world_record)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                run_uuid,
                t_level,
                fixture,
                raw_sz,
                comp_sz,
                bpc,
                delta_champ,
                delta_stock,
                t_data.get("compress_time_sec", 0.0),
                t_data.get("decompress_time_sec", 0.0),
                0.0,
                decomp_sha256,
                expected_sha256,
                sha_match,
                is_wr
            ))
            conn.commit()
            
            print(f"  {tier_name}: {comp_sz} B (delta champ: {delta_champ:+d} B) | SHA match: {sha_match} | WR: {bool(is_wr)}")
            
            # Update reigning champ if new WR
            if is_wr:
                c.execute("""
                UPDATE reigning_champions
                SET current_experiment_id = ?, current_run_uuid = ?, best_compressed_bytes = ?, best_bpc = ?, established_at = ?
                WHERE tier_level = ?
                """, (
                    exp_id,
                    run_uuid,
                    comp_sz,
                    bpc,
                    datetime.datetime.now(datetime.timezone.utc).isoformat(),
                    t_level
                ))
                conn.commit()
                print(f"  >>> NEW ALL-TIME WORLD RECORD ESTABLISHED FOR {tier_name}: {comp_sz} B by {exp_id} <<<")
                
        # Update experiment decision status
        if is_all_wr and overall_pass:
            status_desc = "MERGED_WORLD_RECORD"
            c.execute("UPDATE experiments SET decision_status = ? WHERE experiment_id = ?", (status_desc, exp_id))
            conn.commit()
            print(f">>> {exp_id} IS A COMPLETE NEW WORLD RECORD WINNER! <<<")
        elif overall_pass:
            c.execute("UPDATE experiments SET decision_status = ? WHERE experiment_id = ?", ("EVALUATED", exp_id))
            conn.commit()
        else:
            c.execute("UPDATE experiments SET decision_status = ? WHERE experiment_id = ?", ("FAILED", exp_id))
            conn.commit()

if __name__ == "__main__":
    ingest()
