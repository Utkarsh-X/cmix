# TASK014I — Resource, Storage, and Artifact Policy

## 1. Free Runner & GitHub Policy Compliance
- Bounded experiments only on GitHub-hosted Linux runners (`<= 6h` job limit; smoke tests targeted at `< 10 min`).
- **Strictly prohibited:** evading GitHub usage limits, using multiple accounts to bypass quotas, launching concurrent jobs solely to multiply free compute, running full `enwik9` on hosted runners, or storing sensitive material/tokens in public artifacts.
- Every smoke test records runner `lscpu`, `free -h`, `df -h`, OS/kernel, and job timeout.

## 2. Storage, Artifact, and Release Limits
Before uploading any checkpoint or benchmark artifact, workflows must verify:
- **Runner Free Disk:** Measured via `df -h` (standard `ubuntu-24.04` provides ~`14 GiB` free on `/` and `~70+ GiB` if `/mnt` is present — always measure rather than assume).
- **GitHub Actions Artifacts:** Max `10 GB` per single artifact (account/repo storage quotas apply); retention `1–90 days` (use short retention e.g. `7 days` for transient synthetic checkpoints).
- **GitHub Releases:** Max `2 GiB` per release asset (not used for multi-gigabyte checkpoints).
- **Git History:** Zero checkpoints, `enwik9`, `.cmix`, `archive9`, or binaries committed to Git.

## 3. Data & Competitor Isolation
- Unique experiment outputs/manifests are never auto-deleted before their SHA-256 hashes and provenance JSON are saved.
- Competitor compressors (`competitors/`) are isolated and must only be fed compatible canonical inputs through their own production pipelines — never NEIF-internal `coder_stream.bin` unless explicitly compatible.
