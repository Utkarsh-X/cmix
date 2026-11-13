import sys
sys.path.insert(0, ".")
import sqlite3
import uuid
from pathlib import Path
from experiments.ledger.compiler import compile_ledger_markdown

db_path = Path("experiments/ledger.db")
conn = sqlite3.connect(str(db_path))

runs = [
    {
        "id": "EXP-103",
        "parent_id": "EXP-102",
        "created_at": "2026-11-13 05:30:21",
        "target_pillar": "Pillar 3 / High-Order Match & Mixers",
        "hypothesis": "High-Order Match Models (orders 9, 10, 12 with 4M/1M caps) and Layer-0 ContextHash Mixers (orders 8, 12)",
        "decision_status": "IN_FLIGHT",
        "decision_reason": "Dispatched to Azure runner VM (Run ID 43372448028). Local Tier 1 passed 100% bit-exact SHA-256 match (2,974 bytes).",
        "git_commit_sha": "70d20d9",
        "git_branch": "exp/103-high-order-match",
        "github_run_id": "43372448028",
    },
    {
        "id": "EXP-104",
        "parent_id": "EXP-102",
        "created_at": "2026-11-13 05:47:12",
        "target_pillar": "Pillar 3 / Wikilink & Section Header FSM",
        "hypothesis": "Dense 64-state WikilinkContext FSM for Wikilink Target (1..16), Anchor (17..32), Category (33..48), and Section Header (49..63)",
        "decision_status": "IN_FLIGHT",
        "decision_reason": "Dispatched to Azure runner VM (Run ID 43374283577). Captures 192,938 bytes (19.29% of 1MB). Local Tier 1 passed 100% bit-exact SHA-256 match (2,974 bytes).",
        "git_commit_sha": "5e53e7a",
        "git_branch": "exp/104-wikilink-context",
        "github_run_id": "43374283577",
    }
]

for r in runs:
    conn.execute("""
    INSERT OR REPLACE INTO experiments (
        experiment_id, parent_id, created_at, target_pillar, hypothesis,
        decision_status, decision_reason, git_commit_sha, git_branch, author
    ) VALUES (
        ?, ?, ?, ?, ?, ?, ?, ?, ?, 'subagent'
    )
    """, (
        r["id"], r["parent_id"], r["created_at"], r["target_pillar"],
        r["hypothesis"], r["decision_status"], r["decision_reason"],
        r["git_commit_sha"], r["git_branch"]
    ))

conn.commit()
conn.close()

compile_ledger_markdown()
print("EXP-103 and EXP-104 registered in ledger and LEDGER.md recompiled successfully.")
