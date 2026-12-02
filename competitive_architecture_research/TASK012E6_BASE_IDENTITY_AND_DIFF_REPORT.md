# TASK012E6 — Base Identity and Diff Report

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK012E6`  
**Mode:** Read-only provenance verification and source diff audit  
**Base Worktree:** `E:\compress-neif2-task012-history` (`research/neif2-task012-history`)

---

## 1. Official Release & Canonical GitHub Identity

1. **Official Release Page (`https://marwoelk.de/cmix-neif-2.0/`):**
   - `SHA256SUMS` (`310` B):
     - `976bf2d309707ab555e0c92720da5508ff0e5e6b846fc7082234262b06767f82  comp9` (`4,042,564` B)
     - `88dd7087404122d010261e6855afd88875d34dde1f0539377d3e832fc0f6b3fd  archive9` (`89,346,392` B)
     - `9a6fe49c9473b80dfa1eda04afcb7cff51991111f5c15be5774826d752caddf7  entry.env` (`288` B)
     - `62da32b97f9909ce5f2d4988a84e1b9cfbff4c9947538cbc6659a2915b024874  cmix-neif-2.0.tar.gz` (`7,391,039` B)
   - `entry.env`: `ENTRY_FORMAT=self-extracting`, `EXECUTION_PLATFORM=linux-x86_64`, `QUALIFICATION_OS=ubuntu-24.04`, `SOURCE_PACKAGE=cmix-neif-2.0.tar.gz`, `COMPRESSOR=comp9`, `COMPRESSOR_ARGUMENTS=comp9.args`, `ARCHIVE=archive9`.
2. **Canonical GitHub Repository (`https://github.com/marwoelk/cmix-neif-2.0`):**
   - `git ls-remote` verified `HEAD` and `refs/heads/main` both point to `35d1957a5074db802fc134126afc77b76d931761`.

---

## 2. Hash-Level Equivalence Proof (`/root/cmix-neif-2.0-src/` vs Official `cmix-neif-2.0.tar.gz`)

- **Pinned Upstream Workspace:** `/root/cmix-neif-2.0-src/`
  - `origin`: `/mnt/e/compress/competitive_architecture_research/sources/cmix-neif-2.0` (whose `origin` is `https://github.com/marwoelk/cmix-neif-2.0`)
  - `HEAD`: `35d1957a5074db802fc134126afc77b76d931761`
  - `HEAD^{tree}`: `0084a8876b81e7eac41903337dbb8b4762f0e6c7`
  - `git status -s`: clean
- **Direct Tarball Comparison:**
  - Downloaded `cmix-neif-2.0.tar.gz` (`7,391,039` B) -> verified SHA-256 `62da32b97f9909ce5f2d4988a84e1b9cfbff4c9947538cbc6659a2915b024874`.
  - Extracted and hashed all `607` regular files in memory against `/root/cmix-neif-2.0-src/` (excluding `.git/`):
    - `TAR_FILE_COUNT = 607`, `SRC_FILE_COUNT = 607`
    - `ONLY_IN_TAR = 0`
    - `ONLY_IN_SRC = 0`
    - `DIFF_HASH = 0`
- **Conclusion:** Our pinned upstream `/root/cmix-neif-2.0-src/` **is 100% byte-for-byte identical** to the official `cmix-neif 2.0` Hutter Prize submission source (`cmix-neif-2.0.tar.gz`). No redundant source copy was retained.

---

## 3. Exact Diff Between Official `cmix-neif 2.0` and Our Current `R4` Option 2 Workspace

Our `R4` Option 2 binary (`/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64/cmix_neural_r4`, SHA-256 `4d11f5b6914e435d1a7ab3a83cc8d0637ec84ccdd55f4ce57e170dc0049a2e1f`) is built directly from `/root/cmix-neif-2.0-src/` plus six bounded, non-invasive harness/calibration patches (`AUX_BUILD=1 -DNEURAL_HARNESS=1`):

1. `neural_harness.patch` (`10,707` B): Introduces `NEURAL_HARNESS` build targets (`cmix_neural`, `cmix_neural_r0b`) and compile-time isolation guards.
2. `neural_tf1_only.patch` (`13,764` B): Adds `NEURAL_TF1_ONLY=1` (`R1`), enabling `TF1` (`weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5`) with `FastWeights`, `BITLSTM`, `SEMCACHE`, `tf1_gate` (`kZoneNone`), `Prompt`, and `Z3` kept OFF.
3. `neural_fastweights.patch` (`7,626` B): Adds `NEURAL_FASTWEIGHTS=1` (`R2`), enabling online `FastWeights` (blocks `12..15`) and `fw_slot` while keeping `BITLSTM` and `SEMCACHE` OFF.
4. `neural_bitlstm.patch` (`4,744` B): Adds `NEURAL_BITLSTM=1` (`R3`), enabling frozen `BITLSTM` (`Slot 1`, `32` cells) with `SEMCACHE` OFF.
5. `neural_bitlstm_alpha05.patch` (`4,343` B): Adds `NEURAL_BITLSTM_ALPHA_HALF=1` (`R4`), scaling `bit_head::Adjust()` logit delta `d *= 0.5f` (`src/bit_head.cpp:1079-1081`).
6. `ppmd_fixed64.patch` (`1,700` B): Under `NEURAL_HARNESS`, clamps `PPMd` `puf = 64 MiB` (`src/models/ppmd.cpp:167-170`) and `max_kib = 64 MiB` (`src/models/ppmd_page.cpp:261-263`) to enforce deterministic `65,544 KiB` `RssShmem` memory safety.

All model weights (`weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5`), `BITLSTM` blobs (`kBlobW`), `dictionary/english.dic`, `SEMCACHE`, `Census`, and `PPMd` arithmetic logic remain unmodified from `35d1957a`.
