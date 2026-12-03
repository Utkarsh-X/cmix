# TASK012E7 — Option 3 Dynamic Resize Test Report

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK012E7` (Phase D)  
**Test Source:** [test_ppmd_option3_resize.cpp](file:///E:/compress-neif2-task012-history/competitive_architecture_research/scripts/neif2/test_ppmd_option3_resize.cpp)  
**Verdict:** **`PASS`**

---

## 1. Test Design & Production Code Coverage

`test_ppmd_option3_resize.cpp` links directly against `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd-option3/src/models/ppmd_page.cpp` (compiled with `-O2 -Wall -std=c++17 -DNEURAL_HARNESS=1`, `0` warnings) and drives the **real production** `ppmd_page::start()`, `xl_w()`, `xl_a()`, `dyn_tick()` -> `dyn_pruefe()` -> `dyn_setze()` -> `rez_setze()` -> `zonen_rechne()`, and `schluss()` under `hilfs = 1`.

**Limitation:** The test uses a synthetic `512 MiB` canonical heap and injects `V.dyn_vorab_kib = 6,500,000 KiB` to simulate external RSS pressure for the overshoot floor test, rather than running the full `ppmd_Model` probability loop. Full-model compatibility and real workload triggers are validated in Phase E.

---

## 2. Measured Observations (`CMIX_PPMD_PAGE_TRACE=1`)

1. **Initialization (`64 MiB`):** `start rahmen=16384 puf_bytes=67108864 hilfs=1 klemme_kib=6815744` (`INIT_OK`).
2. **Miss Accumulation & Dirty Eviction:** Touched `42,000` canonical 4 KiB pages (`> 40,962` required) + cross-page boundary writes (`offset 4092`), yielding `fehlgriff = 42,000` and `rueckschreibung = 25,616` dirty writebacks before resize.
3. **First Growth (`64 -> 128 MiB`):** After `DYN_HALTE = 8,388,608` `dyn_tick()` calls:
   - `[PPMD_TRACE] dyn_setze idx=1 neu_frames=32768 neu_mib=128 dyn_uhr=8388608 fehlgriff=42000 rueckschreibung=42000 umzug_b=67108864`
4. **Second Growth (`128 -> 256 MiB`) & Cap Enforcement:** Touched `90,000` pages total and ran two `DYN_HALTE` cycles:
   - `[PPMD_TRACE] dyn_setze idx=2 neu_frames=65536 neu_mib=256 dyn_uhr=16777728 fehlgriff=90000 rueckschreibung=90000 umzug_b=201326592`
   - Second `DYN_HALTE` cycle stayed strictly at `rahmen = 65536` (`CAP_256MIB_ENFORCED`).
5. **Page Content & Cross-Boundary Integrity:** All `90,000` pages and cross-page boundary writes read back **bit-for-bit identically** via `ppmd_page::xl_a()` after both resizes (`INTEGRITY_OK`).
6. **Overshoot Edge-Case Floor (`64 MiB`):** Injected `V.dyn_vorab_kib = 6,500,000 KiB` (`> 6.1875 GiB`):
   - `[PPMD_TRACE] dyn_setze idx=3 neu_frames=16384 neu_mib=64 dyn_uhr=25167616 fehlgriff=180000 rueckschreibung=90000 umzug_b=201326592`
   - Shrunk cleanly to `n_min = 64 MiB` (`16,384` frames) with `dyn_pendel = 0` (`OVERSHOOT_FLOOR_OK`).
