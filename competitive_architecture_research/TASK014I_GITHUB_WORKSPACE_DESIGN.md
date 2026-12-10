# TASK014I — GitHub Workspace Design

## 1. Design Philosophy (Clean, Simple, Showcase-Grade)
To keep `Utkarsh-X/cmix` clean as the canonical CMIX/NEIF compressor research repository while maintaining a professional, recruiter-ready engineering portfolio:
- **All engineering commits** are authored by `Utkarsh-X` so project ownership and commit history remain clear and authentic.
- **Canonical repository (`Utkarsh-X/cmix`)** stays strictly for compressor source, verified patches, and core architecture research (`master` untouched, `research/neif2-task012-history` clean of experimental CRIU harnesses).
- **Separate Benchmark Harness Repository (`cmix-bench-lab/cmix-benchmark-harness`)** holds CRIU smoke tests, benchmark orchestration, resource monitors, competitor harnesses, and result manifests. It checks out `Utkarsh-X/cmix` at an **immutable commit SHA** for every experiment.

## 2. Organization & Repository Naming
Checked via `gh api orgs/<name>` on `2026-12-10` (all returned `HTTP 404 Not Found` / available):
- **Preferred Organization:** `cmix-bench-lab`
- **Professional Alternatives (if preferred):** `neif-bench-lab`, `hutter-bench-lab`, `cmix-eval-lab`
- **Repository:** `cmix-benchmark-harness` (public, MIT/Apache-2.0 or matching canonical license)

## 3. Simplicity & Policy Compliance
- No complex multi-account choreography or quota-evasion workarounds.
- Bounded experiments (such as the synthetic CRIU smoke test) run cleanly within standard public GitHub-hosted Linux runner limits (`<= 6h` per job).
- Heavy multi-day `enwik9` runs use an explicitly authorized self-hosted runner or cloud VM attached to the benchmark repository — never multiple personal accounts to bypass GitHub limits.

## 4. Owner Authorization Required to Proceed
Creating a new GitHub Organization requires interactive owner action in the GitHub UI (or `admin:org` scope). See `TASK014I_AUTHENTICATION_AND_PERMISSIONS.md` for the exact 2-minute setup steps.
