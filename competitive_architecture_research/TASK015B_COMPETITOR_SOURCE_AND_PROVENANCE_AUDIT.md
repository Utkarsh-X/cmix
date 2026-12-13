# TASK015B — Competitor Source and Provenance Audit

## 1. Status Summary
- **Primary Competitor (`cmix-neif-brainfreeze v1.0`):** **`SOURCE VERIFIED`** (public GPL-3.0 GitHub repo, release assets, embedded weights, and training/export scripts all verified).
- **Fallback Comparator (`Sejder/fx2-cmix-T2`):** **`SOURCE VERIFIED`** (public GitHub repo pinned at `c604748eddc999f3d733e14050e6b9c0a702de98`).
- **Build / Screen / Full Qualification:** Not executed in `TASK015B` (audit and feasibility only).

## 2. Official Leaderboard Context (Verified `2026-12-13`)
- **Prior Official Baseline (`cmix-neif-2.0`, Marcus Wölk):** `comp9` `4,042,564` B + `archive9` `89,346,392` B = **`93,388,956` B** (`35d1957a5074db802fc134126afc77b76d931761`).
- **Current Leading Published Hutter Submission (`cmix-neif-brainfreeze v1.0`, Riley Leff):**
  - Published as a **GitHub release / Hutter Prize submission (`2026-12-08`)** reporting **HPJA commit `2820606` (`GCP c2d-highcpu-8`, 1 physical core, `GB5 = 1292`)** verification:
    - `comp9`: `3,511,503` B (`sha256: 8f131584ada52e09e65375004ac5f8b14ffc25232ece9054e61ab8ffef2e1131`)
    - `archive9`: `88,866,386` B (`sha256: 93074c96f6515808d5fc5785f39c6276449576ebff34fe558a6af0b604d823d0`)
    - `comp9.args`: `0` B (`sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`)
    - **Total `S`:** **`92,377,889` B** (`-1,011,067` B / `-1.08%` vs `cmix-neif-2.0`).
  - *Note on Official Acceptance Status:* Distinguish **author-published release / HPJA-verified submission** from formal **Hutter Prize / LTCB leaderboard listing updates** (which update asynchronously; independent re-verification on `enwik9` has not been performed by our project).
- **Non-Eligible Reference (`Ex-Girlfriend 2.0`):** `~24.29 GiB` peak RSS and `~94.6h` encode (exceeds official `10 GiB` Hutter limit).

## 3. Pinned Brainfreeze Source & Asset Provenance
- **Repository:** `https://github.com/RileyLeff/cmix-neif-brainfreeze` (`GPL-3.0`, default branch `main`)
- **Pinned HEAD Commit (read-only clone in WSL `/root/brainfreeze-src`):** `d4a1b800d38d66d0ed4509bd6e55ef8bd1553345` (`Record verified HPJA cold-cache decompression PASS (52.28 h, bit-exact)`)
- **Fork Base:** `35d1957` (`cmix-neif-2.0` — exact match with our pinned upstream commit)
- **Release Tag:** `v1.0` (`2026-12-08T18:03:59Z`)
- **HPJA Source Package (`comp9.tar.gz`):** `6,768,044` B (`sha256: ca3bf0b9ba2ea4dce0fb997690e6cfc2cc4b4880e9f51cde8004cdb00424300a`)
- **Weights Asset (verified directly in repo):** `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` (`3,223,848` B, `sha256: 06e64067bbbf113f0c4b547074ed54b9373f228bb62f6a73b603cbeac83a5508`)
- **External Training/Teacher Assets:** `https://huggingface.co/rileyleff/cmix-neif-brainfreeze` (100M BF16 Mega-Teacher + checkpoints)

## 4. Reproducibility Assessment
All source files, build scripts (`build.sh`, `build_and_construct_comp.sh`, `makefile`), weights (`3,223,848` B), `train/` scripts, `TRAINING.md`, and `v1.0` release binaries with SHA-256 digests are **publicly available**.

## 5. Fallback Comparator (`FX2-CMIX-T2`)
- **Repository:** `https://github.com/Sejder/fx2-cmix-T2`
- **Pinned HEAD Commit:** `c604748eddc999f3d733e14050e6b9c0a702de98` (`pushed_at: 2026-11-28T20:31:36Z`)
- **Note:** Prepared as fallback comparator; not needed for source acquisition since Brainfreeze v1.0 is fully public.
