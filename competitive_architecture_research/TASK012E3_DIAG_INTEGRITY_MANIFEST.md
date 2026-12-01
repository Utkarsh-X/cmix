# TASK012E3-DIAG — INTEGRITY MANIFEST

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `012E3-DIAG` — Stage 3 `BITLSTM` Diagnostic Attribution  
**Diagnostic Workspace (WSL):** `/root/cmix-neif-2.0-neural-stage3-diagnostics/`  
**Validation Directory (WSL):** `/root/cmix-neif-2.0-neural-stage3-diagnostics-validation/`  
**Mirror Directory (Windows):** `E:\compress\competitive_architecture_research\`  
**Verdict:** `PASS — DIAGNOSTIC ATTRIBUTION ESTABLISHED`

---

## 1. Upstream & Stage-3 Workspace Immutability

- **Pinned Upstream (`/root/cmix-neif-2.0-src/`):** Commit `35d1957a5074db802fc134126afc77b76d931761`, tree `0084a8876b81e7eac41903337dbb8b4762f0e6c7`, `git status -s = ""` (verified before and after).
- **Stage-3 Production Workspace (`/root/cmix-neif-2.0-neural-stage3/`):** Untouched throughout; `git status -s` length `409` B, `SHA-256 = 7d1b4812adc29d568a1853191907dc66862828c6a18293d9206b6d40879c2271` (identical pre- and post-diagnostics).
- **Pre-Edit Stage-3 Source Hashes (Recorded Before Diagnostic Patching):**
  - `makefile`: `ada04b95618a6fd28665d16b6c52764a641097145482d7bdee50abd9c71addaa`
  - `src/transformer.h`: `577a2deedeb5b859f611108812966b18eedadee67095e20b0a9948909926bf8d`
  - `src/bit_head.h`: `7b9a9e6596124d6abd82d69ed4037f00c6fde44644de4c047a373b315b06d6a0`
  - `src/bit_head.cpp`: `d682c3e479ae5ecf0a8f13240c71a80ef33d59b8f49f23dd169d7eb399714a92`
  - `src/coder/encoder.cpp`: `b8cc117794a7e4c0febbea948c765f13898977102314e7f08845a8fb533d7d0b`
  - `src/coder/decoder.cpp`: `abea79174b386738cdc31919e68be97c32538e3524a1fac268d977e317c15e56`
  - `src/runner.cpp`: `3c74d9bb01fbbcf8c7157bde0016d537eb5aaf490502ca32e24bf2b2c0da6344`
  - `src/predictor.cpp` (unchanged in diagnostics): `90b3ff9798dba3d3a31831d8737f69962d3ca45bb13733adeb4ad246a0fa2405`

---

## 2. Clean Production, Diagnostic Binaries, Patch & Shared Assets

| Artifact | Path | Size (B) | SHA-256 |
|---|---|---:|---|
| Clean Stage-3 `R2` Binary | `/root/cmix-neif-2.0-neural-stage3/cmix_neural_r2` | `444,344` | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` |
| Clean Stage-3 `R3` Binary | `/root/cmix-neif-2.0-neural-stage3/cmix_neural_r3` | `499,896` | `118b1afd3f567e272c5dda5ab82e660b50b778ffebc0f40cdae60170e5715604` |
| Diagnostic `R2D` Binary | `/root/cmix-neif-2.0-neural-stage3-diagnostics/cmix_neural_r2d` | `454,008` | `b8883ff47fc0f926337714d9d4e16f8b132129894713f4b5de239a6a65e25092` |
| Diagnostic `R3D` Binary | `/root/cmix-neif-2.0-neural-stage3-diagnostics/cmix_neural_r3d` | `513,272` | `830e5df1521f979f2747e5613898f421f03ae218d31fcd286d37855d2788bc7b` |
| Diagnostic Incremental Patch | `/root/cmix-neif-2.0-neural-stage3-diagnostics-validation/neural_bitlstm_diagnostics.patch` | `51,140` | `004a8cb360f8ecadfe19b446d9cdb928dd0ba35b4658818af94b77f5c58bfbe1` |
| `R2D` Build Log | `/root/cmix-neif-2.0-neural-stage3-diagnostics-validation/build_logs/build_r2d.log` | `33,909` | `e51603a8022ac702e3d9540afcd8b90dd19b5be4d90e34eb09f73230e10925a8` |
| `R3D` Build Log | `/root/cmix-neif-2.0-neural-stage3-diagnostics-validation/build_logs/build_r3d.log` | `34,061` | `aeea2d7c9c3459e67610fea8870b18fe54e856797bec3b57ad52210c4c385b9c` |
| `100KB` Fixture | `/root/benchmark/enwik8_100kb.dat` | `100,000` | `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` |
| `1MB` Fixture | `/root/benchmark/enwik8_1mb.dat` | `1,000,000` | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` |
| Dictionary | `/root/cmix-neif-2.0-src/dictionary/english.dic` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| TF1 Frozen Weights (`.c5`) | `/root/cmix-neif-2.0-neural-stage3/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |

---

## 3. Top-Level Deliverables & Control Records

| File | Path (WSL `/root/cmix-neif-2.0-neural-stage3-diagnostics-validation/`) | Size (B) | SHA-256 |
|---|---|---:|---|
| Attribution Report | `TASK012E3_DIAG_BITLSTM_PREDICTION_ATTRIBUTION.md` | `36,963` | `74d86c1f259fdcef7fc400e358545225196717190f2d15a58f0b3a930ba41f3e` |
| Raw Results CSV | `TASK012E3_DIAG_RAW_RESULTS.csv` | `3,597` | `ffe1ab306cf66eb708435e3fc7bc69ef84a857b2e9f03ff175f23df2b1d287fc` |
| Feature Stats CSV | `TASK012E3_DIAG_FEATURE_STATS.csv` | `64,951` | `5718ea8e46fe1423dd058e79b5291e1234d9f8daa36696b8720c6e6bc513c4b1` |
| Probability Comparison CSV | `TASK012E3_DIAG_PROBABILITY_COMPARISON.csv` | `20,191` | `3856b2395def3a4f8db34b1d42b8a9b993641ff1d722241c68a8979b66d9f0bb` |
| Monitored Runner Script | `results_012e3_diag/run_012e3_diag.py` | `21,489` | `496de340623edf0ddc8182ac0b86d58cc19b3b675e6ef4879ea1449ca01abca5` |
| `100KB` Phase Log | `results_012e3_diag/phase_100kb.log` | `1,378` | `5fe7abac41f5ae618628cff49841f745fe50b3404f4145a19a13d14c62ffafee` |
| `1MB` Phase Log | `results_012e3_diag/phase_1mb.log` | `1,362` | `5804914367f094bdbf9fe1f5400659576fdbc132e804f69257db29e0accf56ff` |
| Aggregated Trace Analysis JSON | `results_012e3_diag/TASK012E3_DIAG_ANALYSIS.json` | `81,892` | `29fe00457d1554e472a1543e4062198de106364edca1957c5bbc57d4d3c09400` |
| Integrity Manifest | `TASK012E3_DIAG_INTEGRITY_MANIFEST.md` | — | *(this file; mirrored identically in WSL & Windows)* |

---

## 4. Eight-Run Diagnostic Artifacts (`/root/cmix-neif-2.0-neural-stage3-diagnostics-validation/results_012e3_diag/<run>/`)

### 4.x `100kb_r2d_comp`

| Artifact | Size (B) | SHA-256 |
|---|---:|---|
| `.dict` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| `100kb_r2d.cmix` | `13,280` | `6d42c4b8ac3ec02acd24f261a03b642a84190402e7c4d0169c45e3d0c7df7966` |
| `diag_block_hashes.csv` | `385` | `ab6a89e8c5eb128c2b76af76fa047acdd6616c4bdad05c24b1f8ca0ea661597d` |
| `diag_features.csv` | `1,451` | `b0034dd121642101c3c861085567fbae8756ee15efdf03cefc8aa76912c47cb7` |
| `diag_summary.json` | `3,542` | `60207110d1a80e4a6d75df0aed725d8c5fe217d72cbefb79da1b1b97a3e0f44f` |
| `diag_trace_base_p16.bin` | `866,220` | `ee06bb582980c614e226b300735db36d5ba5fd538afcdffdc33aaa8c78fce0c5` |
| `diag_trace_bits.bin` | `433,110` | `ab62a56ddb4119f06f753ac3f1db14900cfb4e44868aadd1f168480723b88f4e` |
| `diag_trace_byte_pos.bin` | `1,732,440` | `5d856ed39e4e855597f01b13f83ae3d6f54190c8f76f839b788317d62ebd3caf` |
| `diag_trace_p32.bin` | `1,732,440` | `7dc9917f69547b0678d1e6b4f40cd9c870ba83f71f823f11d405566034e64c90` |
| `mem_timeline.csv` | `10,946` | `44f6cbb342337771ea6d17f51baeceeac0729b5b8d99c9c1ed64b3c217e75694` |
| `run_summary.json` | `8,334` | `f399ad2040b85e945346e8d706e00e4614ef8272f117c9bee10961830c876941` |
| `smaps_snapshots.json` | `32,432` | `866a4fb0102e6e6b235ac9a5344cb1047db427d0e998f39d99c202abd471272e` |
| `stderr.txt` | `0` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `stdout.txt` | `72` | `a58f3402f97f096d0cc31a948e89d9e842fddd44dc2dbee2bcff9dfd74d4c69e` |
| `time_v.txt` | `979` | `afec898400d1a1683692dd581ab7c32fd28d2cfdb4c733f0934bef7df1f079ad` |
| `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |

### 4.x `100kb_r3d_comp`

| Artifact | Size (B) | SHA-256 |
|---|---:|---|
| `.dict` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| `100kb_r3d.cmix` | `13,317` | `25fea763aa72a394d364523c1a40b6025eafacd0163e3a37ffcf4adcd29c7414` |
| `diag_block_hashes.csv` | `385` | `cc7f9f0148df2d83986b74b891259db6dd92c26308f658812ed731918959199a` |
| `diag_features.csv` | `4,714` | `95fe1397f3af71f45b36534e9ad3e1d3024ffc877ce6ed26b66d33a77acc90bc` |
| `diag_summary.json` | `4,178` | `8ede9f44b89f68fa5ef8a07d9cb7340b03ec2bd6f0ee20e03671fe962aea7716` |
| `diag_trace_base_p16.bin` | `866,220` | `ee06bb582980c614e226b300735db36d5ba5fd538afcdffdc33aaa8c78fce0c5` |
| `diag_trace_bits.bin` | `433,110` | `ab62a56ddb4119f06f753ac3f1db14900cfb4e44868aadd1f168480723b88f4e` |
| `diag_trace_byte_pos.bin` | `1,732,440` | `5d856ed39e4e855597f01b13f83ae3d6f54190c8f76f839b788317d62ebd3caf` |
| `diag_trace_p32.bin` | `1,732,440` | `d3814e0409de7ad48dee08cccd9ae1df6fa272336b554c6eef82e7a607967ddf` |
| `mem_timeline.csv` | `10,643` | `5305c139b6690ee17b2ea801c9a31dffc0335574199b91c96ea3690185590833` |
| `run_summary.json` | `8,970` | `77947f05300956ff04ec5bad8a3a7302e00f49bfe713bf5487e590c192fde7f3` |
| `smaps_snapshots.json` | `28,223` | `bfa5c8247035bd532660f3a64aa3e734e5d02010f07c8320ae8af6b7fcf6bb60` |
| `stderr.txt` | `0` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `stdout.txt` | `72` | `d87a7879504d10ff05184cfe21ad63fbd65c2d6a834e2d096515d31985f136c7` |
| `time_v.txt` | `979` | `ed6a0b98a083a1859cb2cdda7f98d6c37ed666e3b8b3f6037d6c193f8ffc4a08` |
| `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |

### 4.x `100kb_r2d_dec`

| Artifact | Size (B) | SHA-256 |
|---|---:|---|
| `.dict` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| `100kb_r2d_restored.dat` | `100,000` | `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` |
| `diag_block_hashes.csv` | `385` | `ab6a89e8c5eb128c2b76af76fa047acdd6616c4bdad05c24b1f8ca0ea661597d` |
| `diag_features.csv` | `1,451` | `b0034dd121642101c3c861085567fbae8756ee15efdf03cefc8aa76912c47cb7` |
| `diag_summary.json` | `3,544` | `1700578652411d2922b299dc9a892d0c4a1cf0569c19a0d860b0a332ee9beba9` |
| `diag_trace_base_p16.bin` | `866,220` | `ee06bb582980c614e226b300735db36d5ba5fd538afcdffdc33aaa8c78fce0c5` |
| `diag_trace_bits.bin` | `433,110` | `ab62a56ddb4119f06f753ac3f1db14900cfb4e44868aadd1f168480723b88f4e` |
| `diag_trace_byte_pos.bin` | `1,732,440` | `5d856ed39e4e855597f01b13f83ae3d6f54190c8f76f839b788317d62ebd3caf` |
| `diag_trace_p32.bin` | `1,732,440` | `7dc9917f69547b0678d1e6b4f40cd9c870ba83f71f823f11d405566034e64c90` |
| `mem_timeline.csv` | `10,566` | `00ccdb5fb8bc64d6c0c261c7290f4997dc19b8e26400224b35d31a2ff2f3ea04` |
| `run_summary.json` | `8,343` | `fdbca5312fa0e7ecde2ed7a99ca366754a109e309e3135879ee49d0c4fc3b992` |
| `smaps_snapshots.json` | `24,807` | `0c6b124c4a1cef8f8215e62bfb1e273d8639046fd0d564cb2cbd5b6fc03ff562` |
| `stderr.txt` | `0` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `stdout.txt` | `72` | `9d169a7ea436fd1bca19d53062cb8ff812c647baaf549f1c5a1b1ae9691b0756` |
| `time_v.txt` | `1,058` | `487875d6d9248b9a8052bb7e44531df1917950ba012b67c2999623dec1d70498` |
| `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |

### 4.x `100kb_r3d_dec`

| Artifact | Size (B) | SHA-256 |
|---|---:|---|
| `.dict` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| `100kb_r3d_restored.dat` | `100,000` | `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` |
| `diag_block_hashes.csv` | `385` | `cc7f9f0148df2d83986b74b891259db6dd92c26308f658812ed731918959199a` |
| `diag_features.csv` | `4,714` | `95fe1397f3af71f45b36534e9ad3e1d3024ffc877ce6ed26b66d33a77acc90bc` |
| `diag_summary.json` | `4,180` | `7d14e171bce59f7333a319cad4e9faee87c96a497e751247d379f9ff8f5432ab` |
| `diag_trace_base_p16.bin` | `866,220` | `ee06bb582980c614e226b300735db36d5ba5fd538afcdffdc33aaa8c78fce0c5` |
| `diag_trace_bits.bin` | `433,110` | `ab62a56ddb4119f06f753ac3f1db14900cfb4e44868aadd1f168480723b88f4e` |
| `diag_trace_byte_pos.bin` | `1,732,440` | `5d856ed39e4e855597f01b13f83ae3d6f54190c8f76f839b788317d62ebd3caf` |
| `diag_trace_p32.bin` | `1,732,440` | `d3814e0409de7ad48dee08cccd9ae1df6fa272336b554c6eef82e7a607967ddf` |
| `mem_timeline.csv` | `10,991` | `14d0268a36cb41ad8fd87ca30c557ac5211a794723f15ced103c2aa22149295d` |
| `run_summary.json` | `8,980` | `4baae6db1744c445b7c34ef8312416edff76970568d9ac3a816ffef73c0d245b` |
| `smaps_snapshots.json` | `30,672` | `a309b679807eb22e5e5df9ea0b37b9a0615a28b1a3db40ca945053ab456f8d47` |
| `stderr.txt` | `0` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `stdout.txt` | `72` | `b3710e4996fecfc894cbe3a3a5663c6369fc023c4301e301ffcba0fd2a353f19` |
| `time_v.txt` | `1,059` | `4598291927b6bedba157dc55f20ff6015d9cc59bf71b1fec3178b83559a1afc2` |
| `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |

### 4.x `1mb_r2d_comp`

| Artifact | Size (B) | SHA-256 |
|---|---:|---|
| `.dict` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| `1mb_r2d.cmix` | `119,665` | `614931dea2ad3baf7d62c4c293e6a9ddfec04663f42343f36f03744104b35556` |
| `diag_block_hashes.csv` | `3,890` | `540babd19dc0042de31436b7ef1435885b41fa6ab0a5996868188b894a36652c` |
| `diag_features.csv` | `1,451` | `b0034dd121642101c3c861085567fbae8756ee15efdf03cefc8aa76912c47cb7` |
| `diag_summary.json` | `3,548` | `53cc300cc1fc2726b85031f565726ae61ad6ca417fdeb1514c613fc8d2df34e0` |
| `diag_trace_base_p16.bin` | `9,239,146` | `399658dd31937dca90913c6129c99b1c56bfc788d8e0a1f7668112938544386f` |
| `diag_trace_bits.bin` | `4,619,573` | `08c8bf6cf970cae1130350a1e8f2e9ff3c1909eb64dfc078cdfb0ca27bda3fc0` |
| `diag_trace_byte_pos.bin` | `18,478,292` | `2707da7321c08aa8e27208071083102ace6d0e128e38edda3683bc3996455793` |
| `diag_trace_p32.bin` | `18,478,292` | `6fa03c403b29b1f6188317be7f26cdd540c296eda811e94d0a286a47f70ef69f` |
| `mem_timeline.csv` | `67,896` | `2801e92e8ec503c23e0ace25b93bb4b5487bda66dd5c61d4460ad64f3f2cfcd5` |
| `run_summary.json` | `8,336` | `9ce67304cbbfc0ad757d9d24c5704df3a6fd6bac3c6c52ae6a5a96963fb60ee1` |
| `smaps_snapshots.json` | `38,133` | `3bfdb8e63d7ae79fccb18ae9b3eb8904b360947a3649e190a7a9e474298b9b97` |
| `stderr.txt` | `0` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `stdout.txt` | `75` | `139a4007910ee779d38ec0e8239bf60aff428401792ce1c2ce1ca52a4fdc2127` |
| `time_v.txt` | `977` | `1f12b90d5a171941d92180adf3926c16a0b730c4c4778db527a0dc6511f49623` |
| `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |

### 4.x `1mb_r3d_comp`

| Artifact | Size (B) | SHA-256 |
|---|---:|---|
| `.dict` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| `1mb_r3d.cmix` | `119,826` | `28c72fc5c60e09841145b8fbf71adf0c919f84cdb8b81ede10d87ec39e8f8ac9` |
| `diag_block_hashes.csv` | `3,890` | `685e577adc60cabf4b480b7c2e47e271d815839532d35fa7e0cb77cae24910cf` |
| `diag_features.csv` | `4,809` | `346b83531ff5a5bec6c95b1b25367c6c8fc5377fde4cc06fc06028c014e3d107` |
| `diag_summary.json` | `4,220` | `3009d3c703f0bbab30d700cb7c1ff4d9a4e47f4cc9d0f5e5956d711da2822129` |
| `diag_trace_base_p16.bin` | `9,239,146` | `399658dd31937dca90913c6129c99b1c56bfc788d8e0a1f7668112938544386f` |
| `diag_trace_bits.bin` | `4,619,573` | `08c8bf6cf970cae1130350a1e8f2e9ff3c1909eb64dfc078cdfb0ca27bda3fc0` |
| `diag_trace_byte_pos.bin` | `18,478,292` | `2707da7321c08aa8e27208071083102ace6d0e128e38edda3683bc3996455793` |
| `diag_trace_p32.bin` | `18,478,292` | `f58f459e314526cdbe0ce2c45a56f180f0a2c7f101fb677581c9ab3f4d94684b` |
| `mem_timeline.csv` | `75,349` | `1837b83e507d8ab0e184fd0d8379f7ee50e2fd660d9a825494ab38ece3c2c8b0` |
| `run_summary.json` | `9,007` | `2ee587d6f82d64ebb0e7f7dfe7cc95d576da569b0246a160bb61660be22506dc` |
| `smaps_snapshots.json` | `38,750` | `7fd8ce681e74dffa0bcd1e25dbf1fcade975d24d986ad6eeecb4c1142146de03` |
| `stderr.txt` | `0` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `stdout.txt` | `75` | `76e526dd4e7694a77e25c1c2377e29b2b4428468abff901317da5922d372d6ac` |
| `time_v.txt` | `976` | `745ff4c0052e62a5a1e58057ff81b2701f07a06d7a62258931cdd92362d5c98e` |
| `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |

### 4.x `1mb_r2d_dec`

| Artifact | Size (B) | SHA-256 |
|---|---:|---|
| `.dict` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| `1mb_r2d_restored.dat` | `1,000,000` | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` |
| `diag_block_hashes.csv` | `3,890` | `540babd19dc0042de31436b7ef1435885b41fa6ab0a5996868188b894a36652c` |
| `diag_features.csv` | `1,451` | `b0034dd121642101c3c861085567fbae8756ee15efdf03cefc8aa76912c47cb7` |
| `diag_summary.json` | `3,550` | `9bfa4558ce737fd90879508ec06b01d17f812b846cbb72ed7a5af1a5a0b175e8` |
| `diag_trace_base_p16.bin` | `9,239,146` | `399658dd31937dca90913c6129c99b1c56bfc788d8e0a1f7668112938544386f` |
| `diag_trace_bits.bin` | `4,619,573` | `08c8bf6cf970cae1130350a1e8f2e9ff3c1909eb64dfc078cdfb0ca27bda3fc0` |
| `diag_trace_byte_pos.bin` | `18,478,292` | `2707da7321c08aa8e27208071083102ace6d0e128e38edda3683bc3996455793` |
| `diag_trace_p32.bin` | `18,478,292` | `6fa03c403b29b1f6188317be7f26cdd540c296eda811e94d0a286a47f70ef69f` |
| `mem_timeline.csv` | `61,267` | `d13d3d718542217aac42e80a3f328025fd6773b27a2d5094e41aba4a09803591` |
| `run_summary.json` | `8,346` | `27cadf4e86016bff2097976957308b616ded6c9bb4f63886a1b8969d994626d0` |
| `smaps_snapshots.json` | `45,106` | `6431f30fd5941125148ae7b99f62d5ebacade1dc466f6012c40c9e466f8bf2d0` |
| `stderr.txt` | `0` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `stdout.txt` | `75` | `dbb0f682154696ab2916a1f6b1bee54f85b3b3c1ffebad820b481a30a58c2743` |
| `time_v.txt` | `1,054` | `ded53dc097614045de58cb29b0d148e25816e095bee80236ff769123ac00544e` |
| `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |

### 4.x `1mb_r3d_dec`

| Artifact | Size (B) | SHA-256 |
|---|---:|---|
| `.dict` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| `1mb_r3d_restored.dat` | `1,000,000` | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` |
| `diag_block_hashes.csv` | `3,890` | `685e577adc60cabf4b480b7c2e47e271d815839532d35fa7e0cb77cae24910cf` |
| `diag_features.csv` | `4,809` | `346b83531ff5a5bec6c95b1b25367c6c8fc5377fde4cc06fc06028c014e3d107` |
| `diag_summary.json` | `4,222` | `1209021dbfb5ef80e73f6bb116b1de38897d4ee0ba5d4433cc5b4702d3a6199d` |
| `diag_trace_base_p16.bin` | `9,239,146` | `399658dd31937dca90913c6129c99b1c56bfc788d8e0a1f7668112938544386f` |
| `diag_trace_bits.bin` | `4,619,573` | `08c8bf6cf970cae1130350a1e8f2e9ff3c1909eb64dfc078cdfb0ca27bda3fc0` |
| `diag_trace_byte_pos.bin` | `18,478,292` | `2707da7321c08aa8e27208071083102ace6d0e128e38edda3683bc3996455793` |
| `diag_trace_p32.bin` | `18,478,292` | `f58f459e314526cdbe0ce2c45a56f180f0a2c7f101fb677581c9ab3f4d94684b` |
| `mem_timeline.csv` | `58,855` | `fa07e6605e7ddf3c9bbdb5963f1dfca2fd8b7f81743b921f0f58dbfb02d1a419` |
| `run_summary.json` | `9,017` | `f4992836e2ee1649af84f401d471034293edf0df42c89420b7dcc0d20a609997` |
| `smaps_snapshots.json` | `42,269` | `8ce5d91e0ee354402ec3070c944bcb14850074a0b6e330ce011d18d965ced9c9` |
| `stderr.txt` | `0` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `stdout.txt` | `75` | `de662e9789f3bf5790cf65dae7ace2045f962bd43c705cab344f997aa3a54775` |
| `time_v.txt` | `1,053` | `553cb9e198b87ca25042eb725cc3c3fd1cc7b15b1b65f2ff0e3b28fd153d2760` |
| `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |

---

## 5. Transparency, Trace Parity & Boundary Confirmation

- **Instrumentation Transparency (`cmp -s` vs Clean Stage 3 Production):**
  - `100kb_r2d.cmix == r2_comp1.cmix`: `rc=0`, `13,280` B, `SHA-256 = 6d42c4b8ac3ec02acd24f261a03b642a84190402e7c4d0169c45e3d0c7df7966`.
  - `100kb_r3d.cmix == r3_comp1.cmix`: `rc=0`, `13,317` B, `SHA-256 = 25fea763aa72a394d364523c1a40b6025eafacd0163e3a37ffcf4adcd29c7414`.
  - `1mb_r2d.cmix == r2_comp1.cmix`: `rc=0`, `119,665` B, `SHA-256 = 614931dea2ad3baf7d62c4c293e6a9ddfec04663f42343f36f03744104b35556`.
  - `1mb_r3d.cmix == r3_comp1.cmix`: `rc=0`, `119,826` B, `SHA-256 = 28c72fc5c60e09841145b8fbf71adf0c919f84cdb8b81ede10d87ec39e8f8ac9`.
- **Encoder/Decoder Coder Trace Parity (`cmp -s`, `0` diffs):**
  - `100KB R2D`: `7dc9917f69547b0678d1e6b4f40cd9c870ba83f71f823f11d405566034e64c90` (`433,110` decisions)
  - `100KB R3D`: `d3814e0409de7ad48dee08cccd9ae1df6fa272336b554c6eef82e7a607967ddf` (`433,110` decisions)
  - `1MB R2D`: `6fa03c403b29b1f6188317be7f26cdd540c296eda811e94d0a286a47f70ef69f` (`4,619,573` decisions)
  - `1MB R3D`: `f58f459e314526cdbe0ce2c45a56f180f0a2c7f101fb677581c9ab3f4d94684b` (`4,619,573` decisions)
- **Strict Boundary Confirmation:** Production Stage-3 workspace remained isolated and untouched; SEMCACHE remained OFF; pretrained weights, mixer weights, and calibration were untouched; `-e` was never executed; and no `4MB`, `10MB`, or larger workload or Task `012E4` work was run.
