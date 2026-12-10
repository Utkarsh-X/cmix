# TASK014I — Benchmark Repository Structure (`cmix-benchmark-harness`)

## 1. Directory Layout
```text
cmix-benchmark-harness/
├── .github/
│   └── workflows/          # Bounded CI workflows (criu_smoke_test.yml, etc.)
├── scripts/                # Resource monitor, provenance collector, SHA-256 verifier
├── configs/                # P0 / P2 benchmark configs & pinned canonical commit manifests
├── criu_smoke_test/        # Synthetic multi-threaded CRIU checkpoint/restore test
├── benchmark/              # P0 / P2 orchestration wrappers (referencing immutable cmix SHA)
├── competitors/            # Isolated competitor harnesses (separate from NEIF coder stream)
├── results/                # Lightweight JSON/CSV manifests & summaries only (no binaries/archives)
├── docs/                   # Scope, provenance rules, cost/resource policy, credential policy
├── .gitignore              # Excludes checkpoints, enwik9, archives, binaries, raw logs, .env
└── README.md               # Portfolio-grade overview, quickstart, and reproducibility guide
```

## 2. Core Policies Enforced in `docs/` & `README.md`
1. **Scope & Non-Goals:** Harness and evaluation only; never forks or replaces `Utkarsh-X/cmix` production source.
2. **Immutable Provenance:** Every run records `Utkarsh-X/cmix` URL, exact commit SHA, branch name, patch SHA-256s, compiler/OS/kernel/CPU info, input size & SHA-256, binary SHA-256, and experiment config.
3. **Credential Security:** `.gitignore` + pre-commit hygiene block `.env`, `*.pem`, `*.key`, tokens, and raw credentials; GitHub Actions uses standard `GITHUB_TOKEN` only.
4. **Experiment Naming Convention:** `<YYYYMMDD>-<target>-<variant>-<input>-<run_id>` (e.g., `20261210-criu-smoke-synthetic-001`).
5. **Result Manifest Schema (`results/<exp_id>/manifest.json`):** JSON schema capturing `experiment_id`, `cmix_commit_sha`, `runner_env`, `inputs`, `outputs`, `telemetry_peak`, `verification_status`, and `pass_fail`.
