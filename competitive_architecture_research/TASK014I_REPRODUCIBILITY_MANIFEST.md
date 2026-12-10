# TASK014I — Reproducibility Manifest

## 1. Canonical Repository State (`Utkarsh-X/cmix`, Verified `2026-12-10`)
- **Canonical Repository:** `https://github.com/Utkarsh-X/cmix` (unmodified)
- **Research Branch (`research/neif2-task012-history`):** `e25bedfe908edaaa5086eeaa20982364fece4f0f`
- **Master Branch:** `d093f0cae2017a62aaa4c9ba4ca493e16dda8591` (local) / `17a3915ea7eb84d735ca46bb0d325f67f53d46c2` (`origin/master`) — untouched
- **TASK014I Docs Branch:** `exp/task014i-workspace-prep` (planning/audit docs only; zero CRIU workflows or compressor code changes)

## 2. Authentication & Org Availability Checks (`2026-12-10`)
- `gh auth status`: Logged in as `Utkarsh-X` (`gist`, `read:org`, `repo`, `workflow` scopes).
- `gh api orgs/cmix-bench-lab`: `HTTP 404 Not Found` (available; requires owner org creation in web UI or `admin:org` scope).
- Alternatives checked (`HTTP 404 Not Found`): `neif-bench-lab`, `hutter-bench-lab`, `cmix-eval-lab`.

## 3. Resolution (Owner Decision Applied `2026-12-10`)
Owner selected **Option B** (single-account simplicity, all commits under `Utkarsh-X`):
- Created and initialized `https://github.com/Utkarsh-X/cmix-benchmark-harness` (default branch `main`, feature branch `feat/criu-smoke-test-harness`).
- Canonical repository `Utkarsh-X/cmix` (`research/neif2-task012-history` at `e25bedfe908edaaa5086eeaa20982364fece4f0f`, `master` at `d093f0cae2017a62aaa4c9ba4ca493e16dda8591`) remains untouched.
