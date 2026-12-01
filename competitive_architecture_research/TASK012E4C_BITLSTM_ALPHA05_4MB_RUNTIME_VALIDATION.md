# TASK ORDER 012E4C — BITLSTM `alpha = 0.50` CLEAN PRODUCTION `4MB` SCALE VALIDATION

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** Task Order `012E4C` — Stage 3 `R4` Intermediate-Scale Validation (`4MB` `enwik8` prefix only)  
**Configuration:** `R4` (`TF1=ON`, `FastWeights=ON`, `BITLSTM=ON` at `alpha = 0.50`, `SEMCACHE=OFF`, `Gate=kZoneNone`, `Prompt=OFF`, `Z3=OFF`, `Vocab=208`)  
**Experimental Workspace (WSL):** `/root/cmix-neif-2.0-neural-stage3-alpha05/` *(unmodified)*  
**Validation Directory (WSL):** `/root/cmix-neif-2.0-neural-stage3-alpha05-validation/`  
**Mirror Directory (Windows):** `E:\compress\competitive_architecture_research\`  
**Final Verdict:** **`PASS — 4MB ALPHA 0.50 SCALE VALIDATION`**

---

## 1. Executive Summary

Task Order `012E4C` evaluated the calibrated Stage 3 candidate `R4` (`cmix_neural_r4`, `alpha = 0.50`) on the authorized `4,000,000`-byte `enwik8` prefix (`enwik8_4mb_prefix.dat`) against the verified historical Task `012D1` `R2` clean control archive (`484,496` bytes):

- **`4MB` `R4` Archive Size:** **`483,660` bytes** (`0.967320` raw bpb; `SHA-256 = 0d8678888bbd8920bb56135ee17675fe3bb24ce22e5845a87aa114f158c6046d`).
- **Comparison vs Historical `R2` Control (`484,496` B, `0.968992` raw bpb):** **`-836` bytes (`-0.172550%`, `-0.001672` raw bpb)**. The compression improvement demonstrated at `100KB` (`-18` B, `-0.135542%`) and `1MB` (`-238` B, `-0.198889%`) in Task `012E4B` persists cleanly at `4MB`.
- **Compression Determinism:** Two serialized `R4` compression runs (`r4_4mb_comp1`, `r4_4mb_comp2`) exited `0` with identical `483,660`-byte archives, matching SHA-256 hashes, and `cmp -s` exit `0`.
- **Exact Lossless Roundtrip:** Separate-process `R4` decompression (`r4_4mb_dec`) exited `0`, restoring exact `4,000,000`-byte `enwik8_4mb_prefix.dat` (`cmp -s` exit `0`, SHA-256 `9f9ca3a41e2b87a0268d00380577e2c308e07959b22a94c8d7b1e8901bdefc37`).
- **Resource & `PPMd` Safety:** Peak RSS remained `5,624,784–5,626,104` KiB (`5.364–5.365` GiB, `< 7.00` GiB abort limit and `< 8.00` GiB ceiling), matching `012D1` `R2` (`5,624,268–5,625,944` KiB), with `0` major faults, `0` swap use, `AnonHugePages` collapsing cleanly up to `5,257,216` KiB, and `/memfd:ppmd_page` `RssShmem` shrinking from `1,048,584` KiB to steady `65,544` KiB (`4,411,392` B paged to `ppm.page`).

---

## 2. Immutable R4 Binary Verification

No source files were edited and no binary was rebuilt. Verified unchanged before Run 1 and after Run 3:

| Component | Path | Size (B) | SHA-256 / State |
|---|---|---:|---|
| Pinned Upstream Source | `/root/cmix-neif-2.0-src/` | — | Commit `35d1957a5074db802fc134126afc77b76d931761`, tree `0084a8876b81e7eac41903337dbb8b4762f0e6c7`, `git status -s = ""` |
| **Experimental `R4` Binary** | `/root/cmix-neif-2.0-neural-stage3-alpha05/cmix_neural_r4` | **`499,896`** | **`450293fa105bd592a455630730173eb564c8839e3b7c7a839d51e3e13866880d`** |
| Stage 3 `R3` Binary *(context only)* | `/root/cmix-neif-2.0-neural-stage3/cmix_neural_r3` | `499,896` | `118b1afd3f567e272c5dda5ab82e660b50b778ffebc0f40cdae60170e5715604` |
| Stage 2 / Stage 3 `R2` Control Binary | `/root/cmix-neif-2.0-neural-stage{2,3}/cmix_neural_r2` | `444,344` | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` |
| Stage 1 `R1` Binary | `/root/cmix-neif-2.0-neural-stage1/cmix_neural_r1` | `433,080` | `aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8` |
| Stage 0 Baseline Binary | `/root/cmix-neif-2.0-neural/cmix_neural` | `480,248` | `5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe` |

---

## 3. Historical R2 Control Verification

Before running `R4`, all Task `012D1` historical `4MB` `R2` reference artifacts were verified untouched and hash-matched pre-run and post-run without regenerating or rerunning `R2`:

| Historical Artifact | Path | Size (B) | SHA-256 | Provenance |
|---|---|---:|---|---|
| Historical `4MB` Fixture | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/enwik8_4mb_prefix.dat` | `4,000,000` | `9f9ca3a41e2b87a0268d00380577e2c308e07959b22a94c8d7b1e8901bdefc37` | Task `012D1` |
| Historical `R2` Archive | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/4mb_r2_clean_comp/4mb_r2.cmix` | `484,496` | `2da2fb3f661104c233d9a41ef42f91ef7a7068e2549b8c261b50804add1cfcf9` | Task `012D1` single clean `-c` (`2,246.63 s` wall, `5,624,268` KiB peak RSS) |
| Historical `R2` Restored File | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/4mb_r2_clean_dec/4mb_r2_restored.dat` | `4,000,000` | `9f9ca3a41e2b87a0268d00380577e2c308e07959b22a94c8d7b1e8901bdefc37` | Task `012D1` single clean `-d` (`1,756.27 s` wall, `5,625,944` KiB peak RSS) |

*Scope note:* `R2` `4MB` remains a previously validated single-run reference from Task `012D1`; `R2` repeated-compression determinism was not re-established in Task `012E4C`.

**Historical `012D1` Transformed-Stream Preflight Reference (Not Re-Executed):**
Per `TASK012D1_4MB_RESOURCE_PREFLIGHT.md`, `enwik8_4mb_prefix.dat` (`4,000,000` B raw) calibrated via isolated `wrt_preflight` under `CMIX_NEURAL_VOCAB=208` to:
- **Post-WRT:** `2,450,482` B (`SHA-256 = e759c8da50ec85f3b7188cb4737c77d131c2b8bb2feacb3049ba788fa8770b00`)
- **Post-IP / Post-TS:** `2,449,847` B (`SHA-256 = 5120e9794a29aca13f2accae4736829c80d2462f13f7c6a810bc0044c57c64fd`), sitting well below both the `8,000,000`-byte conservative gate and PPMd's `DYN_HALTE = 8,388,608` B re-expansion threshold.

---

## 4. Fixture and Shared Asset Verification

Verified before and after every `R4` run:

| Asset | Path | Size (B) | SHA-256 |
|---|---|---:|---|
| `4MB` Fixture | `/root/cmix-neif-2.0-neural-stage2-validation/results_012d1/enwik8_4mb_prefix.dat` | `4,000,000` | `9f9ca3a41e2b87a0268d00380577e2c308e07959b22a94c8d7b1e8901bdefc37` |
| Dictionary | `/root/cmix-neif-2.0-src/dictionary/english.dic` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| TF1 Frozen Weights | `/root/cmix-neif-2.0-neural-stage3-alpha05/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |

---

## 5. Runtime Configuration

Each serialized run executed under `/usr/bin/time -v` from an isolated working directory `/root/cmix-neif-2.0-neural-stage3-alpha05-validation/results_012e4c_4mb/<run_id>/` containing a symlink to `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5`:

- **Effective Environment Verified in `/proc/<pid>/environ`:** `CMIX_NEURAL_VOCAB=208`, `HOME=/root`, `LANG=C.UTF-8`
- **Subsystem Matrix:** `TF1=ON`, `FastWeights=ON`, `BITLSTM=ON` (`alpha = 0.50`), `SEMCACHE=OFF`, `Gate=kZoneNone`, `Prompt=OFF`, `Z3=OFF`, `enwik9 metadata automata=OFF`
- **CLI Invocations:**
  - `r4_4mb_comp1`: `/root/cmix-neif-2.0-neural-stage3-alpha05/cmix_neural_r4 -c /root/cmix-neif-2.0-src/dictionary/english.dic /root/cmix-neif-2.0-neural-stage2-validation/results_012d1/enwik8_4mb_prefix.dat .../r4_4mb_comp1/r4_4mb_1.cmix`
  - `r4_4mb_comp2`: `/root/cmix-neif-2.0-neural-stage3-alpha05/cmix_neural_r4 -c /root/cmix-neif-2.0-src/dictionary/english.dic /root/cmix-neif-2.0-neural-stage2-validation/results_012d1/enwik8_4mb_prefix.dat .../r4_4mb_comp2/r4_4mb_2.cmix`
  - `r4_4mb_dec`: `/root/cmix-neif-2.0-neural-stage3-alpha05/cmix_neural_r4 -d /root/cmix-neif-2.0-src/dictionary/english.dic .../r4_4mb_comp1/r4_4mb_1.cmix .../r4_4mb_dec/r4_4mb_restored.dat`

---

## 6. Three-Run Execution Results (`TASK012E4C_4MB_RAW_RESULTS.csv`)

| Run ID | Config | Op | Exit | Output (B) | Output SHA-256 | Wall (s) | User (s) | Sys (s) | CPU | Peak RSS (KiB) | Majflt / Minflt | Swaps | PPMd Peak / Steady (KiB) | `ppm.page` (B) | Pre / Post `MemAvailable` (KiB) |
|---|---|---|---:|---:|---|---:|---:|---:|---:|---:|---|---:|---|---:|---|
| `r4_4mb_comp1` | `R4` | `-c` (`#1`) | `0` | `483,660` | `0d8678888bbd8920bb56135ee17675fe3bb24ce22e5845a87aa114f158c6046d` | `1151.09` | `1129.25` | `20.22` | `99%` | `5,624,784` | `0` / `2,720,542` | `0` | `1,048,584` / `65,544` | `4,411,392` | `9,479,672` / `9,611,416` |
| `r4_4mb_comp2` | `R4` | `-c` (`#2`) | `0` | `483,660` | `0d8678888bbd8920bb56135ee17675fe3bb24ce22e5845a87aa114f158c6046d` | `1108.53` | `1085.94` | `20.92` | `99%` | `5,625,080` | `0` / `2,720,538` | `0` | `1,048,584` / `65,544` | `4,411,392` | `9,609,880` / `9,606,788` |
| `r4_4mb_dec` | `R4` | `-d` | `0` | `4,000,000` | `9f9ca3a41e2b87a0268d00380577e2c308e07959b22a94c8d7b1e8901bdefc37` | `1177.73` | `1152.64` | `23.48` | `99%` | `5,626,104` | `0` / `2,720,051` | `0` | `1,048,584` / `65,544` | `4,411,392` | `9,606,220` / `9,617,736` |

*(All 3 runs reported `dictionary: Loaded 54857 words`, `stderr.txt = 0` B; `cmix` internal elapsed timers: `1149.38 s`, `1106.72 s`, `1176.08 s`.)*

---

## 7. Compression Determinism

- `r4_4mb_comp1` and `r4_4mb_comp2` both exited `0`.
- Both outputs equal exactly `483,660` bytes with identical SHA-256 `0d8678888bbd8920bb56135ee17675fe3bb24ce22e5845a87aa114f158c6046d`.
- Byte-level check `cmp -s .../r4_4mb_1.cmix .../r4_4mb_2.cmix` returned exit code `0`.

---

## 8. Exact Roundtrip

- Separate-process decompression `r4_4mb_dec` on `r4_4mb_1.cmix` exited `0`.
- Restored output size equals `4,000,000` bytes with SHA-256 `9f9ca3a41e2b87a0268d00380577e2c308e07959b22a94c8d7b1e8901bdefc37`.
- Byte-level check `cmp -s .../enwik8_4mb_prefix.dat .../r4_4mb_restored.dat` returned exit code `0`.

---

## 9. R4 vs R2 Archive Comparison

Using verified historical Task `012D1` `R2` archive size (`484,496` B) as control:

| Metric | Value | Calculation |
|---|---:|---|
| `raw_bpb_R2` | **`0.968992`** | `484,496 * 8 / 4,000,000` |
| `raw_bpb_R4` | **`0.967320`** | `483,660 * 8 / 4,000,000` |
| `delta_bytes` (`R4 - R2`) | **`-836` B** | `483,660 - 484,496` |
| `relative_delta_pct` | **`-0.172550%`** | `-836 / 484,496 * 100` |
| `delta_raw_bpb` | **`-0.001672`** | `0.967320 - 0.968992` |

Cross-scale empirical context (no extrapolation): `R4 vs R2` measured `-18` B (`-0.135542%`) at `100KB`, `-238` B (`-0.198889%`) at `1MB`, and **`-836` B (`-0.172550%`)** at `4MB`. The Stage 3 `alpha = 0.50` gain over Stage 2 `R2` clearly persists on the `4MB` prefix.

---

## 10. Resource and PPMd Behavior

- **Memory Margin:** Peak RSS across all 3 runs (`5,624,784` / `5,625,080` / `5,626,104` KiB = `5.364–5.365` GiB) matched `012D1` `R2` (`5,624,268` KiB `-c`, `5,625,944` KiB `-d`) within `0.16–0.80` MiB and remained **`1.635` GiB** below the `7.00` GiB (`7,340,032` KiB) hard stop and `2.635` GiB below the `8.00` GiB ceiling.
- **Faults & Swap:** `majflt = 0` and `swaps = 0` on all 3 runs; host `MemAvailable` stayed `>= 9,257` MiB (`9,479,672–9,617,736` KiB) with `0` swap used before, during, and after execution.
- **THP (`AnonHugePages`) & `PPMd` Lifecycle:** Live `/proc/<pid>/smaps_rollup` monitoring captured `AnonHugePages` peaking at `5,253,120` KiB (`comp1`), `5,251,072` KiB (`comp2`), and `5,257,216` KiB (`dec`), essentially identical to `012D1` `R2` (`5,249,024` / `5,259,264` KiB). `/memfd:ppmd_page` `RssShmem` initialized at `1,048,584` KiB (`t = 0.77–1.04 s`) and shrank permanently to steady `65,544` KiB by `t = 2.98–3.81 s` without regrowth, spilling identically `4,411,392` B into sparse `14.68 GB` `ppm.page` across all 3 runs.

---

## 11. Runtime Observations

- Observed `R4` wall times on `4MB`: `1151.09 s` (`comp1`, `19m11.09s`), `1108.53 s` (`comp2`, `18m28.53s`), and `1177.73 s` (`dec`, `19m37.73s`), each running at `99%` CPU.
- While nominally faster than `012D1` `R2` (`2,246.63 s` `-c`, `1,756.27 s` `-d` recorded earlier), wall times across separated sessions on shared WSL2 hosts reflect host state and frequency scaling; runtime differences are not attributed to the scalar `alpha` multiplier from two compression runs and one decompression run.

---

## 12. Limitations

1. Results apply strictly to the tested `4,000,000`-byte `enwik8` prefix under `CMIX_NEURAL_VOCAB=208` with `SEMCACHE=OFF`, `Gate=kZoneNone`, `Prompt=OFF`, `Z3=OFF`.
2. `R2` `4MB` comparison uses the verified historical single-run reference from Task `012D1`; `R2` `4MB` determinism was not re-measured here, and `R3` was not run at `4MB`.
3. `10MB` and larger prefixes (`20MB`, `50MB`, `100MB`, `enwik9`) were not tested in Task `012E4C` and remain unverified for `R4` pending separate authorization.

---

## 13. Final Engineering Verdict

**`PASS — 4MB ALPHA 0.50 SCALE VALIDATION`**

`R4` (`cmix_neural_r4`, `alpha = 0.50`) is byte-identical deterministic across two clean compressions, bit-exact lossless on separate-process decompression, resource-safe (`5.365` GiB peak RSS, `0` major faults, `0` swaps, steady `PPMd` `65,544` KiB), and produces an archive **`836` bytes (`-0.172550%`) smaller** than the verified Task `012D1` `R2` control archive on the `4MB` `enwik8` prefix.
