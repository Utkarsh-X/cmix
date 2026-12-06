# TASK014A — Resource Pareto Frontier & Experiment Roadmap

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK014A`  
**Target Envelope:** Hutter Prize constraints (`< 10 GiB` RAM, `< 100 GB` disk, single-core CPU budget, deterministic lossless `-d`, `comp9 + archive9` scoring) and our remote GitHub Actions CI (`~15.3–15.6 GiB` RAM, `240 min`/job).

---

## 1. Pareto Frontier Analysis (`< 10 GiB` Resource Envelope)

- **Full `Ex-Girlfriend 2.0` (`88,983,124 B` + `4,057,131 B` = `93,040,255 B`):** Peak RSS `24.29 GiB` (`18.475 GiB` across 3× SEMCACHE + `~5.8 GiB` base), `94.61 h` encode / `95.13 h` decode → **ineligible** under Hutter `< 10 GiB` RAM.
- **Our `R4 + Option 3` Baseline (`TASK012E9` `19 MB`, `TASK013E-R2` `1 MB`):** Peak RSS `~5.28–5.50 GiB` (`Option 3` bounds `PPMd` `RssShmem` to `<= 256 MiB`), leaving **`~4.0–4.3 GiB`** headroom under `< 10 GiB` (and `~1.3–1.4 GiB` under our `7.00 GiB` local WSL2 gate, or `~9.8 GiB` on GitHub Actions `ubuntu-24.04`).

---

## 2. Ranked Evaluation of Candidates A–E

| Rank | Candidate | Est. Gain per MiB | Est. Gain per CPU-sec | Confidence | Verdict & Rationale |
|---:|---|---|---|---|---|
| **1** | **A — BITLSTM Persistent State (`BITL_SEQ=0`)** | **Infinite** (`-1,218 B` / `0 MiB`) | **Highest** (`~0` extra CPU; removes 1,024-bit `memset`) | High (1-line change; `alpha=0.50` interaction unknown) | **SMALLEST MEANINGFUL NEXT EXPERIMENT.** Zero RAM, zero CPU overhead, `Slot 1` lock & `NextSlot()` resets preserved; testable immediately on `10–19 MB` in CI. |
| **2** | **B — FastWeights Blocks `4–15` (`FWK=12`)** | **High** (`~392 B/MiB` at 50 MB; `+6.0 MiB`) | **Moderate** (`3x` FW block loop; `+~3 h`/dir est. on `enwik9` vs `cmix-neif 2.0`, higher % share in `R4` where SEMCACHE is OFF) | Medium-High (clean `FWK` switch; `10–19 MB` delta unknown) | Strong low-RAM gain (`+6.0 MiB`); test `FWK=8` and `FWK=12` on `10 MB` CI to measure exact runtime multiplier under `240 min`/job cap before `19+ MB`. |
| **3** | **C — Scaled Single SEMCACHE (`256–512 MiB`, wider probes/rerank)** | **Medium-High** (hypothesis: majority of base `-730 KB` + wider `-5,573 B` in `< 0.5 GiB`) | **Moderate-Low** (extra `kFlip`/`kPre` AVX2 reranks) | Low–Medium (unmeasured at `256–512 MiB`; alters Mixer dims + 4 `BITLSTM` `SemAppend()` cols calibrated at `alpha=0.50`) | Full `6.16 GiB` single cache breaches `< 10 GiB` once combined with `5.5 GiB` base (`~11.7 GiB`); scaled `256–512 MiB` ring fits `~6.0–6.2 GiB`, though `10–19 MB` is too short to test `2M–4M` ring eviction or `alpha` re-tuning. |
| **4** | **D — Layer-12 SEMCACHE Key** | **Unknown** at small ring (`-5,323 B` at `+6.16 GiB` full) | **Low** if 2nd table; **High** if replacing `LastKey` | Low | Test `M.ar_q_mix[12]` as a **key-source swap** inside a single `256–512 MiB` cache (`0` extra RAM) before considering a 2nd cache. |
| **5** | **E — 3rd Release-Key SEMCACHE** | **Very Low** (`-508 B` / `+6,306 MiB` = `0.08 B/MiB`) | **Very Low** | High (author screen `-508 B`) | **DELIBERATELY AVOID.** Worst memory/runtime ROI in Ex-Girlfriend 2.0. |

---

## 3. Explicit Answers to the Nine Final Decision Questions (Section 16)

1. **Which exact modifications account for Ex-Girlfriend 2.0's compression improvement?**  
   Exactly four changes in `EntryApply()` (`src/cmx_meas.h:543-570`): (i) wider SEMCACHE geometry (`kM=63, kFlip=15, 2^25/2^26, kPre=512, kDedup=1024`), (ii) two extra SEMCACHE instances (`"R"` and layer-12 `"12"` with `g_sk2_use=3`), (iii) FastWeights expanded from blocks `12..15` to `4..15` (`FWK=12`), and (iv) BITLSTM persistent state (`BITL_SEQ=0`).
2. **Which reported results are reproducible vs author-reported?**  
   The source code, `EntryApply()` recipe, `weights`/`pgo_data` identity, and exact memory formulas (`18.475 GiB` SEMCACHE, `9.0 MiB` `fw_dW`) are **source-verified**. The `enwik9` `88,983,124 B` / `24.29 GiB` / `94.61 h` result is **author-reported in `verification/`** (reproducible in principle with `>= 25 GiB` RAM and ~95 h/dir). The `50 MB` screen deltas (`-5,573 B`, `-10,675 B`, `-508 B`, `-2,355 B`, `-1,218 B`) are **author-reported without raw logs**.
3. **Which improvements offer the best gain per MiB and per CPU second?**  
   **Candidate A (`BITL_SEQ=0`)** (`0 MiB`, `~0` CPU), followed by **Candidate B (`FWK=8/12`)** (`+6 MiB`) and **Candidate C (scaled `256–512 MiB` SEMCACHE)**.
4. **Which modifications can be isolated in our `R4` architecture?**  
   All of Candidates A, B, and C/D (scaled) can be isolated behind compile-time flags in `R4`'s `-c`/`-d` harness.
5. **Which modifications require full preprocessing or additional training?**  
   None of A–E require weight retraining (`weights-*.c5` and `bit_head_weights.h` are unchanged from `cmix-neif 2.0`). Full `-e` preprocessing (`reorder()`, `census_block`, `phda9_prepr`, `comp9`/`archive9` packer) is only required for final `enwik9` submission parity, not for `-c`/`-d` neural ablations.
6. **Which improvements can realistically remain inside Hutter `< 10 GiB` constraints?**  
   **Candidate A (`BITL_SEQ=0`)**, **Candidate B (`FWK=8/12`)**, and a **scaled `256–512 MiB` single SEMCACHE** (total RSS `~6.0–6.2 GiB` with `R4 + Option 3`). Full `6.16 GiB` or `18.48 GiB` SEMCACHE cannot fit under `< 10 GiB`.
7. **What is the smallest meaningful next implementation experiment?**  
   **`R4 + BITL_SEQ=0` (`Candidate A`)** on `1 MB` and `10 MB` `enwik8` in our qualified GitHub Actions CI (`TASK013E`), testing whether persistent BITLSTM state helps or hurts under `R4`'s `alpha=0.50` calibration.
8. **What should we deliberately avoid reproducing?**  
   **Candidate E (3rd release-key SEMCACHE, `+6.16 GiB` for `-508 B`)** and the unscaled `6.16 GiB` / `18.48 GiB` `SemTable` geometry.
9. **How much uncertainty remains around projected full-corpus savings?**  
   High uncertainty for SEMCACHE (`50 MB` screens understate long-stream accumulation, and `R4` lacks `-e` `Gate`/`Prompt`/`Z3`) and moderate uncertainty for `BITL_SEQ=0` under `alpha=0.50` (`R4` uses `Slot 1` only vs `Slot 0->1->2`). Empirical `10–19 MB` CI runs are required before projecting `enwik9` deltas.
