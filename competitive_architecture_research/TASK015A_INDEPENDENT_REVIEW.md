# TASK015A — Independent Review Report

## 1. Review Metadata
- **Reviewer:** Independent `research` subagent (`33e93872-f2a9-4e9c-9e81-c069b81f63f7`)
- **Audited Commit:** `2a75ba6adfe8f25a6ccdd5c72674cc9306244ae6` (`exp/task015a-prod-fw12`)
- **Overall Verdict:** **`PASS`** (zero blocking defects; 2 low/informational observations noted)

## 2. Checks Verified
1. **Repository & Patch Provenance:** Verified `prod_fastweights_range.patch` LF SHA-256 `1a48ae0189f993c99b3e4deb7464988f353d0cc596fba1a2e443fc22f934523b`, clean default `PROD_FWK=4`, and `master` / `research/neif2-task012-history` (R4) untouched.
2. **Byte Counts, Deltas, Percentages & Hashes:** Verified all 10 MB (`49001478032`) and 35 MB (`49006631902` + `48013478423` ref) outputs verbatim:
   - `prod_p2` (`FWK=4`): `5,777,700` B (`742836de...`, 3/3 cross-run match, `-1,017` B vs `prod_p0`)
   - `prod_p2_fw8` (`FWK=8`): `5,776,742` B (`3a512660...`, 2/2 deterministic, `-958` B vs `prod_p2`, `-1,975` B / `-0.03418%` vs `prod_p0`)
   - `prod_p2_fw12` (`FWK=12`): `5,776,631` B (`d88d2803...`, 2/2 deterministic, `-1,069` B vs `prod_p2`, `-2,086` B / `-0.03610%` vs `prod_p0`)
   - `FWK=8` captures `89.6%` (`958/1069`) of `FWK=12`'s gain over `prod_p2`.
3. **Telemetry & Transparency:** Verified `wall_seconds`, `VmRSS`, `RssShmem`, `VmSwap=0`, `time_v_majflt=0`, `sys_swap_delta=0`, `[BITL_TRACE]`, and transparent reporting of the `prod_p2` r2 `12,600s` wall-limit timeout (`exit_code: -15`, `aggregate` status `FAIL`).

## 3. Informational Observations (Non-Blocking)
1. `/usr/bin/time -v` reports `time_v_majflt=0` while sampled `/proc` `peak.majflt=1` (table header abbreviates `time_v_majflt` as `majflt`).
2. `aggregate_report.json` lists `prod_fastweights_range.patch` inside `patch_sha256s` for `prod_p2` because it was added unconditionally to the provenance dict, though the workflow only applies it to `prod_p2_fw8`/`prod_p2_fw12`.
