# TASK012E9 — Live Resize Report (`enwik8_19mb.dat`)

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK012E9` (Phases C & D)  
**Research Branch:** `research/neif2-task012-history`  
**Worktree:** `E:\compress-neif2-task012-history`  
**Verdict:** **`PASS`** *(First live `64 -> 128 MiB` `dyn_setze()` resize observed inside complete CMIX compression and decompression, within all memory and swap safety limits.)*

---

## 1. Live Resize Events (`CMIX_PPMD_PAGE_TRACE=1`)

All three Option 3 diagnostic runs on `/root/benchmark/enwik8_19mb.dat` (`19,000,000` B, SHA-256 `04a89cc497fadef087616893d4d7f496cb143e60acf24ba4341527b3812b0998`) executed the **exact same deterministic `64 -> 128 MiB` `dyn_setze()` transition**:

- **`start`:** `rahmen=16384 puf_bytes=67108864 hilfs=1 klemme_kib=6815744` (`64 MiB`)
- **`eligible`:** `dyn_uhr=3081984 fehlgriff=40967` (`fremd_kib=5574000` Run A, `5574424` Run B, `5575836` Run D; `frei_kib=163868`, `ber_kib=163868`, `rahmen=16384`, `zw=32768`, `dyn_halt_bytes=0`)
- **`resets`:** `0` across all three runs.
- **`dyn_setze` (`idx=1`):**
  - `prev_frames=16384` (`64 MiB`) -> `neu_frames=32768` (`128 MiB`)
  - `dyn_uhr=11470336`, `halt_b=8388608`, `fehlgriff=5662310`
  - `fremd_kib=5635756` (Run A) / `5636784` (Run B) / `5637212` (Run D)
  - `rueckschreibung=4579018`, `umzug_b=56115200` (`53.52 MiB` dirty writeback)
- **`schluss`:** `dyn_uhr=11796992 dyn_halt_bytes=326656 dyn_rest=93 fehlgriff=5826006 dyn_wechsel=1 dyn_wachs=1 dyn_schrumpf=0 dyn_pendel=0 max_frames=32768 min_frames=16384 umzug_b=56115200`

---

## 2. Memory & Resource Telemetry (`TASK012E9_RAW_RESULTS.csv`)

| Run | Variant / Mode | Exit | Peak `VmRSS` (KiB) | Peak `RssShmem` (KiB) | `VmSwap` / `SysSwap` | `majflt` | `ppm.page` Alloc (B) | Wall (s) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **Run A** (`comp1`) | `opt3_diag` (`-c`) | `0` | `5,767,736` | `131,072` (`128 MiB`) | `0 / 0` | `0` | `217,804,800` | `7,388.51` |
| **Run B** (`comp2`) | `opt3_diag` (`-c`) | `0` | `5,768,740` | `131,072` (`128 MiB`) | `0 / 0` | `0` | `217,817,088` | `7,963.41` |
| **Run C** (`ctrl`) | `opt2` (`-c`) | `0` | `5,702,856` | `65,544` (`64 MiB`) | `0 / 0` | `0` | `218,509,312` | `7,137.84` |
| **Run D** (`dec`) | `opt3_diag` (`-d`) | `0` | `5,769,296` | `131,072` (`128 MiB`) | `0 / 0` | `0` | `217,829,376` | `8,571.05` |

- `RssShmem` rose cleanly from `65,544 KiB` (`64 MiB`) to `131,072 KiB` (`128 MiB`), strictly within the `270,000 KiB` monitor boundary (`256 MiB` Option 3 ceiling).
- Peak `VmRSS` (`5,769,296 KiB` = `5.502 GiB`) remained `~1.50 GiB` below the `7,340,032 KiB` abort gate, with `0` swap, `0` `pswpin/pswpout`, and `0` major page faults.

---

## 3. Interpretation Boundaries (Section 7)

- **Established:** First live `64 -> 128 MiB` (`16,384 -> 32,768` frames) `dyn_setze()` resize inside complete CMIX compression and decompression.
- **Not claimed from this run:** End-to-end `128 -> 256 MiB` transition inside full CMIX (covered at the paging layer by `TASK012E7` Phase D `test_ppmd_option3_resize.cpp`), nor `enwik9` readiness.
