# TASK014B — Reproducibility Manifest

**Branch:** `exp/task014b-bitlstm-persistent` (fast-forward merged into `research/neif2-task012-history`)  
**Base Commit:** `c130294c82e5837742179f4585ccb91f7fa4a88b` (`research/neif2-task012-history`)  
**Final Merged Commit / Branch HEAD:** `8d9486b244e09a45f47a0645e79af513570aa85e` (`research/neif2-task012-history` == `origin/research/neif2-task012-history`, clean worktree)  
**CI Workflow Commit:** `de5ea23c9a22309c720f355d93b817ca8fc149ea` (`.github/workflows/neif2-benchmark.yml`)  
**Repository:** `Utkarsh-X/cmix` (`master` untouched: local `d093f0cae2017a62aaa4c9ba4ca493e16dda8591`, origin `17a3915ea7eb84d735ca46bb0d325f67f53d46c2`)  

---

## 1. Upstream & Corpus Digests

| Artifact | SHA-256 |
|---|---|
| `cmix-neif-2.0.tar.gz` | `62da32b97f9909ce5f2d4988a84e1b9cfbff4c9947538cbc6659a2915b024874` |
| `enwik8` (100,000,000 B) | `2b49720ec4d78c3c9fabaee6e4179a5e997302b3a70029f30f2d582218c024a8` |
| `enwik8_100k` (`100,000` B) | `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` |
| `enwik8_1m` (`1,000,000` B) | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` |
| `enwik8_10m` (`10,000,000` B) | `5985c81c39d927ae0e169625790ca4d9e7d1531270c8b09ad73176a375bb3d97` |
| `dictionary/english.dic` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |

---

## 2. Patch Stack Digests (Verified on CI)

| Patch | SHA-256 |
|---|---|
| `neural_harness.patch` | `48e991a96f4216ad3acaeb3ce66f2e5cbc2d6516ac4d2ade08b3cf9d6bb3b07d` |
| `neural_tf1_only.patch` | `25d6383b0c3b462eace94439b612da52532af967069822915886615988759695` |
| `neural_fastweights.patch` | `dc581b1104a3e7dc00ff596bfc2e15fa0636d5f8ccbfcc0245a5b41b7c4a2c22` |
| `neural_bitlstm.patch` | `674f7f6f297da38af8744fd1c2041bdb638eeff71953e1cd87bd69f8268d9344` |
| `neural_bitlstm_alpha05.patch` | `091eed8702721d25dc23401de3c4fdce472ab74c51d83339b8cd4834b095ee6a` |
| `ppmd_option3.patch` | `10e4c04afd4ac852fd2c9d138382eda2c7e818d7272bdc1942bfd7510ac299aa` |
| `neural_bitlstm_persist.patch` | `8f8c5d2119f92bca71bf9b7ea9da1cc237e6e56a1960bc6245fd52e4dacd2ab2` |

---

## 3. Remote CI Run URLs & Binary Digests

- **100 KB Smoke:** https://github.com/Utkarsh-X/cmix/actions/runs/47642842247
- **1 MB Comparison:** https://github.com/Utkarsh-X/cmix/actions/runs/47643155313
- **10 MB Primary Ablation (2 repeats + decode):** https://github.com/Utkarsh-X/cmix/actions/runs/47643162632
- **CI `opt3` binary SHA-256:** `4c326ee48f2f3633251261ecf3629471259e016ac0a9a9803e4de6c78bb4b578`
- **CI `opt3_bitl_persist` binary SHA-256:** `b613802a4a72da3520c2938710bb9309b4c88bfeed8646f4826b52a86b6cbec5`
