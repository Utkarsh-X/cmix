# TASK014D — Build, Compile-Gate, and Resource Feasibility Assessment (Phase 4 & Phase 6)

**Branch:** `exp/task014d-full-e-pipeline`  
**Base Commit:** `e8b2b3cd29d2e8ed123c518dbba67433e9011a62`  

---

## 1. Patch & Compile-Guard Feasibility for Full `-e` (`comp9`)

1. **`neural_bitlstm_persist.patch` on upstream `comp9` (`AUX_BUILD=0`):**
   - The patch applies cleanly to `makefile`, `src/bit_head.cpp`, `src/bit_head.h`, and `src/transformer.h`, and **preserves default `comp9` (`NEURAL_BITLSTM_PERSIST_STATE=0`) unchanged**.
   - **Compile-guard block:** Defining `-DNEURAL_BITLSTM_PERSIST_STATE=1` on `cmix` / `prof_gen` / `prof_use` (`AUX_BUILD=0`) **fails compilation** by design:
     `#error "NEURAL_BITLSTM_PERSIST_STATE=1 requires NEURAL_BITLSTM=1"` (`src/bit_head.h:131`, `src/transformer.h:192`).
2. **Why `NEURAL_BITLSTM=1` cannot simply be turned on in `comp9`:**
   - `NEURAL_BITLSTM=1` requires `NEURAL_HARNESS=1`, `NEURAL_TF1_ONLY=1`, and `NEURAL_FASTWEIGHTS=1`, which strip SEMCACHE, Gate, Prompt, Z3, BITLSTM Slot 0/2, and `alpha=1.0` from `comp9`.
   - Conversely, upstream `comp9` (`AUX_BUILD=0`) runs Slot `0 -> 1 -> 2` (`NextSlot()`), `alpha=1.0`, and full TF1+Gate+Prompt+Z3+SEMCACHE.

---

## 2. Resource & Runtime Constraints

- **Reduced R4 (`cmix_neural_r4`) observed ceiling (TASK014C, 19 MB):** `5,772,864 KiB` (~`5.51 GiB`) peak `VmRSS`, `131,072 KiB` `RssShmem`, `0` swap, `~1h46m` encode / `~1h46m` decode on GitHub Actions `ubuntu-24.04`.
- **Full `comp9` (`AUX_BUILD=0`) expected footprint:**
  - `build_and_construct_comp.sh` runs `prof_gen` + PGO + `prof_use` + `cmstub` packer (`~1.5 GiB` unpacker overhead at startup per `build_and_construct_comp.sh:115`).
  - `AUX_BUILD=0` activates SEMCACHE, Gate, Prompt, Z3, `dict_derive`, `reorder`, and `phda9_prepr` on top of Option 3 PPMd, so reduced-harness RSS (`5.51 GiB`) **cannot** be assumed to bound full `enwik9` `-e` RSS.
  - Standard GitHub Actions `ubuntu-24.04` runners (`7,340,032 KiB` RSS cap, `240 min` job timeout) cannot run full `enwik9` end-to-end.

---

## 3. Final TASK014D Gate Decision: **NO-GO**

### Blocking Reasons (Source-Verified)
1. **Corpus-scale lock-in (Phase 3):** The genuine `-e` -> `archive9` pipeline (`dict_derive`, `split4Comp`, `split4Decomp`, `reorder`) is hardcoded to full 1 GB `enwik9` and cannot validly run on a smaller fixture without altering production semantics, while full `enwik9` is prohibited in `TASK014D`.
2. **Production-target mismatch (Phase 1–2 & 4):** `NEURAL_BITLSTM_PERSIST_STATE=1` is currently coupled to `NEURAL_BITLSTM=1` (R4 Slot-1-locked, `alpha=0.50`, `NEURAL_HARNESS=1`, `NEURAL_TF1_ONLY=1`), which is not wired to `AUX_BUILD=0` `comp9` (`Slot 0->1->2`, `alpha=1.0`, full TF1+SEMCACHE+Gate+Prompt+Z3).

### Smallest Next Tasks to Unblock
1. **Decide production BITLSTM target semantics:**
   - **Path A (Full NEIF `comp9` + `BITL_SEQ=0`):** Author a small isolated patch decoupling `NEURAL_BITLSTM_PERSIST_STATE=1` from `NEURAL_BITLSTM=1` so `AUX_BUILD=0` resets `s.h`/`s.c` on `NextSlot()` (`Slot 0->1->2`) while disabling the periodic 1,024-bit reset.
   - **Path B (R4-in-`comp9`):** Wire a dedicated `comp9_r4` (`AUX_BUILD=0`) build target if the R4 reduced-neural configuration is intended for production.
2. **Authorize dedicated `enwik9` (or `CMX_STOP_AT` `enwik9`-prefix) qualification** on a runner sized for `enwik9` memory and wall-clock budgets.
