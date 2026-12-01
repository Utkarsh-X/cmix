# TASK012C2 — FASTWEIGHTS 1MB RUNTIME VALIDATION REPORT

## 1. Executive Summary

Task Order `012C2` extended the isolated Stage-2 (`R2`: `TF1 ON, FastWeights ON`; `BITLSTM`, `SEMCACHE`, Gate, Prompt, Z3, and `enwik9` metadata automata `OFF`) runtime validation from `100KB` (`Task 012C1`) to `/root/benchmark/enwik8_1mb.dat` (`1,000,000` B) under strict single-process serialization and `CMIX_NEURAL_VOCAB=208`.

Across a standalone `R2` diagnostic smoke test (`-c` and separate-process `-d`) and a full 10-run paired sweep (`R1` vs `R2`: `clean_comp1`, `diag_comp`, `diag_dec`, `clean_comp2`, `clean_dec` each):
- **R1 Historical Control:** Reproduced exact Stage-1/Task-011 baseline (`120,039` B, SHA-256 `6556e80635f8e5a1d412ad5008e9e2da9cdc76ed7413404377c2a3bfd093b4b2`; post-WRT stream `599,778` B, SHA-256 `fa663ba0994b63b6c99fdb280f3793f913a4bd3b6d576754c779457dfbe076c9`).
- **R2 Treatment & Compression Delta:** Produced identical **`119,665` B** archives (`SHA-256 = 614931dea2ad3baf7d62c4c293e6a9ddfec04663f42343f36f03744104b35556`) across smoke, `clean_comp1`, `diag_comp`, and `clean_comp2`, reducing archive size by **`-374` B** (**`-0.3116%`**, **`-0.002992` raw bpb**) relative to `R1`.
- **Stability, Sync & Isolation:** All `599,607` live `TF1` read steps, `2,398,428` `fw_apply` calls, `599,607` `fw_head` calls, `599,606` online `fw_update` steps, and `171` document boundaries executed with `0` NaN/Inf values, exact encoder/decoder `.p32` (`4,619,573` coded bits) and `.trace` (`343` lines) parity, `0` isolation violations, `0` swaps, `0` major page faults, and Peak RSS `5.28 GiB` (`< 8 GiB`).

**Verdict:** **`PASS — 1MB FUNCTIONAL VALIDATION`**. Advancing to a controlled `10MB` Stage-2 evaluation (under explicit authorization; not started here) is recommended.

---

## 2. Workspace and Binary Identities

All experiments used the previously validated unmodified production binaries (`/root/cmix-neif-2.0-neural-stage2/`) and unmodified Task 012C1 diagnostic binaries (`/root/cmix-neif-2.0-neural-stage2-validation/`). Zero rebuilds or source modifications were performed.

| Component | Path | Size (B) | SHA-256 / Commit | Status |
|---|---|---:|---|---|
| Pinned Upstream | `/root/cmix-neif-2.0-src/` | — | `35d1957a5074db802fc134126afc77b76d931761` (`git status -s = ""`) | Intact |
| Stage-0 `cmix_neural` | `/root/cmix-neif-2.0-neural/cmix_neural` | `480,248` | `5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe` | Intact |
| Stage-1 `cmix_neural_r0b` | `/root/cmix-neif-2.0-neural-stage1/cmix_neural_r0b` | `480,248` | `5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe` | Intact |
| Stage-1 `cmix_neural_r1` | `/root/cmix-neif-2.0-neural-stage1/cmix_neural_r1` | `433,080` | `aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8` | Intact |
| Stage-2 `cmix_neural_r0b` | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r0b` | `480,248` | `5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe` | Intact |
| Stage-2 Prod `R1` | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r1` | `433,080` | `aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8` | Verified |
| Stage-2 Prod `R2` | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r2` | `444,344` | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` | Verified |
| Diag `R1` (`NEURAL_DIAGNOSTICS=1`) | `/root/cmix-neif-2.0-neural-stage2-validation/cmix_neural_r1_diag` | `443,320` | `e48c4b7b6ed8172adaf17b2d66a9fc1741a5370f598f5f412608e7d1383f8cd6` | Verified |
| Diag `R2` (`NEURAL_DIAGNOSTICS=1`) | `/root/cmix-neif-2.0-neural-stage2-validation/cmix_neural_r2_diag` | `455,800` | `b0f66c74532644aea9513e6af307286ef7224c05170903f526773307c173d5e8` | Verified |
| Diagnostic Patch | `/root/cmix-neif-2.0-neural-stage2-validation/neural_fastweights_diagnostics.patch` | `59,305` | `05ca997bc32b46054546f13d018b051c757c0f0078ea3d3afea9aa1fe2b1af77` | Unchanged |

---

## 3. Fixture and Asset Verification

Pre-run resource gate passed before both smoke and paired phases:
- **1MB Corpus (`/root/benchmark/enwik8_1mb.dat`):** `1,000,000` B, SHA-256 `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad`.
- **Dictionary (`/root/cmix-neif-2.0-src/dictionary/english.dic`):** `520,804` B, SHA-256 `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535`.
- **TF1 Weights (`weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5`):** `3,744,629` B, SHA-256 `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563`.
- **Memory & Process Gate:** Pre-smoke `MemAvailable = 9,455,272 kB` (`9,233 MiB` `free -m`), pre-paired `MemAvailable = 9,411,676 kB` (`9,191 MiB` `free -m`), post-run `9,139 MiB` available; `SwapUsed = 0 MiB` (`SwapFree = 3,145,728 kB`); `0` active concurrent `cmix` processes at all checkpoints.

---

## 4. R1 Historical Control Reproduction

`R1` (`TF1 ON, FastWeights OFF`) independently reproduced the Task Order 011 1MB reference values on every production and diagnostic run:

| Quantity | Task 011 Reference | Observed `R1` (`comp1`, `comp2`, `diag_comp`) | Match |
|---|---:|---|---:|
| Post-WRT/IP Stream Bytes | `599,778` | `599,778` (`r1_enc.wrt` & `r1_dec.wrt`) | Exact |
| Post-WRT/IP Stream SHA-256 | `fa663ba0994b63b6c99fdb280f3793f913a4bd3b6d576754c779457dfbe076c9` | `fa663ba0994b63b6c99fdb280f3793f913a4bd3b6d576754c779457dfbe076c9` | Exact |
| Compressed Archive Bytes | `120,039` | `120,039` | Exact |
| Compressed Archive SHA-256 | `6556e80635f8e5a1d412ad5008e9e2da9cdc76ed7413404377c2a3bfd093b4b2` | `6556e80635f8e5a1d412ad5008e9e2da9cdc76ed7413404377c2a3bfd093b4b2` | Exact |

---

## 5. R2 Diagnostic Smoke Results

Executed first under `results_012c2/smoke_r2_diag/` (`CMIX_NEURAL_VOCAB=208`, separate processes `-c` then `-d`):

| Metric | `smoke_enc` (`-c`) | `smoke_dec` (`-d`) | Gate Check |
|---|---:|---:|---|
| Exit Code | `0` | `0` | PASS |
| Output Bytes | `119,665` | `1,000,000` | `cmp -s == 0` |
| Output SHA-256 | `614931dea2ad3baf7d62c4c293e6a9ddfec04663f42343f36f03744104b35556` | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` | Exact fixture match |
| WRT Stream (`enc.wrt`/`dec.wrt`) | `599,778` B (`fa663ba0...f7dfbe076c9`) | `599,778` B (`fa663ba0...f7dfbe076c9`) | Exact |
| `.p32` Trace (`18,478,292` B) | `p32_fnv1a=0bb56490bd977258`, SHA-256 `6fa03c40...0ef69f` | Identical | Exact |
| `.trace` (`67,758` B, `343` lines) | `trace_fnv1a=aa365d3f6bc13990`, SHA-256 `10dd36fe...1675b2` | Identical | Exact |
| Wall / User / Sys Time | `689.10 s` / `661.55 s` / `28.00 s` | `473.20 s` / `443.50 s` / `29.57 s` | `100%` / `99%` CPU |
| Peak RSS (`KiB`) | `5,533,208` (`5.28 GiB`) | `5,535,552` (`5.28 GiB`) | `< 8 GiB` |
| `majflt` / `fs_inputs` / `swaps` | `0` / `0` / `0` | `0` / `0` / `0` | Zero paging/swap |

---

## 6. Diagnostic Neutrality Evidence

Diagnostic binaries produced identical archive sizes and SHA-256 hashes to both clean production runs on both `R1` and `R2`:

| Configuration | `clean_comp1` SHA-256 | `diag_comp` SHA-256 | `clean_comp2` SHA-256 | Status |
|---|---|---|---|---|
| `R1` (`120,039` B) | `6556e80635f8e5a1d412ad5008e9e2da9cdc76ed7413404377c2a3bfd093b4b2` | `6556e80635f8e5a1d412ad5008e9e2da9cdc76ed7413404377c2a3bfd093b4b2` | `6556e80635f8e5a1d412ad5008e9e2da9cdc76ed7413404377c2a3bfd093b4b2` | Exact match |
| `R2` (`119,665` B) | `614931dea2ad3baf7d62c4c293e6a9ddfec04663f42343f36f03744104b35556` | `614931dea2ad3baf7d62c4c293e6a9ddfec04663f42343f36f03744104b35556` | `614931dea2ad3baf7d62c4c293e6a9ddfec04663f42343f36f03744104b35556` | Exact match |

---

## 7. FastWeights Initialization and Execution

Observed in `[DIAG_INIT]`, `[DIAG_EXEC]`, and `[DIAG_TF1]`:

| Counter | `R1` (`enc` = `dec`) | `R2` (`enc` = `dec`) | Notes |
|---|---:|---:|---|
| `init_called` / `tf1_only` / `fastweights` / `g_aux` | `1` / `1` / `0` / `0` | `1` / `1` / `1` / `0` | Verified |
| `spool` / `kda` / `kv` / `dW_bytes` / `dW_off` (B) | `6,992,640` / `701,184` / `3,145,728` / `3,145,728` / `3,846,912` | Identical | `3.00 MiB` `fw_dW` |
| Initial `dW_nz` / `pt_neg1` / `pt_nonneg` / `fw_t` / `fw_u` / `kst_nz` | `0` / `4096` / `0` / `0` / `0` / `0` | Identical | Clean zero state |
| Initial `fw_gel` | **`0`** | **`1`** | R2 read capture armed |
| `tf1_steps` (`byte_updates`) | `599,778` | `599,778` | Post-WRT stream |
| `step_tot` / `step_read` / `step_unread` (`zb_run`) | `599,607` / `599,607` / `0` (`0`) | `599,607` / `599,607` / `0` (`0`) | `599,778 - 171` breaks |
| `zb_fw_gel_nz` | `0` | `0` | No unread leakage |
| `fw_apply` total (`apply_layers[0..3]`) | `0` (`0,0,0,0`) | `2,398,428` (`599607` × 4) | All `4` upper MLPs active |
| `fw_nnz` (`min` / `max` / `mean` / `zero` / `cap32`) | `0` / `0` / `0` / `0` / `0` | `11` / `32` / `31.9863` / `0` / `2,391,247` | Top-`32` active on `99.70%` |
| `fw_head` / `fwrow_live` / `fwrow_fb` | `0` / `0` / `0` | `599,607` / `599,607` / `171` | `171` PPMd boundary fallbacks |
| `slot_row` / `slot_neut` / `slot_off` | `0` / `0` / `599,778` | `599,778` / `0` / `0` | Clean slot activation |
| `opt_fw_upd` / `tf1_fw_upd` | `0` / `0` | `599,606` / `599,606` | All reads except EOF |

---

## 8. Online-Learning State Evidence

Observed in `[DIAG_LEARN]` (`R2` identical across encoder and decoder; `R1` all zeros except `end_opt_t=9484`):

| Metric | `R2` Observed (`enc` = `dec`) | Significance |
|---|---:|---|
| `end_fw_t` / `end_fw_u` / `end_opt_t` | `599,606` / `599,606` / `9,484` | Persistent across `171` breaks (`last seg = 9,484` rows) |
| `col_ring` (`u >= FWR=64` ring flushes) | `9,281,648` | Ring-eviction materializations (`col_step_fn = 9,281,648`) |
| `col_apply` (inline lazy flushes in `fw_apply`) | `67,432,645` | Lazy updates applied on read demand |
| `col_over` (unflushed overwrite flushes) | `0` | Every update preceded by read row (`gelesen=true`) |
| `end_pend` (`fw_pt[b][j] >= 0` at EOF) | `2,504` (`[653, 625, 608, 618]`) | Remaining lazy columns at EOF (not forced-flushed) |
| `mat_nz_el` / `mat_nz_col` | `786,432` / `4,096` | `100%` weights active across all `4 × 1024 × 192` |
| `mat_l2` / `eff_l2` | `2.44146` / `2.44149` | Grew from `1.406` (100KB), bounded smoothly |
| `mat_linf` / `eff_linf` | `0.0248459` / `0.024846` | No weight explosion |
| `kap_first` -> `kap_last` | `0.006` -> `0.001559249` | Matches $1.5\text{e-}3 + 4.5\text{e-}3 / (1 + 599606 / 8000)$ |
| `step_first` -> `step_last` | `0.0035627421` -> `0.00012149664` | `hsh_mean=21.1125`, `hsh_max=140.262` |
| `denom` (`min` / `max` / `last`) | `4.31522` / `27.1044` / `10.2838` | Stable RMS normalization |
| `v_nz` / `v_min` / `v_max` / `v_mean` | `4096` / `3.29003e-05` / `0.339421` / `0.00769813` | Positive per-feature second moments |
| `sq_nz` / `sq_min` / `sq_max` / `sq_mean` | `4096` / `0.00575024` / `0.581863` / `0.0713632` | `fw_msd=[0.0684556, 0.0810753, 0.0589493, 0.0769726]` |
| `gxr_nz` / `gxr_max_l2` | `64` / `31.401` | All `64` ring slots populated cleanly |
| `dW_nan` / `dW_inf` / `v_nan` / `sq_nan` | `0` / `0` / `0` / `0` | Zero non-finite values |

---

## 9. Prediction-Level Contribution

Observed in `[DIAG_EXEC]` and `[DIAG_CONTRIB]`:
- **Head Activation & Perturbation:** `dx_nz = 599,606 / 599,607` (`dx = 0` on step `0`, nonzero on steps `1..599,606`), `dx_l2_mean = 0.28636`, `dx_l2_max = 0.885203`, `pmin = 2.30125e-24`, `pmax = 1`, `sum_err = 5.72879e-07`, `head_nan = 0`, `head_inf = 0`.
- **Static vs Adapted Head Divergence:** `first_div = 1` (read step index `0` had `dW=0`; step `1` onward diverged immediately after byte `1`'s `fw_update`), `diff1e6 = 594,800` (`99.20%`), `diff1e4 = 551,083` (`91.91%`), `head_max_diff = 0.997904`.
- **`FwRow` vs `TF1` Byte Row:** `fw_tf1_diff = 599,607 / 599,607`, `row_l1_mean = 0.135001`, `row_l1_max = 1.99624`, `fwrow_floor_hits = 71,547,525` (`1e-6f` floor hits across `599,607 × 208 = 124,718,256` entries), `fwrow_nan = 0`.
- **Downstream Predictor Inputs:**
  - `fw_slot_output`: `4,650,453 / 4,798,224` (`96.92%`) nonzero, `4,616,516` differing from `tf1_slot_output`.
  - Layer-0 slot `561` (`fw_idx=561`, `n0=20`, `aux_sz=1`, `tf1_idx=559`): `4,798,127 / 4,798,224` (`99.998%`) nonzero, `l0_mean_abs = 6.90532` (vs `R1`'s `1 / 4,798,224`, `mean_abs = 2.87886e-06`).
  - Layer-1 slot `22` (`s1_fw_idx=22`, `bitl_s1=35`): `2,331,438 / 2,331,534` (`99.996%`) nonzero, `s1_mean_abs = 3.16951` (vs `R1`'s `1 / 2,331,505`, `mean_abs = 5.23528e-06`).
  - `MxsBayMix` (`s4` = TF1, FW, PPMd, fxcm): `2,331,534` calls, `s4_mean = [3.0373, 3.16951, 1.87779, 2.1556]` (FW logit magnitude slightly above TF1 `3.0373`), `bay_z_mean = 3.20737`, final `Bay::pk = [0.678711, 0.358398, 0.616211, 0.654698]`, `Bay::w = 0.324845`.

---

## 10. Final `p32` Divergence

Comparing `r1_enc.p32` vs `r2_enc.p32` across all **`4,619,573`** coded bit probabilities (`18,478,292` B each):
- **Total Differing `p32` Values:** **`4,424,154 / 4,619,573` (`95.77%`)** (vs `87.94%` on `100KB`).
- **Magnitude Across Coded Bits:** `max_abs_delta_u32 = 3,420,258,304`, `mean_abs_delta_u32_all = 23,507,846.74`, `mean_abs_delta_u32_diff = 24,546,210.21`.
- **Startup vs Learned Divergence Distinction (`first_diff_bit = 7`):**
  - Coded bits **`0..6`** are **bit-for-bit identical** (`0` differences) between `R1` and `R2`.
  - Coded bit **`7`** (`r1_p32=2,104,164,352`, `r2_p32=2,060,648,448`, `delta=-43,515,904`) is the **startup / zero-weight transition** on byte `1` (`first 16 WRT bytes: 07 80 80 bd 84 c0 ...`): after byte `0` completes (`step 0`), `fw_dW == 0` and `fw_dx == 0`, so `fw_head()` produces the un-updated TF1 distribution (`1e-6` floored), yet `R2`'s `FwSetRow()` passes it into `fw_slot_` while `R1` passes `FwSetOff()` (`0.5`). Thus bit `7` (and byte `1`, bits `7..13` — note bit `14` matches) reflects **slot activation at initialization (`fw_t = 0`), NOT learned contribution**.
  - Genuine **learned divergence** begins immediately after **byte `1`**, when `fw_update(token_1)` executes its first online update (`fw_t: 0 -> 1`) and `fw_head` diverges at **`first_div = 1`** (`step 1`), propagating learned weight adjustments into byte `2+` and sustaining the `95.77%` probability shift across the rest of the 1MB stream.

---

## 11. Encoder/Decoder Synchronization

Exact field-by-field parity verified between `diag_comp` and `diag_dec` for both `R1` and `R2` (`0` diffs across all fields in `DIAG_INIT` modulo `mode`, `DIAG_EXEC`, `DIAG_TF1`, `DIAG_LEARN`, `DIAG_CONTRIB`, `DIAG_SYNC_ISO`):

| Sync Invariant | `R1` (`enc` == `dec`) | `R2` (`enc` == `dec`) | Status |
|---|---|---|---|
| `coded_bits` / `forced_bits` / `total_bits` | `4,619,573` / `178,651` / `4,798,224` | `4,619,573` / `178,651` / `4,798,224` | Exact |
| `byte_updates` / `wrt_bytes` | `599,778` / `599,778` | `599,778` / `599,778` | Exact |
| `wrt` SHA-256 | `fa663ba0994b63b6c99fdb280f3793f913a4bd3b6d576754c779457dfbe076c9` | Identical (`enc`=`dec`, `R1`=`R2`) | Exact |
| `p32_fnv1a` | `78dc258d3856ebe4` == `78dc258d3856ebe4` | `0bb56490bd977258` == `0bb56490bd977258` | Exact |
| `.p32` Binary SHA-256 (`18,478,292` B) | `3bbfb2b7...ffa25d94` == `3bbfb2b7...ffa25d94` | `6fa03c40...70ef69f` == `6fa03c40...70ef69f` | Exact |
| `.trace` SHA-256 (`343` lines) | `93a7a366...a69cfaf` (`54,284` B) == | `10dd36fe...1675b2` (`67,758` B) == | Exact |
| `opt_fw_upd` / `end_fw_t` / `end_fw_u` | `0` / `0` / `0` | `599,606` / `599,606` / `599,606` | Exact |

---

## 12. Article-Boundary Behavior

All **`171` `doc_break`** transitions (plus `1` initial byte-`0` `begin_article()`, `ba_tok1=1`, `piece_cuts=0`, `teilb=0`) were recorded verbatim in `r2_enc.trace` and `r2_dec.trace`:
- On every single `DOC_BREAK` (`seq=1..171`), `fw_upd=1` updated the preceding step, `opt->begin_article()` cleared KDA (`kstNZ`: `~689,182..689,372` -> `0`) and KV index (`t` -> `0`, `kv_ok=1`, `kv_clr_viol=0` across all `171` breaks), and `upd_on_tok0=0` confirmed no spurious post-break update before resuming read rows (`NEXT_AFTER_BREAK`: `probs_tf=1, fw_have=1, t=1`).
- Across `171` boundaries, `fw_ret_viol=0` (`fw_t`, `fw_u`, `pending_cols`, `matL2`, `effL2`, `v_sum`, `sq_sum` invariant pre vs post `begin_article()`). `matL2` progressed monotonically (`0.444809` at break 1 -> `1.55401` at break 50 -> `1.86966` at break 100 -> `2.4302` at break 171 -> `2.44146` at EOF).
- **Precision Note on Equality Scope:** Complete multi-megabyte optimizer buffers (`fw_dW`, `fw_v`, `fw_sq`, `fw_pt`, `fw_pc`, `fw_gxr`) were **not** individually hashed at each boundary; boundary persistence rests on (a) source-level proof (`TransformerOptImpl::begin()` never writes FastWeights buffers), (b) aggregate snapshot invariants (`fw_ok=1` comparing scalars + L2/sum aggregates before and after `begin_article()`), and (c) exact encoder/decoder `.p32` parity and `cmp -s` roundtrip across all `171` articles.

---

## 13. Exact Roundtrip and Determinism

- All four decompression runs (`r1_diag_dec`, `r1_clean_dec`, `r2_diag_dec`, `r2_clean_dec`) plus `smoke_r2_diag` returned exit code `0`, wrote exact `1,000,000` B outputs with `SHA-256 = 369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad`, and passed `cmp -s` (`0`).
- Repeated clean production runs (`comp1` vs `comp2`) yielded identical SHA-256 digests (`6556e806...b4b2` for `R1`; `614931de...5556` for `R2`).

---

## 14. R1/R2 Archive Comparison

| Comparison | `100KB` (`Task 012C1`) | `1MB` (`Task 012C2`) | Notes |
|---|---:|---:|---|
| Input Bytes | `100,000` B | `1,000,000` B | `10.0×` |
| Post-WRT/IP Bytes (`R1` = `R2`) | `55,608` B | `599,778` B | `fa663ba0...076c9` |
| `R1` Archive Bytes | `13,327` B (`1.066160` bpb) | `120,039` B (`0.960312` bpb) | Historical match |
| `R2` Archive Bytes | `13,280` B (`1.062400` bpb) | `119,665` B (`0.957320` bpb) | Consistent win |
| **`R2 - R1` Byte Delta** | **`-47` B** | **`-374` B** | **`7.96×` larger absolute gain** |
| **Percentage Change** | **`-0.3527%`** | **`-0.3116%`** | Persistent `~0.31%` gain |
| **Raw bpb Delta** | **`-0.003760` bpb** | **`-0.002992` bpb** | Within `R2` isolated harness |

Interpretation: FastWeights' net compression benefit persisted stably on `1MB` (`-374` B, `-0.002992` raw bpb), with higher `fw_dW` norm (`2.44` vs `1.41`), larger residual perturbation (`dx_l2_mean = 0.286` vs `0.216`), and higher `p32` shift rate (`95.77%` vs `87.94%`). This remains an isolated Stage-2 gain without `BITLSTM` or `SEMCACHE` consumers and is not claimed as a general breakthrough.

---

## 15. Runtime and Memory Results

Measured strictly serially with `/usr/bin/time -v`:

| Run ID | Cfg | Variant | Mode | RC | Out (B) | Wall (s) | User (s) | Sys (s) | CPU | Peak RSS (KiB) | MajFlt | MinFlt | FS In | Swaps |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `smoke_r2_enc` | R2 | diag | `-c` | 0 | 119,665 | 689.10 | 661.55 | 28.00 | 100% | 5,533,208 | 0 | 2,698,938 | 0 | 0 |
| `smoke_r2_dec` | R2 | diag | `-d` | 0 | 1,000,000 | 473.20 | 443.50 | 29.57 | 99% | 5,535,552 | 0 | 2,697,015 | 0 | 0 |
| `r1_clean_comp1` | R1 | prod | `-c` | 0 | 120,039 | 345.18 | 328.06 | 17.31 | 100% | 5,533,736 | 0 | 2,698,861 | 0 | 0 |
| `r1_diag_comp` | R1 | diag | `-c` | 0 | 120,039 | 384.12 | 368.27 | 16.41 | 100% | 5,532,972 | 0 | 2,698,701 | 0 | 0 |
| `r1_diag_dec` | R1 | diag | `-d` | 0 | 1,000,000 | 376.06 | 359.50 | 16.44 | 99% | 5,535,420 | 0 | 2,696,868 | 0 | 0 |
| `r1_clean_comp2` | R1 | prod | `-c` | 0 | 120,039 | 392.10 | 375.72 | 15.50 | 99% | 5,533,356 | 0 | 2,698,946 | 0 | 0 |
| `r1_clean_dec` | R1 | prod | `-d` | 0 | 1,000,000 | 397.86 | 382.23 | 14.97 | 99% | 5,536,000 | 0 | 2,697,017 | 0 | 0 |
| `r2_clean_comp1` | R2 | prod | `-c` | 0 | 119,665 | 431.33 | 416.66 | 14.92 | 100% | 5,532,968 | 0 | 2,698,618 | 0 | 0 |
| `r2_diag_comp` | R2 | diag | `-c` | 0 | 119,665 | 450.17 | 433.01 | 17.27 | 100% | 5,533,040 | 0 | 2,698,937 | 0 | 0 |
| `r2_diag_dec` | R2 | diag | `-d` | 0 | 1,000,000 | 521.66 | 499.25 | 22.93 | 100% | 5,535,612 | 0 | 2,696,793 | 0 | 0 |
| `r2_clean_comp2` | R2 | prod | `-c` | 0 | 119,665 | 450.88 | 427.39 | 21.78 | 99% | 5,533,096 | 0 | 2,698,687 | 0 | 0 |
| `r2_clean_dec` | R2 | prod | `-d` | 0 | 1,000,000 | 445.97 | 422.71 | 23.20 | 99% | 5,535,660 | 0 | 2,696,705 | 0 | 0 |

Observations:
- **Zero major faults (`majflt=0`), zero `fs_inputs`, and zero `Swaps`** across all `12` 1MB executions.
- **Peak RSS:** `~5,533–5,536 MiB` (`5.28 GiB`) on both `R1` and `R2`, well below the `8 GiB` cap (`R2` adds negligible RSS because `R1` already allocates `spool`'s `fw_dW`).
- **Clean Production Wall Time:** Mean `R1` `-c` was `368.64 s` (`6.14 min`) vs mean `R2` `-c` `441.11 s` (`7.35 min`, **`+19.66%` / `+72.47 s`**). Notice `smoke_r2_enc` (`689.10 s`) vs `r2_diag_comp` (`450.17 s`) reflects WSL host variance; linear time extrapolations from `100KB` or `1MB` are not treated as fixed runtime guarantees for larger fixtures.

---

## 16. Isolation Checks

Observed in `[DIAG_SYNC_ISO]` across all diagnostic runs (`R1 enc/dec`, `R2 enc/dec`, `smoke enc/dec`):
- `BITLSTM`: `iso_bitl_adj = 0`, `iso_bitl_obs = 0`, `iso_bb_bitl = 0`.
- `SEMCACHE`: `iso_sem_calls = 4,619,573` (early-return no-op), `iso_sem_ov = 0`, `iso_sem_lrn = 0`, `iso_sem_prd = 0`, `iso_sem_bs = 0`.
- `Gate / Prompt / Z3`: `iso_gate_msk = 0`, `iso_gate_nofeed = 0`, `iso_z3 = 0`, `iso_prompt = 0`.
- Protected workspaces (`/root/cmix-neif-2.0-src/`, Stage 0, Stage 1, Stage 2) remain unmodified.

---

## 17. Limitations and Unresolved Issues

1. **Isolated Subsystems:** Because `BITLSTM` (`MlAppend() o[0]`) and `SEMCACHE` (`Treff`/`SemUt`) remain disabled in Stage 2 (`R2`), this experiment measures FastWeights only through Layer 0 (`561`), Layer 1 (`22`), and `MxsBayMix` (`s4[1]`); cross-subsystem interactions with `BITLSTM`/`SEMCACHE` remain unmeasured until Stages 3–4.
2. **Aggregate Boundary Hashing:** As noted in Section 12, `DOC_BREAK` diagnostics verify `fw_ok=1` via scalar counters and L2/sum aggregates rather than full raw byte digests of `fw_dW`/`fw_v`/`fw_sq`/`fw_pt`/`fw_pc`/`fw_gxr`.
3. **Host Runtime Variance:** Individual `1MB` runs varied between ~`431 s` and ~`689 s` (`R2`), making exact multi-hour wall-time estimates for `10MB+` uncertain without dedicated per-stage monitoring.
4. **Scope Restriction:** Larger corpora (`10MB`, `100MB`, `enwik9`, `comp9 -e`) were not run per Task Order `012C2`.

---

## 18. Final Verdict

**Verdict: `PASS — 1MB FUNCTIONAL VALIDATION`**

**Recommendation on Next Experiment:** **Recommended / Justified** — the evidence supports authorizing the next larger controlled experiment (e.g., `Task Order 012D` / `10MB` Stage-2 evaluation, or advancing according to roadmap while maintaining strict single-process serialization, RSS `< 8 GiB` gates, and explicit review approval before execution). Do not start `10MB` or Task Order `012D` without explicit task authorization.
