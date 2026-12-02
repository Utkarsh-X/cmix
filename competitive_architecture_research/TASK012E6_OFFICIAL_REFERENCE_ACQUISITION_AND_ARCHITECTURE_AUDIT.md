# TASK012E6 — Official Reference Acquisition and Architecture Gap Audit

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK012E6`  
**Owner:** Main Agent  
**Independent Reviewer:** Research Agent (read-only)  
**Mode:** Read-only source acquisition, provenance verification, and architecture reconstruction  
**Worktree / Branch:** `E:\compress-neif2-task012-history` (`research/neif2-task012-history`)

---

## 1. Executive Answers to Core Questions

1. **Is our pinned source already the official `cmix-neif 2.0` source?**  
   **Yes — 100% byte-for-byte identical.** Comparing all `607` files in the official release tarball `cmix-neif-2.0.tar.gz` (`7,391,039` B, SHA-256 `62da32b97f9909ce5f2d4988a84e1b9cfbff4c9947538cbc6659a2915b024874`, from `https://marwoelk.de/cmix-neif-2.0/SHA256SUMS`) against `/root/cmix-neif-2.0-src/` (`marwoelk/cmix-neif-2.0`, commit `35d1957a5074db802fc134126afc77b76d931761`, tree `0084a8876b81e7eac41903337dbb8b4762f0e6c7`) yielded `0` missing files, `0` extra files, and `0` hash differences (`607/607` exact match). Detailed proof is in [TASK012E6_BASE_IDENTITY_AND_DIFF_REPORT.md](TASK012E6_BASE_IDENTITY_AND_DIFF_REPORT.md) and [TASK012E6_SOURCE_FILE_MANIFEST.csv](TASK012E6_SOURCE_FILE_MANIFEST.csv).

2. **If not, exactly how does it differ?**  
   The pinned upstream base `/root/cmix-neif-2.0-src/` does not differ at all. Our `R4` Option 2 experimental binary (`cmix_neural_r4`, SHA-256 `4d11f5b6914e435d1a7ab3a83cc8d0637ec84ccdd55f4ce57e170dc0049a2e1f`) differs from it solely via 6 localized patches (`neural_harness.patch`, `neural_tf1_only.patch`, `neural_fastweights.patch`, `neural_bitlstm.patch`, `neural_bitlstm_alpha05.patch`, `ppmd_fixed64.patch`) that isolate `TF1 + FastWeights + BITLSTM (Slot 1, alpha=0.50)` under `AUX_BUILD=1 -DNEURAL_HARNESS=1` with `PPMd` clamped to `64 MiB`.

3. **Which major mechanisms account for the published `cmix-neif 2.0` result (`S = 93,388,956 B`, `archive9 = 89,346,392 B`)?**  
   (`PUBLISHED CLAIM`, `README.md:50-123, 521-594`):
   - **16L `Beehive`-architecture `TF1` + `1.0` pipeline** (`-5.72 MB` vs `fx2-cmix-transformer`'s `100,424,672 B`), using `D=192`, `d_mlp=1024`, `MQA 3Q/1KV`, `W=2048`, `ValueEmb`, Block-2 `AttnRes`, `prior_logit_mixing`, Fisher `{2,3,4}`-bit + `c1_rate_v2` QAT, and `NP2` `.c5` container (`-43 KB` `S` vs `v3`).
   - **`SEMCACHE`** (`-730 KB` of `S` / `-743.6 KB` archive): `2^24` (~`16.78M`) LSH ring (`16` SimHash tables × `2^18` buckets, `128-d` int4 `last_key()`, top-`32` neighbors) + end-stage logistic cascade (`src/semantic_cache.h:51-110`, `src/predictor.cpp:921-941,1321`).
   - **Stream compaction & Census transform** (`552.75 MB -> 501.06 MB`): `reorder()`, `Text Start`, reversible rules, and census template + ridge estimator (`src/census_block.h:1-133`, `src/runner.cpp:236-249,1100-1125`).
   - **Frozen 3-part `BITLSTM` (`16+32+32`, `49,158 B`) without online byte LSTM**: `-109 KB` `S` vs online `BITLSTM32`, plus `-2.2..4.8 h` saved by removing the `80`-cell byte LSTM (`src/bit_head.cpp:437-637`).
   - **Online `FastWeights` (`blocks 12..15`)**: `-71 KB` `S` on `1.0` TF (`src/tf1/opt/model_opt.cpp:450-476`).
   - **2-stage custom packer**: `-18.7 KB` vs `1.0` (`tools_src/packer/`, `build_and_construct_comp.sh`).

4. **Which of those mechanisms are already implemented but disabled in `R4`?**  
   Every single one is **present in `/root/cmix-neif-2.0-src/` (`35d1957a`)**, with the following **currently disabled** in `R4` (`PRESENT_BUT_DISABLED`):
   - `TF1` context conditioning: `tf1_gate` (`kZoneNone`), `tf1_prompt` (OFF), `tf1_z3` (`MentionIndex`, OFF)
   - `SEMCACHE` + end stage (OFF; leaving 4 of `BITLSTM`'s `82` inputs permanently `0`)
   - `BITLSTM` `Slot 0` (`16` cells) and `Slot 2` (`32` cells) transitions (locked on `Slot 1`, `alpha = 0.50`)
   - Preprocessing pipeline (`reorder()`, `Text Start`, `census_block`, reversible rule stages — bypassed by `MetablockInert() == true`)
   - 2-stage self-extracting packer (`build_and_construct_comp.sh`, not used in `-c`/`-d` harness).

5. **Which are absent or materially different?**  
   No subsystem is `ABSENT` from the pinned source; all gaps are configuration/gating differences in `R4`:
   - `BITLSTM` uses `alpha = 0.50` (`neural_bitlstm_alpha05.patch`) instead of `1.0`, compensating for missing `SEMCACHE`/`Gate`/`Z3` inputs.
   - `PPMd` is fixed at `64 MiB` (`ppmd_fixed64.patch`) instead of dynamic `1 GiB -> 4 GiB` (`DYN_KLEMME_KIB = 9.75 GiB`), creating a `DYN_HALTE` hazard past `~13.4 MB` (`TASK012E4E`).

6. **What is the most promising next experiment that can be conducted safely on our hardware?**  
   Two-step minimal sequence within our `9.711 GiB` WSL2 VM (`8.00 GiB` hard RSS ceiling, `7.00 GiB` abort gate, `0 KiB` swap policy):
   - **Gate 0 (Prerequisite):** Implement `TASK012E4E` **Option 3 PPMd Safe-Clamp** (`64 MiB` start, `256 MiB` max pool, `DYN_KLEMME_KIB = 6.50 GiB`) behind `#if NEURAL_HARNESS`, verify `10 MB == 1,199,838 B` bit-exact parity, and validate bounded RSS (`<= 6.25 GiB`) past `20 MB`.
   - **Candidate 1 (Highest ROI Safe Experiment):** Activate **`tf1_z3` (`MentionIndex`, `~16 MiB` RAM) + `tf1_gate` (`Zone` routing)** (after auditing `tf1_prompt.cpp` on unordered `-c` prefixes) on top of Option-3-clamped `R4` at `10–20 MB`. Expected peak RSS `~5.85–6.25 GiB` (well below `7.00 GiB`), zero GPU required, restores conditioning features expected by the frozen `.c5` weights.

7. **What are the specific reasons not to pursue the other candidates yet?**  
   - **Full `SEMCACHE` (`2.2 GB` RAM):** `5.41 GiB` (`R4` 10 MB RSS) + `2.2 GiB` (`SEMCACHE`) = `~7.6+ GiB` -> breaches our `7.00 GiB` abort gate and risks host swap on a `9.711 GiB` WSL2 VM. (A scaled `256–512 MiB` `SEMCACHE` prototype is **Candidate 2** *after* Gate 0 + Candidate 1.)
   - **Full `-e` `enwik9` reproduction (`9.77 GiB` RSS, `49.18 h`):** Physically exceeds our `9.711 GiB` WSL2 VM RAM and requires a `>= 16 GiB` Linux host (`c2d-highcpu-8` class).
   - **GPU Transformer / `BITLSTM` retraining:** Requires `4–8 × RTX 5090` for `1–2 days` + `~210 GB` training dump (`writeup.md`, `TASK013A`); premature until CPU conditioning and scaled `SEMCACHE` are measured at `20–100 MB`.

---

## 2. Resource Feasibility Assessment (WSL2 vs Official `c2d-highcpu-8`)

| Environment | Total RAM | Peak Allowed / Observed RSS | Swap Policy | Feasibility for Full `cmix-neif 2.0` |
|---|---:|---:|---|---|
| **Official (`c2d-highcpu-8`)** | `16.00 GiB` | `9.77 GiB` comp / `9.75 GiB` dec (`README.md:56,174`) | Judging container (`<=10 GiB`, `<=50 h`) | **Feasible** (`49.18 h` comp, `49.3 h` dec) |
| **Current WSL2 VM** | `9.711 GiB` (`9,943.66 MiB`) | `7.00 GiB` abort (`7,340,032 KiB`), `8.00 GiB` hard ceiling | Strict `0 KiB` system-wide swap | **Infeasible for full `9.77 GiB` / `2.2 GiB` SEMCACHE**; **Feasible for `<=6.6 GiB` clamped `R4 + Z3/Gate` and scaled `SEMCACHE` (`256-512 MiB`)** |

---

## 3. Reused `TASK013A` Evidence & Attribution

Valid structural and scoreboard evidence from `TASK013A_COMPETITIVE_ARCHITECTURE_RECONSTRUCTION.md`, `TASK013A_R4_VS_COMPETITIVE_ARCHITECTURES.md`, and `TASK013A_REPRODUCTION_CANDIDATES_AND_RESOURCE_ASSESSMENT.md` was cross-checked directly against `/root/cmix-neif-2.0-src/` (`src/runner.cpp`, `src/semantic_cache.h`, `src/bit_head.{h,cpp}`, `src/tf1/opt/model_opt.cpp`, `src/models/ppmd{,_page}.cpp`, `src/census_block.h`, `README.md`) and incorporated with explicit provenance tags (`SOURCE_FACT`, `INDEPENDENTLY_VERIFIED`, `PUBLISHED_CLAIM`, `INFERENCE`).
