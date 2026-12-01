# TASK012E5 — PPMD FIXED 64 MIB CLAMP IMPLEMENTATION AND R4 10 MB NEUTRALITY VALIDATION

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK012E5` — Option 2 Fixed 64 MiB PPMd Pool Implementation & `10 MB` `R4` Neutrality Validation  
**Isolated Workspace (WSL):** `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64/`  
**Validation Directory (WSL):** `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/`  
**Mirror Directory (Windows):** `E:\compress\competitive_architecture_research\`  
**Final Verdict:** **`INCONCLUSIVE — INSUFFICIENT TELEMETRY OR EVIDENCE`** *(Run A aborted at `t = 952.64 s` on system-wide `SysSwapUsed = 268 KiB` with `cmix` `VmSwap = 0 KiB`; per Section 10 no-auto-retry rule, Runs B and C were not executed.)*

---

## 1. Workspace Isolation and Immutable-Reference Verification

Destination `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64/` and `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/` were verified non-existent prior to cloning from `/root/cmix-neif-2.0-neural-stage3-alpha05/` (`diff -rq` confirmed zero source divergence after clone). All immutable references remained untouched before and after execution:

| Reference | Path | Size (B) | SHA-256 / Git State |
|---|---|---:|---|
| Pinned Upstream Source | `/root/cmix-neif-2.0-src/` | — | Commit `35d1957a5074db802fc134126afc77b76d931761`, tree `0084a8876b81e7eac41903337dbb8b4762f0e6c7`, `git status -s = ""` |
| Original `R4` Binary | `/root/cmix-neif-2.0-neural-stage3-alpha05/cmix_neural_r4` | `499,896` | `450293fa105bd592a455630730173eb564c8839e3b7c7a839d51e3e13866880d` |
| `10 MB` Fixture | `/root/benchmark/enwik8_10mb.dat` | `10,000,000` | `5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97` |
| Shared Dictionary | `/root/cmix-neif-2.0-src/dictionary/english.dic` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| Frozen TF1 Weights | `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |

---

## 2. Exact Source Diff (`ppmd_fixed64.patch`) and Rationale

Only the two approved files (`src/models/ppmd.cpp` and `src/models/ppmd_page.cpp`) were modified:

1. **`src/models/ppmd.cpp` (`StartSubAllocator`, lines `167–173`):** Changed startup pool size `puf` from `1024 * 1024 * 1024` B (`1,024` MiB) to `64 * 1024 * 1024` B (`64` MiB) strictly under `#if defined(NEURAL_HARNESS) && NEURAL_HARNESS`.
2. **`src/models/ppmd_page.cpp` (`dyn_pruefe`, lines `261–265`):** Changed `max_kib` from `4096 << 10` (`4,194,304` KiB) to `64 << 10` (`65,536` KiB) strictly under `#if defined(NEURAL_HARNESS) && NEURAL_HARNESS`.

```diff
--- a/src/models/ppmd.cpp
+++ b/src/models/ppmd.cpp
@@ -164,8 +164,13 @@
   qword t = SASize << 20U;
 
   {
+#if defined(NEURAL_HARNESS) && NEURAL_HARNESS
+    const unsigned long long puf =
+      (unsigned long long)(64) * 1024ULL * 1024ULL;
+#else
     const unsigned long long puf =
       (unsigned long long)(1024) * 1024ULL * 1024ULL;
+#endif
     const int rc = ppmd_page::start(t, puf, "ppm.page");
--- a/src/models/ppmd_page.cpp
+++ b/src/models/ppmd_page.cpp
@@ -258,7 +258,11 @@
     const unsigned long long ber_kib = (V.fehlgriff * SEITE) >> 10;
     if (frei_kib > ber_kib) frei_kib = ber_kib;
   }
+#if defined(NEURAL_HARNESS) && NEURAL_HARNESS
+  const unsigned long long max_kib = (unsigned long long)64 << 10;
+#else
   const unsigned long long max_kib = (unsigned long long)4096 << 10;
+#endif
   const unsigned long long min_kib =
       DYN_MIN_MIB << 10;
```

**Source-Level Verification of `dyn_setze()` Invariance (`src/models/ppmd_page.cpp:283-317`):**
- `V.rahmen` initializes at `N = (64 * 1024 * 1024) / 4096 = 16,384` frames.
- `n_min = min_kib >> 2 = (64 << 10) >> 2 = 16,384` frames (`DYN_MIN_MIB = 64ULL` in `ppmd_page.h:32`).
- `obergrenze = max_kib >> 2 = (64 << 10) >> 2 = 16,384` frames.
- In `dyn_pruefe()`, `z = (min(n_raum, obergrenze) / stage) * stage` is clamped below by `if (z < n_min) z = n_min;`, forcing `z == 16,384 == V.rahmen` whenever shrinking would otherwise trigger; and `zw` is clamped above by `if (zw > obergrenze) zw = obergrenze;` (`zw <= 16,384`), making the growth condition `zw >= V.rahmen + stage` (`16,384 + stage > 16,384`) permanently false. Thus `N_ziel == V.rahmen` unconditionally, so line `315` (`if (N_ziel == V.rahmen) return;`) always returns before `dyn_setze()`.

---

## 3. Harness and Non-Harness Compile-Time Behavior

Preprocessed output (`clang++-18 -E -P`) of `src/models/ppmd.cpp` (which `#include "ppmd_page.cpp"` at line `33`) confirmed:
- With `NEURAL_HARNESS` undefined or `-DNEURAL_HARNESS=0`: **`0` diff lines** against `/root/cmix-neif-2.0-neural-stage3-alpha05/` (`puf = 1024 MiB`, `max_kib = 4096 MiB`).
- With `-DNEURAL_HARNESS=1` (`R4` harness build): **`2` changed lines** (`puf = 64 MiB`, `max_kib = 64 MiB`).

---

## 4. Build Command, Flags, Binary Size, and Hash

- **Build Command:** `make clean && make CC=clang++-18 CFLAGS_DEFINES='-DSEED=923 -DUPDATE_LIMIT=3000' -j16 cmix_neural_r4`
- **Verified `ppmd.cpp` Flags (`build_r4_ppmd64.log`):** `-DSEED=923 -DUPDATE_LIMIT=3000 -DNDEBUG ... -flto -DAUX_BUILD=1 -DNEURAL_HARNESS=1 -DNEURAL_TF1_ONLY=1 -DNEURAL_FASTWEIGHTS=1 -DNEURAL_BITLSTM=1 -DNEURAL_BITLSTM_ALPHA_HALF=1`
- **Warnings / Errors:** `0` errors; `78` pre-existing warnings (`0` new warnings).
- **Resulting Binary:** `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64/cmix_neural_r4`
  - Size: `499,896` bytes (`text = 495,235`, `data = 1,712`, `bss = 144,471,664`)
  - SHA-256: `4d11f5b6914e435d1a7ab3a83cc8d0637ec84ccdd55f4ce57e170dc0049a2e1f`

---

## 5. Preflight Measurements

- **Disk Space (`df -h /root`):** `1007G` total, `12G` used, `944G` available (`2%`).
- **Memory Before Run A (`free -m`):** `MemAvailable = 9,208 MiB` (`>= 7,500 MiB`), `SwapUsed = 0 MiB` (`3,072 MiB` total).
- **Concurrency Check:** `NO_CONCURRENT_PROCESSES` (`pgrep` clean).

---

## 6. Compression Run A and Run B Measurements

- **Run A (`r4_ppmd64_10mb_comp1`, `CMIX_NEURAL_VOCAB=208`):**
  - Started `2026-11-29 22:55:41 UTC`; aborted cleanly by monitor at **`t = 952.64 s`** (`1,554` samples) due to **`Swap detected: sys=268 proc=0`**.
  - `r4_ppmd64_10mb_1.cmix` remained `0` B (`r4_ppmd64_10mb_1.cmix.cmix.temp` reached `6,240,586` B, matching the exact post-WRT/IP stream size).
  - Observed up to abort: `max VmRSS_kB = 5,574,440` KiB (`5.316 GiB`), `max majflt_live = 0`, `max VmSwap_kB = 0` (`cmix` process itself never swapped), `min SysMemAvail_kB = 3,657,180` KiB (`3.49 GiB` available on host).
- **Run B (`r4_ppmd64_10mb_comp2`):** **Not executed** (stopped immediately on Run A safety-gate abort per Section 10 no-auto-retry rule).

---

## 7. Decompression Measurements

- **Run C (`r4_ppmd64_10mb_dec`):** **Not executed** (stopped after Run A abort).

---

## 8. Archive and Restored-File Hashes

- No completed `.cmix` archive or restored `.dat` file was produced because Run A aborted at `t = 952.64 s`. Neutrality against `1,199,838` B (`a0f5486a07a146456341468a851c23b1d253012853d85a812fded8f13b32c453`) remains unverified.

---

## 9. PPMd Allocation and `ppm.page` Telemetry (Run A, `0.00 s – 952.64 s`)

- **Startup Allocation Proof:** `RssShmem_kB` jumped directly from `0` KiB (`t = 0.62 s`) to **`65,544` KiB** (`t = 0.82 s`, `64 MiB + 8 KiB` `SPIEGEL`), bypassing the old `1,048,584` KiB (`1,024` MiB) startup spike completely.
- **Steady State & Ceiling Proof:** Across all `1,554` samples (`0.82 s` to `952.64 s`), `RssShmem_kB` remained locked at **`65,544` KiB** (`max RssShmem_kB = 65,544` KiB), with zero dynamic pool resize.
- **`ppm.page`:** Logical sparse size = `14,680,064,000` B; `max ppm_page_disk_B = 0` B up to `t = 952.64 s`.

---

## 10. Resource-Safety Analysis

- `cmix_neural_r4` (`VmRSS = 5,574,440` KiB, `VmSwap = 0` KiB, `majflt = 0`) did not breach the `7.00` GiB RSS limit or `majflt > 5` limit and did not swap itself.
- However, system-wide `/proc/meminfo` (`SwapTotal - SwapFree`) ticked from `0` KiB to `268` KiB at `t = 952.64 s` while `SysMemAvail_kB` was `3,859,476` KiB, triggering the zero-swap hard-stop rule cleanly. Post-abort `free -m` showed `available = 9,320 MiB`, `Swap used = 0 MiB` (`3,071 MiB` free), and `NO_CONCURRENT_PROCESSES`.

---

## 11. Deviations, Warnings, and Failures

- **Deviation / Failure:** Run A aborted at `t = 952.64 s` due to external/system-wide `SysSwapUsed = 268 KiB` (`proc VmSwap = 0`). Per Section 10, no automatic retry was attempted, and Runs B and C were withheld.
- **Compiler Warnings:** Zero new warnings (`78` inherited warnings).

---

## 12. Final Verdict

**`INCONCLUSIVE — INSUFFICIENT TELEMETRY OR EVIDENCE`**

Option 2 compiled cleanly under `NEURAL_HARNESS=1` without altering non-harness defaults, and Run A confirmed the **`65,544` KiB (`64` MiB + `8` KiB) startup and steady PPMd `RssShmem` bound** through `t = 952.64 s`. Because Run A was aborted on a `268` KiB system-wide swap tick before completing compression, Runs A, B, and C did not complete, leaving `10 MB` archive neutrality and lossless decompression unverified.
