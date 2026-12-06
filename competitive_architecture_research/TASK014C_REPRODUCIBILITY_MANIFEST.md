# TASK014C — Reproducibility Manifest

**Branch:** `exp/task014c-bitlstm-19m` (fast-forward merged into `research/neif2-task012-history`)  
**Base Commit:** `8d9486b244e09a45f47a0645e79af513570aa85e` (`research/neif2-task012-history`)  
**Reviewed Feature Commit:** `90168c414c0c52a106e1ccc2a2badfdf1200c3fb` (`exp/task014c-bitlstm-19m`)  
**Final Merged Commit / Branch HEAD:** `e8b2b3cd29d2e8ed123c518dbba67433e9011a62` (`research/neif2-task012-history` == `origin/research/neif2-task012-history`, clean worktree)  
**CI Workflow Commit:** `9f52103c47958edd1517c1e019b8e4f4b4f8030c` (`.github/workflows/neif2-benchmark.yml`)  
**Repository:** `Utkarsh-X/cmix` (`master` untouched: local `d093f0cae2017a62aaa4c9ba4ca493e16dda8591`, origin `17a3915ea7eb84d735ca46bb0d325f67f53d46c2`)  

---

## 1. Corpus & Upstream Digests

| Artifact | SHA-256 |
|---|---|
| `cmix-neif-2.0.tar.gz` | `62da32b97f9909ce5f2d4988a84e1b9cfbff4c9947538cbc6659a2915b024874` |
| `enwik8` (`100,000,000` B) | `2b49720ec4d78c3c9fabaee6e4179a5e997302b3a70029f30f2d582218c024a8` |
| `enwik8_19m` (`19,000,000` B prefix) | `04a89cc497fadef087616893d4d7f496cb143e60acf24ba4341527b3812b0998` |
| `dictionary/english.dic` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |

---

## 2. Patch Stack & Binary Digests (Verified on CI)

| Artifact | SHA-256 |
|---|---|
| `neural_harness.patch` | `48e991a96f4216ad3acaeb3ce66f2e5cbc2d6516ac4d2ade08b3cf9d6bb3b07d` |
| `neural_tf1_only.patch` | `25d6383b0c3b462eace94439b612da52532af967069822915886615988759695` |
| `neural_fastweights.patch` | `dc581b1104a3e7dc00ff596bfc2e15fa0636d5f8ccbfcc0245a5b41b7c4a2c22` |
| `neural_bitlstm.patch` | `674f7f6f297da38af8744fd1c2041bdb638eeff71953e1cd87bd69f8268d9344` |
| `neural_bitlstm_alpha05.patch` | `091eed8702721d25dc23401de3c4fdce472ab74c51d83339b8cd4834b095ee6a` |
| `ppmd_option3.patch` | `10e4c04afd4ac852fd2c9d138382eda2c7e818d7272bdc1942bfd7510ac299aa` |
| `neural_bitlstm_persist.patch` (LF / Git object & CI) | `8f8c5d2119f92bca71bf9b7ea9da1cc237e6e56a1960bc6245fd52e4dacd2ab2` |
| `cmix_neural_r4` (`opt3` CI binary) | `4c326ee48f2f3633251261ecf3629471259e016ac0a9a9803e4de6c78bb4b578` |
| `cmix_neural_r4_bitl_persist` (`opt3_bitl_persist` CI binary) | `b613802a4a72da3520c2938710bb9309b4c88bfeed8646f4826b52a86b6cbec5` |

---

## 3. Command Lines & Remote CI Run

- **Compiler:** `clang++-18` (`make CC=clang++-18 cmix_neural_r4` / `cmix_neural_r4_bitl_persist`)
- **Encode command:** `CMIX_NEURAL_VOCAB=208 CMIX_PPMD_PAGE_TRACE=1 /tmp/neif2-src/cmix_run_bin -c /tmp/neif2-src/dictionary/english.dic /tmp/enwik8_prefix.dat $WORKDIR/archive.cmix`
- **Decode command:** `CMIX_NEURAL_VOCAB=208 CMIX_PPMD_PAGE_TRACE=1 /tmp/neif2-src/cmix_run_bin -d /tmp/neif2-src/dictionary/english.dic /tmp/enc_in/archive.cmix $WORKDIR/restored.dat`
- **GitHub Actions Run:** `47662893066` (`neif2-47662893066-1`, https://github.com/Utkarsh-X/cmix/actions/runs/47662893066)
- **Raw Artifact Downloaded:** `aggregate-neif2-47662893066-1` (`aggregate_report.json`, `aggregate_summary.md`) and `enc-*` (`provenance.json`, `archive.cmix`)
