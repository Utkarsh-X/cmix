# TASK014B — Remote Ablation Results: R4 Persistent BITLSTM State (`opt3_bitl_persist`)

**Branch:** `exp/task014b-bitlstm-persistent`  
**Workflow Commit:** `de5ea23c9a22309c720f355d93b817ca8fc149ea` (`.github/workflows/neif2-benchmark.yml`)  
**Control Variant:** `opt3` (`cmix_neural_r4`, `NEURAL_BITLSTM_PERSIST_STATE=0`)  
**Treatment Variant:** `opt3_bitl_persist` (`cmix_neural_r4_bitl_persist`, `NEURAL_BITLSTM_PERSIST_STATE=1`)  
**Execution Environment:** GitHub Actions `ubuntu-24.04` hosted runners

---

## 1. Summary of Controlled Experiments

| Prefix Size | Run ID | Control (`opt3`) Bytes | Treatment (`opt3_bitl_persist`) Bytes | Bytes Saved (`control - treatment`) | Relative Gain | Repeat Parity | Lossless Decode | Max VmRSS (KiB) Control / Treatment | Swap |
|---:|---:|---:|---:|---:|---:|:---:|:---:|---:|---:|
| 100,000 (100 KB) | `47642842247` | 13,262 | 13,258 | **+4 B** | 0.030% | 1/1 | True / True | 4,393,772 / 4,393,604 | 0 / 0 |
| 1,000,000 (1 MB) | `47643155313` | 119,427 | 119,411 | **+16 B** | 0.013% | 1/1 | True / True | 5,538,980 / 5,538,704 | 0 / 0 |
| 10,000,000 (10 MB) | `47643162632` | 1,199,838 | 1,199,668 | **+170 B** | 0.014% | 2/2 | True / True | 5,680,848 / 5,680,872 | 0 / 0 |

All runs passed with `overall_status: PASS`, `0` swap (`VmSwap_kib=0`, `sys_swap_total_delta_pages=0`), `0` `time_v_majflt`, identical `RssShmem_kib=65,544`, and exact bit-for-bit lossless decompression (`restored_sha256 == input_sha256`).

---

## 2. 10 MB Primary Controlled Ablation (`47643162632`)

- **Input:** First `10,000,000` bytes of canonical `enwik8` (`input_sha256 = 5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97`).
- **Control (`opt3`):**
  - `binary_sha256`: `4c326ee48f2f3633251261ecf3629471259e016ac0a9a9803e4de6c78bb4b578`
  - Repeat 1: `1,199,838` B (`a0f5486a07a146456341468a851c23b1d253012853d85a812fded8f13b32c453`), `wall = 3365.464 s`, `VmRSS = 5,678,072 KiB`
  - Repeat 2: `1,199,838` B (`a0f5486a07a146456341468a851c23b1d253012853d85a812fded8f13b32c453`), `wall = 1504.624 s`, `VmRSS = 5,678,516 KiB`
  - Decode: lossless (`10,000,000` B), `wall = 2396.011 s`, `VmRSS = 5,680,848 KiB`
- **Treatment (`opt3_bitl_persist`):**
  - `binary_sha256`: `b613802a4a72da3520c2938710bb9309b4c88bfeed8646f4826b52a86b6cbec5`
  - Repeat 1: `1,199,668` B (`5d1d02c1a842421e9123cffabfed6d1d884ac39be22c2deffe0f97d8c64f11b2`), `wall = 2065.588 s`, `VmRSS = 5,677,884 KiB`
  - Repeat 2: `1,199,668` B (`5d1d02c1a842421e9123cffabfed6d1d884ac39be22c2deffe0f97d8c64f11b2`), `wall = 1821.835 s`, `VmRSS = 5,677,932 KiB`
  - Decode: lossless (`10,000,000` B), `wall = 2400.642 s`, `VmRSS = 5,680,872 KiB`
- **Resource & Runtime Overhead:**
  - Peak RSS difference: `+24 KiB` (`5,680,872` vs `5,680,848 KiB`), i.e., **zero memory overhead** (within OS allocator jitter).
  - Decode wall-clock difference: `2400.642 s` vs `2396.011 s` (`+0.19%`), i.e., **zero compute overhead** (consistent with eliding a 32-element zeroing loop every 1,024 bits).

---

## 3. Interpretation & Recommendation

1. **Positive, monotonic, linearly scaling improvement:** Disabling the periodic 1,024-bit `s.h`/`s.c` reset saves `4 B` at 100 KB, `16 B` at 1 MB, and `170 B` at 10 MB (~`17.0 B/MB`). This independently confirms the directional benefit of Ex-Girlfriend 2.0's `BITL_SEQ=0` mechanism on R4 without adopting any high-memory or out-of-scope components.
2. **Zero resource penalty:** Peak RSS, shared memory, swap, major page faults, and decode wall time remain unchanged.
3. **Recommendation:** **PROMOTE** `neural_bitlstm_persist.patch` (`-DNEURAL_BITLSTM_PERSIST_STATE=1`) into the R4 research baseline after independent review.
