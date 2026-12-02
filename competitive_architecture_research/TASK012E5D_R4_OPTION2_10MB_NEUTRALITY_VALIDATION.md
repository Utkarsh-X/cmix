# TASK012E5D — R4 Option 2: 10 MB Neutrality Validation

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK012E5D` — R4 Option 2 Fixed 64 MiB PPMd 10 MB Neutrality Validation  
**Owner:** Main Agent  
**Research Branch:** `research/neif2-task012-history` (starting HEAD `e6923f2`)  
**Worktree:** `E:\compress-neif2-task012-history`  
**Final Verdict:** **`PASS — OPTION 2 NEUTRALITY VERIFIED`**

---

## 1. Objective & Configuration

Verify whether R4 (`TF1 + FastWeights + BITLSTM alpha=0.50`) with Option 2 fixed 64 MiB PPMd pool (`cmix_neural_r4`) preserves bit-for-bit archive identity, deterministic compression, independent lossless decompression, the `80,000 KiB` PPMd shared-memory boundary, and zero-swap resource safety at the `10,000,000`-byte `enwik8` scale.

Fixed configuration: `TF1 ON`, `FastWeights ON`, `BITLSTM ON (alpha = 0.50)`, `SEMCACHE OFF`, `Gate kZoneNone`, `Prompt OFF`, `Z3 OFF`, `CMIX_NEURAL_VOCAB=208`.

---

## 2. Verified Immutable Execution References

| Artifact | Path | Size (Bytes) | SHA-256 |
|---|---|---:|---|
| Option 2 Binary | `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64/cmix_neural_r4` | `499,896` | `4d11f5b6914e435d1a7ab3a83cc8d0637ec84ccdd55f4ce57e170dc0049a2e1f` |
| Instrumented Monitor | `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/monitor_012e5b/run_012e5_10mb_instrumented.py` | `19,000` | `2bed32c12655c78dbb16b037bc201bfff718a875aa703d4a52b008d76fada251` |
| Authorized Launcher | `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5c_10mb/launch_012e5c_10mb.py` | `3,364` | `7fa26a9b2ed90680dc20c9f578c2ee80f40b4348d7f18e60c7ae890c2e02b9eb` |
| 10 MB Fixture | `/root/benchmark/enwik8_10mb.dat` | `10,000,000` | `5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97` |
| Historical R4 Archive | `/root/cmix-neif-2.0-neural-stage3-alpha05-validation/results_012e4d_10mb/r4_10mb_comp1/r4_10mb_1.cmix` | `1,199,838` | `a0f5486a07a146456341468a851c23b1d253012853d85a812fded8f13b32c453` |
| Dictionary | `/root/cmix-neif-2.0-src/dictionary/english.dic` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| TF1 Weights | `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |

---

## 3. Preflight Evidence (Per Completed Run)

All three completed runs passed `preflight_012e5d.py` and the launcher's built-in `mon.verify_assets()`, `mon.check_no_concurrent_cmix()`, `MemAvailable >= 7,500 MiB`, and `SwapUsed == 0 KiB` checks immediately before launch:

| Run | UTC Preflight Timestamp | `MemAvailable` (MiB) | `SwapUsed` (KiB) | Disk Free (GiB) | Concurrent Procs |
|---|---|---:|---:|---:|---|
| Run A (`r4_ppmd64_10mb_comp1_run2`) | `2026-12-01T19:25:49.756Z` | `9,260.34` | `0` | `943.78` | None |
| Run B (`r4_ppmd64_10mb_comp2`) | `2026-12-01T20:04:38.683Z` | `9,381.24` | `0` | `943.77` | None |
| Run C (`r4_ppmd64_10mb_dec_run3`) | `2026-12-02T07:13:27.709Z` | `9,205.99` | `0` | `943.86` | None |

---

## 4. Exact Command Invocations

All runs executed via `launch_012e5c_10mb.py --confirm-authorized-run` in fresh, isolated run directories under `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5d_10mb/`:

```bash
# Run A — Compression 1
python3 /root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5c_10mb/launch_012e5c_10mb.py \
  --confirm-authorized-run --run-id r4_ppmd64_10mb_comp1_run2 --mode=-c \
  --input /root/benchmark/enwik8_10mb.dat \
  --output /root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5d_10mb/r4_ppmd64_10mb_comp1_run2/r4_ppmd64_10mb_1.cmix \
  --run-dir /root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5d_10mb/r4_ppmd64_10mb_comp1_run2

# Run B — Compression 2
python3 /root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5c_10mb/launch_012e5c_10mb.py \
  --confirm-authorized-run --run-id r4_ppmd64_10mb_comp2 --mode=-c \
  --input /root/benchmark/enwik8_10mb.dat \
  --output /root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5d_10mb/r4_ppmd64_10mb_comp2/r4_ppmd64_10mb_2.cmix \
  --run-dir /root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5d_10mb/r4_ppmd64_10mb_comp2

# Run C — Independent Decompression
python3 /root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5c_10mb/launch_012e5c_10mb.py \
  --confirm-authorized-run --run-id r4_ppmd64_10mb_dec_run3 --mode=-d \
  --input /root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5d_10mb/r4_ppmd64_10mb_comp1_run2/r4_ppmd64_10mb_1.cmix \
  --output /root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5d_10mb/r4_ppmd64_10mb_dec_run3/r4_ppmd64_10mb_restored.dat \
  --run-dir /root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/results_012e5d_10mb/r4_ppmd64_10mb_dec_run3
```

---

## 5. Compression & Decompression Results

| Operation | Exit Code | Output Size (Bytes) | Output SHA-256 | Parity Check |
|---|---:|---:|---|---|
| **Run A** (`-c`) | `0` | `1,199,838` | `a0f5486a07a146456341468a851c23b1d253012853d85a812fded8f13b32c453` | Exact match with historical R4 reference |
| **Run B** (`-c`) | `0` | `1,199,838` | `a0f5486a07a146456341468a851c23b1d253012853d85a812fded8f13b32c453` | Byte-identical to Run A and historical R4 reference |
| **Run C** (`-d`) | `0` | `10,000,000` | `5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97` | Byte-identical to `/root/benchmark/enwik8_10mb.dat` |

---

## 6. Resource, Swap & PPMd Memory Telemetry

| Metric | Run A (`comp1_run2`) | Run B (`comp2`) | Run C (`dec_run3`) | Safety Limit |
|---|---:|---:|---:|---:|
| Monitor Samples | `4,517` | `4,344` | `6,889` | — |
| Aborted Reason | `null` | `null` | `null` | None allowed |
| Peak `VmRSS` / `VmHWM` (KiB) | `5,676,484` | `5,676,924` | `5,677,384` | `< 7,340,032` |
| Peak `RssAnon` (KiB) | `5,606,804` | `5,607,280` | `5,607,816` | — |
| Peak `RssFile` (KiB) | `4,136` | `4,100` | `4,024` | — |
| Peak `RssShmem` (KiB, PPMd) | **`65,544`** | **`65,544`** | **`65,544`** | **`<= 80,000`** |
| Max `VmSwap` (KiB) | `0` | `0` | `0` | `0` |
| Max System `SysSwapUsed` (KiB) | `0` | `0` | `0` | `0` |
| `pswpin` / `pswpout` Delta | `0 / 0` | `0 / 0` | `0 / 0` | `0 / 0` |
| Max Major Page Faults | `0` | `0` | `0` | `<= 5` |
| Max Minor Page Faults | `2,473,539` | `2,473,523` | `2,471,492` | — |
| `ppm.page` Logical Size (B) | `14,680,064,000` | `14,680,064,000` | `14,680,064,000` | — |
| `ppm.page` Allocated Disk (B) | `95,039,488` | `95,043,584` | `95,088,640` | — |
| Min `MemAvailable` (KiB) | `3,860,380` | `3,852,272` | `3,849,324` | — |
| Wall Time (monotonic, s) | `2,491.64` | `2,387.80` | `3,931.06` | — |
| CPU Time (user / sys, s) | `2,272.03 / 25.86` | `2,183.33 / 19.61` | `3,530.86 / 38.88` | — |

---

## 7. Deviations & Operational Notes

- Three earlier attempts were terminated externally by host/server restarts (not by CMIX or monitor safety aborts): `r4_ppmd64_10mb_comp1` (`2026-12-01T19:25:14Z`, stopped at `t = 432.89 s` with `SwapUsed = 0`), `r4_ppmd64_10mb_dec` (`2026-12-01T21:12:24Z`, host exit `1073807364`), and `r4_ppmd64_10mb_dec_run2` (`2026-12-02T07:13:05Z`, server restart). Each interrupted directory was preserved untouched, and each subsequent attempt used a fresh directory after a full preflight check.
- Passed `--mode=-c` / `--mode=-d` to `launch_012e5c_10mb.py` so `argparse` did not misparse `-c`/`-d` as an option flag, and `--run-dir` under `results_012e5d_10mb/` to guarantee fresh, isolated directories.

---

## 8. Final Verdict

**`PASS — OPTION 2 NEUTRALITY VERIFIED`**

Option 2 fixed 64 MiB PPMd (`cmix_neural_r4`) preserves exact 10 MB archive identity (`1,199,838` bytes, SHA-256 `a0f5486a07a146456341468a851c23b1d253012853d85a812fded8f13b32c453`), deterministic compression across two independent runs, exact independent lossless decompression (`10,000,000` bytes, SHA-256 `5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97`), strict `65,544 KiB` PPMd shared-memory bounding, and zero swap or major page faults throughout all three runs.
