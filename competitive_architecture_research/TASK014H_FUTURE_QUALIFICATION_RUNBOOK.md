# TASK014H — Future Owner-Authorized Production Qualification Runbook

**Status:** Execution blueprint only — **do NOT execute until owner explicitly authorizes runner provisioning and spending ceiling.**

---

## 1. Pre-Execution & Clean Checkout Verification
1. Verify clean checkout of `Utkarsh-X/cmix` at the approved qualification branch/commit, keeping `master` and `neural_bitlstm_persist.patch` (R4) untouched.
2. Verify `prod_bitlstm_reset_policy.patch` LF-normalized SHA-256 equals `d17d15b3f58ed5a42f928064ea1bf612d6af19c29caa08af01bdc7ab9250995f`.
3. **Diagnostic Exclusion Gate:** Confirm `prod_screen_diag.patch` (`CMX_STOP_AT` and `[BITL_TRACE]`) is **NOT** applied and `-DCMX_STOP_AT` / `-DPROD_SCREEN_DIAG` are absent from compiler flags.

## 2. Reproducible Production Builds (`AUX_BUILD=0`)
Build independent release binaries for **P0** and **P2** (and **P1** only if separately authorized) using the official production pipeline (`build.sh`, `build_and_construct_comp.sh`, `prof_gen`, `prof_use`, LTO, official packer, embedded hints/article-order/weights):
- **P0 (Control):** `-DBITLSTM_PERIODIC_RESET=1 -DBITLSTM_RESET_ON_SLOT_SWITCH=0`
- **P2 (Candidate):** `-DBITLSTM_PERIODIC_RESET=0 -DBITLSTM_RESET_ON_SLOT_SWITCH=1`
- Record compiler version (`clang++ --version`), exact flags, PGO profile SHA-256 (separately generated per variant), and final `comp9` size + SHA-256 for both P0 and P2.

## 3. Canonical Input & Preprocessing Verification
- Download/stage canonical `enwik9` (`1,000,000,000` bytes) and verify SHA-256:
  `159b85351e5f76e60cbe32e04c677847a9ecba3adc79addab6f4c6c7aa3744bc`
- Execute full official preprocessing and record intermediate hashes (`derived_dict.bin`, `.main_reordered`, `.ready4cmix`, `coder_stream.bin`).

## 4. Full Encode Execution (Detached + Fail-Closed Telemetry)
For P0 and P2 in separate isolated run directories under `systemd-run` / `tmux`:
1. Start `1–5 s` telemetry logger capturing `VmRSS`, `VmHWM`, `VmSwap`, `RssAnon`, `RssShmem`, `/proc/vmstat` (`pswpin`, `pswpout`), and `df`.
2. Run: `./comp9 -e enwik9 archive9`
3. Enforce fail-closed abort on sustained `VmSwap > 0` / swap-in/out or `< 10 GiB` free disk. Do **not** blindly restart an interrupted encode in the same directory.
4. Record `archive9` byte size, SHA-256, start/end timestamps, wall-clock duration, and peak resource metrics.

## 5. Full Archive Decode & Exact Reconstruction
For each generated `archive9` (in a clean verification directory):
1. Run the packaged self-extracting decoder: `./archive9`
2. Record decoder wall-clock duration and peak resource telemetry.
3. Verify reconstructed output exists, has size `1,000,000,000` bytes, and matches SHA-256 `159b85351e5f76e60cbe32e04c677847a9ecba3adc79addab6f4c6c7aa3744bc`.

## 6. Combined Hutter Prize Metric & Independent Review
- Compute combined package metric (`comp9_bytes + archive9_bytes`, and verify against Hutter Prize packaging rules) for both P0 and P2.
- Compare P2 vs P0 on `archive9_bytes`, `comp9_bytes`, combined total, runtime, and peak memory.
- Appoint an independent reviewer to audit raw logs, binary hashes, `archive9` hashes, decoded `enwik9` hash, and telemetry before promoting P2 or retaining P0.
