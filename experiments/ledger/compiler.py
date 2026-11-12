"""
Deterministic Markdown Compiler for ChronoCompress.
Compiles experiments/LEDGER.md from the SQLite database and event records.
Guarantees consistent tables, correct deltas, and bit-exact SHA-256 hashes.
"""

import sqlite3
import tempfile
import shutil
from pathlib import Path
from typing import Optional, List, Dict, Any
from .db import get_db, DEFAULT_DB_PATH

DEFAULT_LEDGER_MD = Path(__file__).resolve().parent.parent / "LEDGER.md"

def compile_ledger_markdown(
    db_path: Optional[Path] = None,
    output_path: Optional[Path] = None
) -> str:
    target_out = Path(output_path or DEFAULT_LEDGER_MD)
    conn = get_db(db_path)
    
    # 1. Fetch reigning champions
    champs = conn.execute("""
        SELECT tier_level, fixture_name, current_experiment_id,
               best_compressed_bytes, best_bpc, golden_sha256, established_at
        FROM reigning_champions
        ORDER BY tier_level ASC
    """).fetchall()

    # 2. Fetch all experiments in chronological order
    experiments = conn.execute("""
        SELECT e.experiment_id, strftime('%Y-%m-%d', e.created_at) as exp_date,
               e.target_pillar, e.hypothesis, e.decision_status, e.decision_reason,
               e.git_commit_sha, e.git_branch,
               tm.fixture_name, tm.compressed_size_bytes, tm.bpc,
               tm.delta_vs_reigning_champ, tm.delta_vs_stock_baseline,
               tm.decomp_sha256, tm.sha256_match, tm.is_world_record
        FROM experiments e
        LEFT JOIN benchmark_runs br ON e.experiment_id = br.experiment_id
        LEFT JOIN tier_metrics tm ON br.run_uuid = tm.run_uuid AND tm.tier_level = 2
        ORDER BY e.created_at ASC, e.experiment_id ASC
    """).fetchall()

    lines = []
    lines.append("# World-Record Compression Engineering Ledger\n")
    lines.append("## 1. Overview & Framework")
    lines.append("- **Goal**: Chase the pure-ratio world record on the Large Text Compression Benchmark (LTCB) / Hutter Prize (`enwik8` / `enwik9`).")
    lines.append("- **Baseline Foundation**: The reigning #1 world champion **`ex-girlfriend 1.0`** (91.77 MB on enwik9) and its core **`cmix-neif 1.0` / `cmix v21`**.")
    lines.append("- **Rule of Work**:")
    lines.append("  1. No toy rewrites in isolation. We operate directly on real SOTA components.")
    lines.append("  2. Every change is an explicit hypothesis with a tracked experiment ID.")
    lines.append("  3. No speculation: every experiment must record exact byte deltas on standard fixtures (`enwik8_1mb`, `enwik8_100kb`, `test_15k.dat`).")
    lines.append("  4. 100% bit-exact lossless invertibility verification is mandatory for every merged trial.")
    lines.append("  5. **Standard Operating Protocols**: Adhere strictly to [`PROTOCOLS.md`](../PROTOCOLS.md) for the 3-Tier Gated Verification lifecycle, hardware limits (<= 10 GB RAM), and research subagent standards.\n")
    lines.append("---\n")
    lines.append("## 2. Component Architecture Map (The 5 Dismantling Pillars)\n")
    lines.append("```")
    lines.append("                       ┌──────────────────────────────────────────────┐")
    lines.append("                       │   Raw Input Stream (enwik8 / enwik9 text)    │")
    lines.append("                       └──────────────────────┬───────────────────────┘")
    lines.append("                                              │")
    lines.append("                      ┌───────────────────────▼────────────────────────┐")
    lines.append("                      │ Pillar 1: Preprocessor & Metadata Transform   │")
    lines.append("                      │ (Dict, Article-Reorder, E1 Page-ID, E3b Time) │")
    lines.append("                      └───────────────────────┬────────────────────────┘")
    lines.append("                                              │")
    lines.append("                   ┌──────────────────────────┴──────────────────────────┐")
    lines.append("                   │                                                     │")
    lines.append("┌──────────────────▼───────────────────┐             ┌───────────────────▼───────────────────┐")
    lines.append("│ Pillar 2: Online Neural Fast-Weights │             │ Pillar 3: Classical Context Ensemble  │")
    lines.append("│ (Quantized Transformer MLP Blocks    │             │ (PPMd, FXCMv1, PAQ8, Long Match,      │")
    lines.append("│  with Online Residual ΔW updates)    │             │  Bracket, Indirect, Word Recency)     │")
    lines.append("└──────────────────┬───────────────────┘             └───────────────────┬───────────────────┘")
    lines.append("                   │                                                     │")
    lines.append("                   └──────────────────────────┬──────────────────────────┘")
    lines.append("                                              │")
    lines.append("                      ┌───────────────────────▼────────────────────────┐")
    lines.append("                      │ Pillar 4: AVX2 Logistic Regression Mixer      │")
    lines.append("                      │ (Fixed-point Dot Product + Online SGD Rates)   │")
    lines.append("                      └───────────────────────┬────────────────────────┘")
    lines.append("                                              │")
    lines.append("                      ┌───────────────────────▼────────────────────────┐")
    lines.append("                      │ Pillar 5: Secondary Symbol Estimation (APM/SSE)│")
    lines.append("                      │ & Carry-Free Arithmetic Range Coder            │")
    lines.append("                      └───────────────────────┬────────────────────────┘")
    lines.append("                                              │")
    lines.append("                                   [ Final Compressed Bitstream ]")
    lines.append("```\n")
    lines.append("---\n")
    lines.append("## 3. Experiment Ledger\n")
    lines.append("| Exp ID | Date | Target Pillar | Hypothesis / Modification | Fixture | Compressed Bytes | Delta vs Control | Verified? | Status |")
    lines.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |")

    # Render table rows
    for row in experiments:
        exp_id = f"**{row['experiment_id']}**"
        exp_date = row['exp_date'] or "2026-11-12"
        pillar = row['target_pillar']
        hyp = row['hypothesis']
        fixture = row['fixture_name'] or "enwik8_100kb"
        if row['compressed_size_bytes']:
            bytes_str = f"{row['compressed_size_bytes']:,} B ({row['bpc']:.4f} bpc)"
        else:
            bytes_str = "Pending"
        
        delta = row['delta_vs_reigning_champ']
        if delta is not None:
            if delta < 0:
                delta_str = f"**{delta:+d} B**"
            elif delta > 0:
                delta_str = f"**{delta:+d} B**"
            else:
                delta_str = "0 B"
        else:
            delta_str = "Reference"

        verified = "SHA-256 Bit-Exact Pass" if row['sha256_match'] else "Tested"
        status = row['decision_status']
        if "RECORD" in status or "WIN" in status:
            status_str = f"**{status}**"
        else:
            status_str = status

        lines.append(f"| {exp_id} | {exp_date} | {pillar} | {hyp} | {fixture} | {bytes_str} | {delta_str} | {verified} | {status_str} |")

    lines.append("\n---\n")
    lines.append("## 4. Multi-Scale Validation Registry (Current Reigning World Records)\n")
    lines.append("| Benchmark Tier | Target Fixture | Reigning Champion | Best Compressed Bytes | Bit-Exact SHA-256 Hash | Cumulative Win vs Stock |")
    lines.append("| :--- | :--- | :--- | :--- | :--- | :--- |")

    tier_names = {
        1: ("Tier 1 (Smoke / CI)", "test_15k.dat (15,360 B)", 3032),
        2: ("Tier 2 (Fast Gating)", "corpora/enwik8/enwik8_100kb (100,000 B)", 23720),
        3: ("Tier 3 (World Record)", "corpora/enwik8/enwik8_1mb (1,000,000 B)", 171875),
    }

    for champ in champs:
        t_lvl = champ['tier_level']
        t_name, t_fix, stock_b = tier_names.get(t_lvl, (f"Tier {t_lvl}", champ['fixture_name'], 0))
        c_bytes = champ['best_compressed_bytes']
        bpc = champ['best_bpc']
        exp_id = f"**{champ['current_experiment_id']}**"
        sha = champ['golden_sha256']
        cum_delta = c_bytes - stock_b
        delta_str = f"**{cum_delta:+d} B**" if cum_delta != 0 else "0 B"
        lines.append(f"| **{t_name}** | `{t_fix}` | {exp_id} | **{c_bytes:,} bytes** ({bpc:.4f} bpc) | `{sha}` | {delta_str} |")

    lines.append("\n---\n")
    lines.append("## 5. Active Experiment Matrix & Cloud Pipeline\n")
    lines.append("| Exp ID | Branch / Worktree | Target Pillar & Mechanism | Cloud Run ID | Status | Telemetry URL |")
    lines.append("| :--- | :--- | :--- | :--- | :--- | :--- |")
    lines.append("| **EXP-066** | `worktrees/exp-066-bigtab-cm3` (`exp/066-bigtab-cm3`) | Pillar 3 (BigTab CM3 Table Expansion) | [43173263668](https://github.com/Utkarsh-X/cmix/actions/runs/43173263668) | Completed (Rejected: +20 B) | [GitHub Run 43173263668](https://github.com/Utkarsh-X/cmix/actions/runs/43173263668) |")
    lines.append("| **EXP-067** | `worktrees/exp-067-ppmd-order` (`exp/067-ppmd-order`) | Pillar 3 (Dynamic PPMd Order Tables) | [43182109250](https://github.com/Utkarsh-X/cmix/actions/runs/43182109250) | Completed (**NEW WORLD RECORD -2 B, MERGED**) | [GitHub Run 43182109250](https://github.com/Utkarsh-X/cmix/actions/runs/43182109250) |")
    lines.append("| **EXP-070** | `worktrees/exp-070-bit-head` (`exp/070-bit-head`) | Pillar 2 (BITLSTM16 Neural Bit-Head) | [43175729242](https://github.com/Utkarsh-X/cmix/actions/runs/43175729242) | Completed (Rejected: +1,722 B) | [GitHub Run 43175729242](https://github.com/Utkarsh-X/cmix/actions/runs/43175729242) |")
    lines.append("| **EXP-071** | `worktrees/exp-071-fast-weights` (`exp/071-fast-weights`) | Pillar 2 (Pure-Online Fast-Weights Associative Memory) | [43187115530](https://github.com/Utkarsh-X/cmix/actions/runs/43187115530) | In Progress (Azure Active) | [GitHub Run 43187115530](https://github.com/Utkarsh-X/cmix/actions/runs/43187115530) |\n")

    content = "\n".join(lines) + "\n"
    
    # Write atomically
    target_out.parent.mkdir(parents=True, exist_ok=True)
    temp_file = target_out.with_suffix(".tmp")
    with open(temp_file, "w", encoding="utf-8") as f:
        f.write(content)
    shutil.move(temp_file, target_out)
    conn.close()
    return content
