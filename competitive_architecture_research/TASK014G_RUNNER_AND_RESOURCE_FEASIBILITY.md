# TASK014G — Runner and Resource Feasibility Report

**Status:** **`BLOCKED — INFRASTRUCTURE NOT AVAILABLE`**  
**Branch:** `exp/task014g-full-enwik9-qualification` (branched from `research/neif2-task012-history` at `5139b7f18c090e620987d93fb8e70025d02ccf7f`)

---

## 1. Phase 0 Authorization & Scope Confirmed
- Production architecture: full official NEIF `comp9` (`AUX_BUILD=0`), preserving `prod_bitlstm_reset_policy.patch` (LF SHA-256 `d17d15b3f58ed5a42f928064ea1bf612d6af19c29caa08af01bdc7ab9250995f`) and excluding `prod_screen_diag.patch` (`CMX_STOP_AT` / `[BITL_TRACE]`) from final release builds.
- R4 baseline (`neural_bitlstm_persist.patch`) remains untouched (`git diff 27f76fd..HEAD -- competitive_architecture_research/neural_bitlstm_persist.patch` is empty).
- Primary comparison: **P0** (`1,0`) vs **P2** (`0,1`), with **P1** (`0,0`) optional only if compute/budget permits.

---

## 2. Available Compute & Runner Inventory (Verified)

| Environment | Check Command / Evidence | CPU / RAM | Timeout / Stability | Free Disk | Verdict |
|---|---|---|---|---|---|
| **GitHub Actions Self-Hosted Runners** | `gh api repos/Utkarsh-X/cmix/actions/runners` -> `{"total_count":0,"runners":[]}` | None registered | N/A | N/A | **Unavailable** |
| **GitHub Actions Hosted (`ubuntu-24.04`)** | Standard hosted runner spec (used in `TASK014F`) | `4 vCPU`, `16 GiB` RAM | **Hard 6-hour (`360m`) job limit** | ~14–28 GiB SSD | **Disqualified** (cannot run ~43–50h full encode or decode) |
| **Local Windows 11 Host** | `systeminfo` / `Get-PSDrive` | `15,674 MB` (~`15.3 GiB`) physical RAM (`4,222 MB` available) | Interactive desktop OS | `C:` `10.45 GiB`, `D:` `15.04 GiB`, `E:` `35.36 GiB` | **Disqualified** (<32 GiB RAM, non-Linux `comp9` target) |
| **Local WSL (`Ubuntu-24.04`)** | `wsl -d Ubuntu-24.04 -e bash -c "free -h; df -h /root; lscpu"` | `16` vCPUs (Ryzen 7 250), **`9.7 GiB` RAM**, `3.0 GiB` swap | Tied to Windows host | `/dev/sdd` `943 GiB` free | **Disqualified** (`9.7 GiB` RAM < `9.75 GiB` 35 MB `comp9` RSS; would swap/OOM) |
| **Local WSL (`docker-desktop` default)** | `wsl -e bash` failed: `G:\Docker\wsl\DockerDesktopWSL\main\ext4.vhdx` `ERROR_PATH_NOT_FOUND` | N/A | Broken disk mount | N/A | **Unavailable** |
| **Cloud CLI / Remote SSH Hosts** | `aws`/`gcloud`/`az` all `NOT_FOUND`; no `~/.ssh/config` | None configured | N/A | N/A | **Unavailable** (no authorized cloud infrastructure) |

---

## 3. Measured Disk Usage & Workspace Sizing (from `TASK014F` `prep_provenance.json`)

Measured canonical `enwik9` preprocessing artifacts from `TASK014F`:
- `enwik9`: `1,000,000,000` B (~`0.93 GiB`)
- `.main_reordered`: `902,352,404` B (~`0.84 GiB`)
- `.ready4cmix`: `797,096,359` B (~`0.74 GiB`)
- `coder_stream.bin`: `501,062,281` B (~`0.47 GiB`)
- `derived_dict.bin`: `520,804` B (~`0.50 MiB`)
- **Subtotal (per active preprocessing workspace):** ~`3.20 GB` (~`2.98 GiB`)

Additional storage required per qualified variant (`P0`, `P2`, optional `P1`):
- Source + PGO `prof_gen` / `prof_use` + `build.sh` / `build_and_construct_comp.sh` intermediates & `comp9` binary (~`4 MB` final): ~`1.5–2.5 GiB`
- Packaged `archive9` (~`115–120 MB` expected; `official/archive9` reference is `89,346,392` B) + logs/telemetry/raw checkpoints: ~`0.5–1.0 GiB`
- Reconstructed `enwik9` output during `./archive9` verification (plus intermediate decompression streams): ~`3.0 GiB`
- **Recommended durable SSD workspace:** **>= 40–60 GiB free** on persistent NVMe/SSD so `enwik9`, builds, intermediates, both `archive9` outputs, decompressed outputs, raw logs, and backups coexist without cleanup pressure.

---

## 4. Runtime, Decode & Cost Estimates

- **Observed `TASK014F` Baseline (35 MB of `501,062,281`-byte `coder_stream.bin`):**
  - Peak `VmRSS`: `10,224,152`–`10,226,720 KiB` (~`9.75 GiB`), `RssShmem`: `2,949,692 KiB` (~`2.81 GiB`), `VmSwap`: `0`, `time_v_majflt`: `0`.
  - Wall time at 35 MB (`6.99%` of `coder_stream.bin`): `10,730`–`12,520 s` (`~3.0–3.5 hours`) on GitHub Actions `ubuntu-24.04`.
  - `prep_enwik9` wall time: `369–435 s` (`~6–7 min`), `VmRSS`: `4,558,060 KiB` (~`4.35 GiB`).
- **Full `enwik9` Encode Estimate (per variant):**
  - Linear scaling (`14.32x`) gives **~43–50 hours** per full `comp9 -e enwik9 archive9` run on comparable single-thread performance (estimate only; actual multi-slot/PPMd runtime may differ).
- **Full `archive9` Decode Estimate (per variant):**
  - Do **not** assume encode and decode are identical, though arithmetic/neural `comp9` symmetry places full neural decoding in the **same ~35–55 hour order of magnitude**, plus `split4Decomp` / `reconstruct` overhead.
- **Total Wall-Time & Compute Budget:**
  - **P0 + P2 (primary):** ~2 × (`~43–50h` encode + `~35–55h` decode) + PGO/builds (`~2–4h`) ≈ **~160–215 compute-hours** (~`6.7–9.0 days` sequentially on 1 VM, or ~`3.5–4.5 days` wall-clock on 2 parallel VMs).
  - **With optional P1:** +50% -> **~240–320 compute-hours** (~`10–13.5 days` sequential, or ~`3.5–4.5 days` across 3 parallel VMs).
  - **Estimated Cloud Cost (if provisioned on-demand):** At typical `32 GiB RAM` dedicated/compute-optimized Linux VM pricing (~`$0.15–$0.35/hr` depending on provider/vCPU count), **P0 + P2** is roughly **`$25–$75`** (or **`$35–$115`** with P1), plus `60–100 GiB` SSD storage (~`$5–$10`). No paid infrastructure was provisioned pending explicit owner authorization.

---

## 5. Long-Lived Execution & Monitoring Design (For Authorized Runner)
Once an authorized `>= 32 GiB RAM`, persistent-SSD Linux runner (self-hosted GitHub Actions runner or dedicated cloud VM) is provisioned:
1. **Detached execution:** Run each build/encode/decode under `systemd-run --scope` or `setsid` inside `tmux` with redirected stdout/stderr and `sync`/line-buffered telemetry so SSH disconnects do not kill `comp9` or `archive9`.
2. **Fail-closed telemetry:** Poll `/proc/<pid>/status` (`VmRSS`, `VmHWM`, `VmSwap`, `RssAnon`, `RssShmem`), `/proc/vmstat` (`pswpin`, `pswpout`), and `df` at `1–5 s` intervals, writing append-only CSV/JSON logs to persistent SSD.
3. **No blind restart:** Arithmetic/neural state is stream-dependent; if a run is interrupted, preserve partial outputs/logs and diagnose before deciding whether to restart cleanly in a fresh directory.

---

## 6. Gate Decision
Because:
1. Zero self-hosted runners exist on `Utkarsh-X/cmix`,
2. GitHub Actions hosted runners enforce a 6-hour timeout vs ~43–50h per full encode,
3. Local Windows (`15.3 GiB` RAM) and WSL `Ubuntu-24.04` (`9.7 GiB` RAM) cannot fit `comp9`'s `>= 9.75 GiB` RSS without swapping/OOM, and
4. No paid cloud infrastructure is authorized,

**TASK014G stops at Phase 0/1 with `BLOCKED — INFRASTRUCTURE NOT AVAILABLE`.**
