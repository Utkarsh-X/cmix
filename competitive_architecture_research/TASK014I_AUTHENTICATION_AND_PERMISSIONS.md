# TASK014I — Authentication and Permissions Audit

**Audit Date:** `2026-12-10`  
**Security Policy:** Zero tokens, secrets, passwords, private SSH keys, recovery codes, or 2FA secrets are printed, logged, or committed.

---

## 1. Current `gh` Authentication State
Inspected via `gh auth status` and `gh api user`:
- **Host:** `github.com` (HTTPS protocol, keyring storage)
- **Authenticated Account:** `Utkarsh-X` (`Utkarsh Chandra`, `type: User`)
- **Existing Org Membership:** `immunobindlabs`
- **Granted Token Scopes:** `gist`, `read:org`, `repo`, `workflow`

## 2. Capability Matrix

| Capability | Status | Evidence / Notes |
|---|---|---|
| Canonical repo read/write (`Utkarsh-X/cmix`) | **Available** | `repo` scope active |
| GitHub Actions workflow read/write/dispatch | **Available** | `workflow` scope active |
| GitHub Releases creation (`Utkarsh-X/*`) | **Available** | Covered by `repo` scope |
| Create repo under `Utkarsh-X` (`Utkarsh-X/cmix-benchmark-harness`) | **Available** | Covered by `repo` scope (requires owner preference choice) |
| Create / manage GitHub Organization (`cmix-bench-lab`) | **Blocked (Owner Action Required)** | `gh api` lacks `admin:org` scope; GitHub Org creation requires interactive owner setup in web UI |

## 3. Exact Owner Setup Instructions (2 Minutes, Zero Secrets Shared)

### Path A (Preferred — Dedicated Organization `cmix-bench-lab`)
1. While signed into GitHub as `Utkarsh-X`, open `https://github.com/organizations/plan` and create a **Free** organization named **`cmix-bench-lab`** (or an approved alternative: `neif-bench-lab`, `hutter-bench-lab`, `cmix-eval-lab`).
2. Inside `cmix-bench-lab`, create an empty public repository named **`cmix-benchmark-harness`** (no template needed; we will push the clean scaffold from `Utkarsh-X`).
3. *(Optional, only if you want another collaborator/runner account to have access)*: Provide **only** that account's public GitHub username or public email so you can send an organization/repository invitation for them to accept in GitHub.
4. *(Optional, for CLI org management later)*: Run `gh auth refresh -h github.com -s admin:org` interactively in your terminal.

### Path B (Simplest Alternative — Repo Under `Utkarsh-X`)
If you prefer to skip creating a separate organization, simply authorize creating **`Utkarsh-X/cmix-benchmark-harness`** directly under your main account (`Utkarsh-X`). Existing `repo` + `workflow` scopes already support this immediately.
