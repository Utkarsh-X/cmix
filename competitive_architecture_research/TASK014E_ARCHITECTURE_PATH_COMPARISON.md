# TASK014E — Production Architecture Path Comparison (Phase 4)

**Branch:** `exp/task014e-production-bitlstm-design`  

---

## 1. Path A — Full Official NEIF (`comp9`) with Isolated Persistence Controls

- **Definition:** Keep the complete `AUX_BUILD=0` `comp9` architecture intact (Slot `0 -> 1 -> 2`, `alpha=1.0`, FastWeights blocks `12..15`, full TF1 + Gate + Prompt + Z3 + SEMCACHE, `10 GiB` PPMd clamp, full `-e` preprocessing, `cmstub` packer) and add independent compile-time controls for periodic 1,024-bit reset and `NextSlot()` clearing (`P0`–`P3`).
- **Advantages:**
  - Directly tests the two BITLSTM reset dimensions on the actual Hutter Prize production architecture.
  - Allows direct comparison against Ex-Girlfriend 2.0's `BITL_SEQ=0` (`P2`) without conflating persistence with R4's Slot-1 lock, `alpha=0.50`, or disabled SEMCACHE/Gate/Prompt/Z3.
  - Smallest code diff (decouples two preprocessor flags in `src/bit_head.{h,cpp}` and `src/transformer.h`).
- **Risks & Costs:**
  - Weights were trained with `SEQ = 1024` resets; long-horizon drift over `1.69B` bits (`enwik9` coder stream) is untested in `comp9`.
  - Full `enwik9` qualification requires high-RAM (`>= 16–32 GiB`) and long-wall-time runners.

---

## 2. Path B — R4 Architecture as a Dedicated `comp9_r4` Production Target

- **Definition:** Build a dedicated `AUX_BUILD=0` production executable (`comp9_r4`) carrying R4's neural stack (`NEURAL_HARNESS=1`, `NEURAL_TF1_ONLY=1`, `NEURAL_FASTWEIGHTS=1`, `NEURAL_BITLSTM=1`, `NEURAL_BITLSTM_ALPHA_HALF=1`, `NEURAL_BITLSTM_PERSIST_STATE=0/1`, Option 3 `6.5 GiB` clamp) through the genuine `-e` -> `archive9` pipeline.
- **Required Separation Work:**
  - Decouple `AUX_BUILD` (CLI `-c`/`-d` helper vs `-e`/`archive9` self-extractor) from `NEURAL_HARNESS` (currently `NEURAL_HARNESS=1` hardcodes `console_progress::Quiet()=true`, disables SEMCACHE/Gate/Prompt/Z3, and assumes `-c/-d` telemetry).
  - Verify `comp9_r4 -D` (`selfextract_comp`) still uses `g_aux=true` / `BlobForm()` cleanly, verify `PGO` (`prof_gen`/`prof_use`) + `cmstub` (`decomp_prefix_len` + `encoder_split.lds`) + `archive9` decompression symmetry.
- **Advantages & Risks:**
  - Reuses R4's verified 19 MB `+315 B` configuration in `-e`.
  - **Major risk:** High engineering cost to disentangle `NEURAL_HARNESS` from `AUX_BUILD`, AND R4 strips SEMCACHE, Gate, Prompt, Z3, Slot 0, and Slot 2—losing proven production compression gains just to keep R4's reduced-harness flags.

---

## 3. Path C — Maintain Separate Research (`R4`) and Production (`comp9`) Tracks

- **Definition:** Keep `R4` (`cmix_neural_r4` / `cmix_neural_r4_bitl_persist`) as a lightweight reduced-harness research baseline on `enwik8` prefixes, while independently evaluating `P0`–`P3` on official `comp9` (`Path A`) before deciding whether any change is promoted into `comp9`.
- **Advantages & Risks:**
  - Cleanest separation of concerns: avoids polluting `comp9` with reduced-harness compromises while preserving R4 as a fast regression/ablation lab.
  - Risk: requires maintaining two build targets (`cmix_neural_r4*` and `comp9*`), though they share the same `src/` tree cleanly if flags are orthogonal.
