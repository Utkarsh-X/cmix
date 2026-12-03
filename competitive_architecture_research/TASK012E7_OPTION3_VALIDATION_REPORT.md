# TASK012E7 — Option 3 PPMd Validation Report

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK012E7` (Phase E + Final Synthesis)  
**Research Branch:** `research/neif2-task012-history`  
**Worktree:** `E:\compress-neif2-task012-history`  
**Overall Verdict:** **`PASS_WITH_QUALIFICATIONS`** *(Phases A, B, C, D, and E1 `PASS`; Phase E2 16 MB completed within all safety bounds with `dyn_wechsel = 0`, triggering the mandatory Section 6 / Section 10 stop condition.)*

---

## 1. Summary of Completed Phases

| Phase | Scope | Verdict | Key Evidence |
|---|---|---|---|
| **Phase A** | Close `TASK012E6R` | **`PASS`** | Gap matrix (`10` rows × `9` cols) & source manifest (`608` rows × `4` cols) validated; `RESEARCH_HISTORY_MANIFEST.md` reconciled (`8d9347d`). |
| **Phase B** | Option 3 Source Audit & Design | **`PASS`** | Audited `ppmd.{h,cpp}`, `ppmd_page.{h,cpp}`, `raum()`; independently reviewed by Research Agent (`844c233`). |
| **Phase C** | Isolated Option 3 Build & Isolation | **`PASS`** | Built `cmix_neural_r4` (`500,664 B`, `8187831d...`) in `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd-option3/`; `NEURAL_HARNESS` undef/`0` isolated (`a66b5c3`). |
| **Phase D** | Real `dyn_setze()` Growth Test | **`PASS`** | `test_ppmd_option3_resize.cpp` exercised `64 -> 128 -> 256 MiB` growth, `256 MiB` cap, `90,000`-page + cross-boundary integrity, and `64 MiB` overshoot floor (`a66b5c3`). |
| **Phase E1** | 10 MB Compatibility Check | **`PASS`** | Archive `1,199,838 B` (`a0f5486a...`), restored `10,000,000 B` (`5985c81c...`); `dyn_uhr=6,240,512`, `dyn_wechsel=0`, `0` swap. |
| **Phase E2** | 16 MB Boundary Validation (Run A) | **`STOP_TRIGGERED`** | `1,913,318 B` (`abdb288c...`), `dyn_uhr=9,953,536`, `fehlgriff=3,710,765`, **`dyn_wechsel=0`**; stopped per mandatory stop condition without Run B/C or >16 MB escalation. |

---

## 2. Phase E Telemetry Summary (`TASK012E7_RAW_RESULTS.csv`)

| Run | Mode | Exit | Output (B) | Output SHA-256 | Peak `VmRSS` (KiB) | `RssShmem` (KiB) | `VmSwap` / `SysSwap` | `majflt` | `dyn_uhr` | `fehlgriff` | `dyn_wechsel` | Wall (s) |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `E1_10MB_COMP` | `-c` | `0` | `1,199,838` | `a0f5486a07a146456341468a851c23b1d253012853d85a812fded8f13b32c453` | `5,677,044` | `65,544` | `0 / 0` | `0` | `6,240,512` | `704,695` | `0` | `3,588.26` |
| `E1_10MB_DEC` | `-d` | `0` | `10,000,000` | `5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97` | `5,677,428` | `65,544` | `0 / 0` | `0` | `6,240,512` | `704,695` | `0` | `4,237.93` |
| `E2_16MB_COMP1` | `-c` | `0` | `1,913,318` | `abdb288c05b2676384ff7abbdd2c50b130b007fb01b41069b9b853180899c7e1` | `5,696,440` | `65,544` | `0 / 0` | `0` | `9,953,536` | `3,710,765` | `0` | `5,633.98` |

*(Note: An earlier interrupted E1 attempt `r4_opt3_10mb_comp` was stopped by a host server restart and preserved untouched; `r4_opt3_10mb_comp_run2` ran in a fresh directory after a fresh preflight.)*

---

## 3. Root Cause of `dyn_wechsel = 0` at 16 MB (`enwik8_16mb.dat`)

In `ppmd_page.cpp:256-260` (`hilfs == 1`), growth from `64 MiB` to `128 MiB` requires `V.fehlgriff >= 40,962` **followed by** `DYN_HALTE = 8,388,608` continuous model bytes (`V.dyn_halt_bytes >= 8,388,608`, `lines 296-302`).
- At `10 MB` (`dyn_uhr = 6,240,512`), `ppm.page` disk allocation had only just reached `~64 MiB` (`67,026,944 B` near EOF).
- Because `V.fehlgriff >= 40,962` (`~160 MiB` of misses) occurs *after* `dyn_uhr > 1,564,928` (`9,953,536 - 8,388,608`), the `8,388,608`-byte `DYN_HALTE` hold timer had not yet completed when `enwik8_16mb.dat` ended at `dyn_uhr = 9,953,536`.
- Per Section 6 & Section 10, execution stopped cleanly after Run A without running Run B/C or escalating above 16 MB.

---

## 4. Explicit Answers to Section 10 Questions

1. **Was E6R completely closed?** Yes (`8d9347d`, CSVs re-validated, Research Agent `PASS`).
2. **Was Option 3 implemented without changing non-harness upstream behavior?** Yes (`NEURAL_HARNESS` undef/`0` verified).
3. **Did the actual dynamic PPMd resize operation execute?** **Yes in Phase D** (`test_ppmd_option3_resize.cpp` executed real `dyn_setze()` `64 -> 128 -> 256 -> 64 MiB`), **No in Phase E2 16 MB** (`dyn_wechsel = 0` because `DYN_HALTE` after `fehlgriff >= 40,962` extends past `9.95M` model bytes).
4. **Did it remain within the intended memory boundaries?** Yes: `65,544 KiB` `RssShmem` in E1/E2, `<= 256 MiB` enforced in Phase D, peak `VmRSS = 5,696,440 KiB` (`< 7,340,032 KiB`), `0` swap, `0` major faults.
5. **Was PPMd page content preserved?** Yes: `90,000` canonical pages + cross-boundary writes verified bit-identical in Phase D.
6. **Was coder-facing output unchanged by the resize?** Verified in Phase D at the `ppmd_page` layer (`xl_a` bit-exact) and in E1 at 10 MB (`1,199,838 B`); unverified end-to-end across a live `cmix_neural_r4` resize due to `dyn_wechsel = 0` at 16 MB.
7. **Did the 10 MB archive preserve exact R4 parity?** Yes (`1,199,838 B`, `a0f5486a...`).
8. **Did the 16 MB configuration actually cross the dynamic boundary?** It crossed `dyn_uhr = 8,388,608` (`9,953,536`) and `fehlgriff = 40,962` (`3,710,765`), but not `DYN_HALTE` *after* `fehlgriff >= 40,962`.
9. **Were the repeated archives byte-identical?** E1 matched R4 Option 2 byte-for-byte; E2 stopped after Run A per mandatory stop condition (`dyn_wechsel = 0`).
10. **Was independent decompression exact?** Yes for E1 10 MB (`10,000,000 B`, `5985c81c...`); E2 stopped before Run C.
11. **What resource costs did the new configuration introduce?** Zero extra RAM at 10–16 MB (`65,544 KiB` `RssShmem`); `184,934,400 B` (`176.4 MiB`) `ppm.page` disk allocation at 16 MB; `5,633.98 s` (`93.9 min`) encode at 16 MB.
12. **What remains unverified?** End-to-end `cmix_neural_r4` archive invariance across a live `dyn_setze()` resize (`64 -> 128 -> 256 MiB`) on a `~20–25 MB` stream (`~12.5–15.6M` model bytes).
13. **What is the next best experiment, and why?** Authorize a `~20–25 MB` `enwik8` Option 3 run (just beyond `T_0 + 8,388,608` model bytes) to close live `dyn_setze()` archive-invariance, **or** proceed with **Candidate A** (`tf1_gate` + `tf1_z3` `-c` prefix adapter audit, CPU-only, `~16+ MiB` RAM) followed by **Candidate B** (scaled `256–512 MiB` `SEMCACHE`), deferring **Candidate C** (full `-e` `enwik9` census/reorder on `>= 16 GiB` host) and **Candidate D** (GPU retraining).
