# TASK012E9 — 19 MB Fixture Provenance and Asset Verification

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK012E9` (Phases A & B)  
**Research Branch:** `research/neif2-task012-history` (starting HEAD `16a20f9b62d4bcd74e42e7f89903eeff56171e03`)  
**Worktree:** `E:\compress-neif2-task012-history`

---

## 1. 19 MB Fixture Provenance (`/root/benchmark/enwik8_19mb.dat`)

- **Canonical Source:** `E:\compress\corpora\enwik8\enwik8` (`/mnt/e/compress/corpora/enwik8/enwik8`, `100,000,000` bytes, SHA-256 `2b49720ec4d78c3c9fabaee6e4179a5e997302b3a70029f30f2d582218c024a8`)
- **Derived Fixture Path:** `/root/benchmark/enwik8_19mb.dat` *(retained externally outside Git)*
- **Exact Byte Count:** `19,000,000` bytes
- **Complete SHA-256:** `04a89cc497fadef087616893d4d7f496cb143e60acf24ba4341527b3812b0998`
- **Prefix Consistency Verified:**
  - First `16,000,000` bytes byte-identical to `/root/benchmark/enwik8_16mb.dat` (`34a534bfbe0b9c9ea5c57cb335a99f0125e8e7918e06af420e4505a348ac5ad8`)
  - First `10,000,000` bytes SHA-256 `5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97`

---

## 2. Verified Execution Assets & Hash Reconciliation

| Asset | Path | Size (Bytes) | Verified SHA-256 |
|---|---|---:|---|
| Option 3 Diag Binary | `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd-option3-diag/cmix_neural_r4` | `501,816` | `1652b63e257922512a85bc70b0c909f48727633289d6351e4b4935128830d7e4` |
| Option 3 Std Binary | `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd-option3/cmix_neural_r4` | `500,664` | `8187831db3dd1ddfd34b2b86eb406b2894b757bb2ff92b35a75713a6e0a8e63f` |
| Option 2 Control Binary | `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64/cmix_neural_r4` | `499,896` | `4d11f5b6914e435d1a7ab3a83cc8d0637ec84ccdd55f4ce57e170dc0049a2e1f` |
| E8 Fail-Closed Launcher | `competitive_architecture_research/scripts/neif2/launch_012e8_option3.py` | `4,978` | `3059191c8cd51eaf51c47c213a15cac2919ab2c4f379d0d14894b3afde170754` |
| E5B Monitor | `/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/monitor_012e5b/run_012e5_10mb_instrumented.py` | `19,000` | `2bed32c12655c78dbb16b037bc201bfff718a875aa703d4a52b008d76fada251` |
| Diag Trace Patch | `competitive_architecture_research/ppmd_option3_diag_trace.patch` | `5,552` | `50b7a582648d6cbf18e6f066708935d70068e9a0a15718687e3fb244b5778814` |
| Dictionary | `/root/cmix-neif-2.0-src/dictionary/english.dic` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| TF1 Weights | `.../weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |

**Transcription Reconciliation (Section 2):** The `TASK012E9` prompt listed `1652b63e257922512a85bc70b0c909f48727633289d6351e4b008d7e4` (56 hex chars, missing 8 chars `493512883` before `0d7e4`). The committed manifest (`RESEARCH_HISTORY_MANIFEST.md`), `TASK012E8_LIVE_RESIZE_VALIDATION_REPORT.md`, and the actual binary on disk all match the complete 64-character SHA-256 `1652b63e257922512a85bc70b0c909f48727633289d6351e4b4935128830d7e4`.
