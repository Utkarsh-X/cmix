"""
SQLite storage tier for ChronoCompress ledger system.
Implements ACID transactions, WAL mode, and relational schema.
"""

import sqlite3
import os
from pathlib import Path
from typing import Optional, List, Dict, Any, Tuple

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "ledger.db"

SCHEMA_DDL = """
PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS experiments (
    experiment_id TEXT PRIMARY KEY,
    parent_id TEXT,
    created_at TIMESTAMP NOT NULL,
    target_pillar TEXT NOT NULL,
    hypothesis TEXT NOT NULL,
    decision_status TEXT NOT NULL,
    decision_reason TEXT,
    git_commit_sha TEXT NOT NULL,
    git_branch TEXT NOT NULL,
    author TEXT NOT NULL DEFAULT 'subagent',
    FOREIGN KEY(parent_id) REFERENCES experiments(experiment_id)
);

CREATE TABLE IF NOT EXISTS benchmark_runs (
    run_uuid TEXT PRIMARY KEY,
    experiment_id TEXT NOT NULL,
    github_run_id TEXT,
    runner_environment TEXT NOT NULL,
    executed_at TIMESTAMP NOT NULL,
    total_wall_clock_sec REAL NOT NULL,
    overall_pass INTEGER NOT NULL CHECK (overall_pass IN (0, 1)),
    record_file_path TEXT NOT NULL,
    FOREIGN KEY(experiment_id) REFERENCES experiments(experiment_id)
);

CREATE TABLE IF NOT EXISTS tier_metrics (
    metric_id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_uuid TEXT NOT NULL,
    tier_level INTEGER NOT NULL,
    fixture_name TEXT NOT NULL,
    raw_size_bytes INTEGER NOT NULL,
    compressed_size_bytes INTEGER NOT NULL,
    bpc REAL NOT NULL,
    delta_vs_reigning_champ INTEGER NOT NULL,
    delta_vs_stock_baseline INTEGER NOT NULL,
    compress_time_sec REAL NOT NULL,
    decompress_time_sec REAL NOT NULL,
    peak_rss_mb REAL,
    decomp_sha256 TEXT NOT NULL,
    expected_sha256 TEXT NOT NULL,
    sha256_match INTEGER NOT NULL CHECK (sha256_match IN (0, 1)),
    is_world_record INTEGER NOT NULL DEFAULT 0,
    telemetry_path TEXT,
    FOREIGN KEY(run_uuid) REFERENCES benchmark_runs(run_uuid)
);

CREATE TABLE IF NOT EXISTS reigning_champions (
    tier_level INTEGER PRIMARY KEY,
    fixture_name TEXT NOT NULL UNIQUE,
    current_experiment_id TEXT NOT NULL,
    current_run_uuid TEXT NOT NULL,
    best_compressed_bytes INTEGER NOT NULL,
    best_bpc REAL NOT NULL,
    golden_sha256 TEXT NOT NULL,
    established_at TIMESTAMP NOT NULL,
    FOREIGN KEY(current_experiment_id) REFERENCES experiments(experiment_id),
    FOREIGN KEY(current_run_uuid) REFERENCES benchmark_runs(run_uuid)
);

CREATE INDEX IF NOT EXISTS idx_experiments_pillar ON experiments(target_pillar);
CREATE INDEX IF NOT EXISTS idx_experiments_status ON experiments(decision_status);
CREATE INDEX IF NOT EXISTS idx_tier_metrics_fixture ON tier_metrics(fixture_name, compressed_size_bytes ASC);
CREATE INDEX IF NOT EXISTS idx_tier_metrics_wr ON tier_metrics(is_world_record);
"""

def get_db(db_path: Optional[Path] = None) -> sqlite3.Connection:
    target_path = Path(db_path or DEFAULT_DB_PATH)
    conn = sqlite3.connect(str(target_path), timeout=30.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA synchronous = NORMAL;")
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db(db_path: Optional[Path] = None) -> None:
    conn = get_db(db_path)
    with conn:
        conn.executescript(SCHEMA_DDL)
    conn.close()

def upsert_experiment(
    conn: sqlite3.Connection,
    experiment_id: str,
    created_at: str,
    target_pillar: str,
    hypothesis: str,
    decision_status: str,
    git_commit_sha: str,
    git_branch: str,
    parent_id: Optional[str] = None,
    decision_reason: Optional[str] = None,
    author: str = "subagent"
) -> None:
    with conn:
        conn.execute("""
            INSERT INTO experiments (
                experiment_id, parent_id, created_at, target_pillar,
                hypothesis, decision_status, decision_reason, git_commit_sha,
                git_branch, author
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(experiment_id) DO UPDATE SET
                parent_id = excluded.parent_id,
                created_at = excluded.created_at,
                target_pillar = excluded.target_pillar,
                hypothesis = excluded.hypothesis,
                decision_status = excluded.decision_status,
                decision_reason = excluded.decision_reason,
                git_commit_sha = excluded.git_commit_sha,
                git_branch = excluded.git_branch,
                author = excluded.author
        """, (
            experiment_id, parent_id, created_at, target_pillar,
            hypothesis, decision_status, decision_reason, git_commit_sha,
            git_branch, author
        ))

def record_benchmark_run(
    conn: sqlite3.Connection,
    run_uuid: str,
    experiment_id: str,
    github_run_id: Optional[str],
    runner_environment: str,
    executed_at: str,
    total_wall_clock_sec: float,
    overall_pass: bool,
    record_file_path: str
) -> None:
    with conn:
        conn.execute("""
            INSERT INTO benchmark_runs (
                run_uuid, experiment_id, github_run_id, runner_environment,
                executed_at, total_wall_clock_sec, overall_pass, record_file_path
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(run_uuid) DO UPDATE SET
                experiment_id = excluded.experiment_id,
                github_run_id = excluded.github_run_id,
                runner_environment = excluded.runner_environment,
                executed_at = excluded.executed_at,
                total_wall_clock_sec = excluded.total_wall_clock_sec,
                overall_pass = excluded.overall_pass,
                record_file_path = excluded.record_file_path
        """, (
            run_uuid, experiment_id, github_run_id, runner_environment,
            executed_at, total_wall_clock_sec, 1 if overall_pass else 0, record_file_path
        ))

def record_tier_metric(
    conn: sqlite3.Connection,
    run_uuid: str,
    tier_level: int,
    fixture_name: str,
    raw_size_bytes: int,
    compressed_size_bytes: int,
    bpc: float,
    delta_vs_reigning_champ: int,
    delta_vs_stock_baseline: int,
    compress_time_sec: float,
    decompress_time_sec: float,
    decomp_sha256: str,
    expected_sha256: str,
    sha256_match: bool,
    is_world_record: bool = False,
    peak_rss_mb: Optional[float] = None,
    telemetry_path: Optional[str] = None
) -> None:
    with conn:
        conn.execute("""
            INSERT INTO tier_metrics (
                run_uuid, tier_level, fixture_name, raw_size_bytes,
                compressed_size_bytes, bpc, delta_vs_reigning_champ,
                delta_vs_stock_baseline, compress_time_sec, decompress_time_sec,
                peak_rss_mb, decomp_sha256, expected_sha256, sha256_match,
                is_world_record, telemetry_path
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            run_uuid, tier_level, fixture_name, raw_size_bytes,
            compressed_size_bytes, bpc, delta_vs_reigning_champ,
            delta_vs_stock_baseline, compress_time_sec, decompress_time_sec,
            peak_rss_mb, decomp_sha256, expected_sha256,
            1 if sha256_match else 0, 1 if is_world_record else 0, telemetry_path
        ))

def get_reigning_champions(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
    cursor = conn.execute("""
        SELECT tier_level, fixture_name, current_experiment_id,
               current_run_uuid, best_compressed_bytes, best_bpc,
               golden_sha256, established_at
        FROM reigning_champions
        ORDER BY tier_level ASC
    """)
    return [dict(row) for row in cursor.fetchall()]

def set_reigning_champion(
    conn: sqlite3.Connection,
    tier_level: int,
    fixture_name: str,
    experiment_id: str,
    run_uuid: str,
    best_compressed_bytes: int,
    best_bpc: float,
    golden_sha256: str,
    established_at: str
) -> None:
    with conn:
        conn.execute("""
            INSERT INTO reigning_champions (
                tier_level, fixture_name, current_experiment_id,
                current_run_uuid, best_compressed_bytes, best_bpc,
                golden_sha256, established_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(tier_level) DO UPDATE SET
                fixture_name = excluded.fixture_name,
                current_experiment_id = excluded.current_experiment_id,
                current_run_uuid = excluded.current_run_uuid,
                best_compressed_bytes = excluded.best_compressed_bytes,
                best_bpc = excluded.best_bpc,
                golden_sha256 = excluded.golden_sha256,
                established_at = excluded.established_at
        """, (
            tier_level, fixture_name, experiment_id, run_uuid,
            best_compressed_bytes, best_bpc, golden_sha256, established_at
        ))
