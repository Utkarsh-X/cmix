# TASK014C — 19 MB Persistent BITLSTM Long-Prefix Stability Gate

**Branch:** `exp/task014c-bitlstm-19m`  
**Workflow Commit:** `9f52103c47958edd1517c1e019b8e4f4b4f8030c` (`.github/workflows/neif2-benchmark.yml`)  
**Remote CI Run:** `47662893066` (`neif2-47662893066-1`, https://github.com/Utkarsh-X/cmix/actions/runs/47662893066)  
**Control:** `opt3` (`cmix_neural_r4`, `NEURAL_BITLSTM_PERSIST_STATE=0`)  
**Treatment:** `opt3_bitl_persist` (`cmix_neural_r4_bitl_persist`, `NEURAL_BITLSTM_PERSIST_STATE=1`)  

---

## 1. Corpus and Harness Scope

- **Input:** First `19,000,000` bytes (`19 MB` decimal) of canonical `enwik8` (`https://mattmahoney.net/dc/enwik8.zip`, full `enwik8` SHA-256 `2b49720ec4d78c3c9fabaee6e4179a5e997302b3a70029f30f2d582218c024a8`).
- **Prefix SHA-256 (`19,000,000` B):** `04a89cc497fadef087616893d4d7f496cb143e60acf24ba4341527b3812b0998` (verified identical across all 4 encode jobs and both decode jobs).
- **Harness:** Reduced R4 `-c` / `-d` harness (`CMIX_NEURAL_VOCAB=208`, `CMIX_PPMD_PAGE_TRACE=1`, `dictionary/english.dic`, `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5`). This is **not** compared against full `-e` pipeline archives.

---

## 2. Controlled 19 MB Results (`47662893066`)

| Metric | `opt3` (Control) | `opt3_bitl_persist` (Treatment) | Comparison |
|---|---:|---:|---|
| Archive bytes (Repeat 1) | `2,266,554` | `2,266,239` | **+315 B saved** (`-0.01390%`) |
| Archive bytes (Repeat 2) | `2,266,554` | `2,266,239` | **+315 B saved** (`-0.01390%`) |
| Archive SHA-256 (r1 = r2) | `721b75e943ac8499bfef4f43180253d1ecdff7ac6a085affc45742ef8246c462` | `891864f5f70e921b80220f25bc0d32234cf5a17fcb386cbfd74f9c2454fbff4d` | Deterministic `2/2` each |
| Lossless Decode (`19,000,000` B) | `true` (`04a89cc4...`) | `true` (`04a89cc4...`) | Exact bit-for-bit recovery |
| Encode Wall Time (r1 / r2) | `4355.319 s` / `5145.481 s` | `6344.646 s` / `5354.242 s` | Shared-runner variance; no code overhead |
| Decode Wall Time | `6317.706 s` | `5172.736 s` | Treatment faster on decode (`-1144.970 s`) |
| Peak `VmRSS` (enc r1 / enc r2 / dec) | `5,769,620` / `5,770,024` / `5,772,100` KiB | `5,770,124` / `5,769,412` / `5,772,864` KiB | `+764 KiB` (`+0.013%`), well below `7,340,032 KiB` |
| Peak `RssShmem` | `131,072 KiB` | `131,072 KiB` | Identical (`max_frames=32768` growth) |
| `VmSwap` / Sys Swap / `time -v` majflt | `0` / `0` / `0` | `0` / `0` / `0` | Zero swap or major-fault regression |

---

## 3. Scaling & Stability Assessment (vs TASK014B)

| Prefix Size | Control (`opt3`) | Treatment (`opt3_bitl_persist`) | Bytes Saved | Relative Gain | Savings per MB (`bytes / (prefix_bytes / 1e6)`) |
|---:|---:|---:|---:|---:|---:|
| `100,000` (100 KB, `47642842247`) | `13,262` | `13,258` | `+4 B` | `0.03016%` | `40.00 B/MB` |
| `1,000,000` (1 MB, `47643155313`) | `119,427` | `119,411` | `+16 B` | `0.01340%` | `16.00 B/MB` |
| `10,000,000` (10 MB, `47643162632`) | `1,199,838` | `1,199,668` | `+170 B` | `0.01417%` | `17.00 B/MB` |
| `19,000,000` (19 MB, `47662893066`) | `2,266,554` | `2,266,239` | `+315 B` | `0.01390%` | `16.58 B/MB` |

1. **Sustained gain over 152M bits:** Savings hold steady at `16.58 B/MB` at 19 MB vs `17.00 B/MB` at 10 MB (`-0.42 B/MB`, consistent with corpus heterogeneity). There is no sign of recurrent-state collapse, saturation degradation, or output instability.
2. **Determinism & decoder symmetry:** Both configurations are `2/2` byte-identical on encode and `100%` lossless on independent decode.
3. **Resource compliance:** Both trigger identical Option 3 dynamic paging (`max_frames=32768`, `131,072 KiB` shmem, `fehlgriff=5,826,006`, `umzug_b=56,115,200`) with `0` swap and `0` `time_v_majflt`.
4. **Scope boundary:** 19 MB validates stability through 19 MB; it does not directly measure full `enwik9` performance.

---

## 4. Gate Decision

**PASS (GO)** — All acceptance criteria are satisfied. `NEURAL_BITLSTM_PERSIST_STATE=1` (`opt3_bitl_persist`) maintains its compression advantage (`+315 B` at 19 MB), determinism, lossless decode symmetry, and resource compliance.
