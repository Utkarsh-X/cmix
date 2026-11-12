"""
Schema validation, constants, and cryptographic hash invariants for ChronoCompress.
"""

import json
from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any, List

# Official Golden SHA-256 Invariants (Strict Roundtrip Verification)
GOLDEN_HASHES = {
    "test_15k.dat": "A7C22EFF48842CE33DA9193B0DBFF2B5EDA5BD694BD7D515C11E288779706DD0",
    "enwik8_100kb": "581BEE9758C531DE3795885A1ADB331B9C51BFDEEFD9A63407815479E22A9072",
    "enwik8_1mb": "369B688978F649681136198FB96DB14C1616756260C55FB4B65E9BC049552CAD",
}

# Stock cmix v21 uncompressed and compressed baselines
STOCK_BASELINE = {
    "test_15k.dat": 3032,
    "enwik8_100kb": 19448,
    "enwik8_1mb": 171875,
}

@dataclass
class TierResult:
    fixture_name: str
    raw_bytes: int
    compressed_bytes: int
    bits_per_character: float
    delta_vs_champion: int
    delta_vs_stock_baseline: int
    compress_time_sec: float
    decompress_time_sec: float
    decomp_sha256: str
    expected_sha256: str
    bit_exact_pass: bool
    peak_rss_mb: Optional[float] = None
    telemetry_ref: Optional[str] = None

@dataclass
class GitContext:
    commit_sha: str
    branch: str
    is_dirty: bool = False
    diff_stat: Optional[str] = None

@dataclass
class HardwareContext:
    runner_type: str
    cpu_model: str
    core_count: int
    ram_total_gb: float
    os: str

@dataclass
class ExperimentRecord:
    schema_version: str
    experiment_id: str
    timestamp_utc: str
    target_pillar: str
    hypothesis: str
    git_context: GitContext
    hardware_context: HardwareContext
    tiers: Dict[str, TierResult]
    evaluation_status: str
    parent_experiment_id: Optional[str] = None
    decision_notes: Optional[str] = None
    artifacts: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ExperimentRecord":
        git = GitContext(**data["git_context"])
        hw = HardwareContext(**data["hardware_context"])
        tiers = {k: TierResult(**v) for k, v in data["tiers"].items()}
        return cls(
            schema_version=data.get("schema_version", "1.0.0"),
            experiment_id=data["experiment_id"],
            timestamp_utc=data["timestamp_utc"],
            target_pillar=data["target_pillar"],
            hypothesis=data["hypothesis"],
            git_context=git,
            hardware_context=hw,
            tiers=tiers,
            evaluation_status=data["evaluation_status"],
            parent_experiment_id=data.get("parent_experiment_id"),
            decision_notes=data.get("decision_notes"),
            artifacts=data.get("artifacts"),
        )
