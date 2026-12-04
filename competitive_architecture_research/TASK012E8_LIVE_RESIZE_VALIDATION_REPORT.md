# TASK012E8 — Live Resize Validation Report

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK012E8` (Phases C & D)  
**Research Branch:** `research/neif2-task012-history`  
**Worktree:** `E:\compress-neif2-task012-history`  
**Verdict:** **`BLOCKED`** *(Authorized `<= 17,000,000`-byte ceiling is mathematically insufficient to complete `DYN_HALTE = 8,388,608` after `fehlgriff >= 40,962`, as proven by exact diagnostic telemetry at 16 MB.)*

---

## 1. Exact Diagnostic Measurements on `enwik8_16mb.dat` (`r4_opt3_16mb_diag`)

- **Diagnostic Binary:** `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd-option3-diag/cmix_neural_r4` (`501,816` B, SHA-256 `1652b63e257922512a85bc70b0c909f48727633289d6351e4b4935128830d7e4`), built from `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd-option3/` + `ppmd_option3_diag_trace.patch` (`5,552` B).
- **Output Parity:** `1,913,318` B (`abdb288c05b2676384ff7abbdd2c50b130b007fb01b41069b9b853180899c7e1`) — **bit-identical** to `r4_opt3_16mb_1.cmix`, confirming zero coder/model impact.
- **Exact `CMIX_PPMD_PAGE_TRACE=1` Events (`stderr.txt`):**
  1. `start rahmen=16384 puf_bytes=67108864 hilfs=1 klemme_kib=6815744`
  2. `eligible dyn_uhr=3081472 fehlgriff=40962 fremd_kib=5574320 frei_kib=163848 ber_kib=163848 rahmen=16384 zw=32768 dyn_halt_bytes=0`
  3. **Resets:** `0` (`dyn_halt_bytes` accumulated monotonically).
  4. `schluss dyn_uhr=9953536 dyn_halt_bytes=6872320 dyn_rest=84 fehlgriff=3710765 dyn_wechsel=0 dyn_wachs=0 dyn_schrumpf=0 dyn_pendel=0 max_frames=16384 min_frames=16384 umzug_b=0`
- **Resource & Safety Telemetry:** `rc = 0`, `aborted_reason = null`, `samples = 15,326`, wall `8,657.12 s` (`user 7,877.08 s`, `sys 112.38 s`), `peak_vmrss_kb = 5,696,376 KiB`, `RssShmem = 65,544 KiB`, `max_vmswap_kb = 0`, `max_sysswap_kb = 0`, `max_majflt = 0`, `max_ppm_page_alloc_b = 184,938,496 B`.

---

## 2. Why `<= 17,000,000` Bytes Cannot Trigger `dyn_setze()` (Exact Math)

- Exact arithmetic check: `3,081,472 - 256 + 6,872,320 = 9,953,536` (`0` resets).
- Remaining hold-time required at 16 MB EOF:
  `8,388,608 - 6,872,320 = 1,516,288` model bytes (`1,516,288 / 0.6221 ≈ 2,437,370` raw bytes).
- Required total `dyn_uhr` for the first `64 -> 128 MiB` `dyn_setze()` call: **`11,469,824` model bytes** (`~18,437,000` raw bytes, or **`19,000,000` bytes / `19 MB`** with margin).
- At the `TASK012E8` maximum authorized ceiling of `17,000,000` bytes (`~10,576,000` model bytes), `dyn_halt_bytes` would reach only `~7,494,500` (`~894,000` model bytes short of `8,388,608`).

Per Section 4 (`<= 17,000,000` bytes cap) and Section 11 mandatory stop conditions, execution stopped cleanly without creating a futile `17 MB` run or exceeding `17,000,000` bytes.
