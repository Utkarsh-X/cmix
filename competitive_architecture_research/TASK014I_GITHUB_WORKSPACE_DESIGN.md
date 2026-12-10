# TASK014I — GitHub Workspace Design

## 1. Design Philosophy (Clean, Simple, Showcase-Grade)
To keep `Utkarsh-X/cmix` clean as the canonical CMIX/NEIF compressor research repository while maintaining a professional, recruiter-ready engineering portfolio:
- **All engineering commits** are authored by `Utkarsh-X` so project ownership and commit history remain clear and authentic.
- **Canonical repository (`Utkarsh-X/cmix`)** stays strictly for compressor source, verified patches, and core architecture research (`master` untouched, `research/neif2-task012-history` clean of experimental CRIU harnesses).
- **Separate Benchmark Harness Repository (`cmix-bench-lab/cmix-benchmark-harness`)** holds CRIU smoke tests, benchmark orchestration, resource monitors, competitor harnesses, and result manifests. It checks out `Utkarsh-X/cmix` at an **immutable commit SHA** for every experiment.

## 2. Organization & Repository Naming (Owner Decision Applied)
- **Selected Repository:** `https://github.com/Utkarsh-X/cmix-benchmark-harness` (public, owned directly by `Utkarsh-X`, zero extra accounts or organization overhead).
- *(Note: `cmix-bench-lab`, `neif-bench-lab`, `hutter-bench-lab`, and `cmix-eval-lab` were verified available via `gh api` on `2026-12-10`, and the owner explicitly selected Option B `Utkarsh-X/cmix-benchmark-harness` to keep the setup simple and keep all commits under `Utkarsh-X`.)*

## 3. Simplicity & Policy Compliance
- Single-account, showcase-grade commit history under `Utkarsh-X`.
- Bounded experiments (such as the synthetic CRIU smoke test) run cleanly within standard public GitHub-hosted Linux runner limits (`<= 6h` per job).
- Heavy multi-day `enwik9` runs use an explicitly authorized self-hosted runner or cloud VM attached to the benchmark repository — never multiple personal accounts to bypass GitHub limits.
