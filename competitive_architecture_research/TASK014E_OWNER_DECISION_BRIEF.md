# TASK014E — Owner Decision Brief: Production BITLSTM Architecture & Reset Policy

**Branch:** `exp/task014e-production-bitlstm-design`  
**Status:** Design & Source Audit Complete — **Awaiting Owner Authorization**

---

## 1. Plain-Language Technical Summary (10 Key Questions)

1. **What is our actual target architecture?**  
   The Hutter Prize target is `comp9` (`AUX_BUILD=0`, `-e enwik9 archive9` -> `./archive9`), which includes `dict_derive`, `census`, `split4`, `reorder`, `phda9`, full TF1 + FastWeights (blocks `12..15`), Gate/Prompt/Z3, SEMCACHE (`kM=15`), BITLSTM (Slots `0 -> 1 -> 2`, `alpha=1.0`), and `10 GiB`-clamped PPMd.
2. **Are we trying to improve official NEIF (`comp9`) or turn R4 into a separate production candidate?**  
   Right now, R4 (`cmix_neural_r4`) is a reduced-neural `-c/-d` research harness (`Slot 1` only, `alpha=0.50`, no SEMCACHE/Gate/Prompt/Z3). Turning R4 into `comp9_r4` (Path B) would discard SEMCACHE/Gate/Prompt/Z3, whereas adding isolated reset controls to official `comp9` (Path A) directly improves the full production compressor.
3. **Which reset-policy variant should be tested first, and why?**  
   **P2** (`periodic 1,024-bit reset = OFF`, `clear h/c on NextSlot() = ON`) against **P0** (production control), because `training/bitl/record/training.txt:19-20` explicitly states Slots 1 and 2 were trained with `h = c = 0, prev_bit = 0.5` at zone entry, and P2 matches Ex-Girlfriend 2.0's `BITL_SEQ=0`.
4. **Should periodic-reset removal and slot-transition clearing be separate ablations?**  
   Yes. Testing **P1** (`periodic = OFF`, `NextSlot clear = OFF`) alongside **P2** (`periodic = OFF`, `NextSlot clear = ON`) separates whether Slot 0 state leaking into Slot 1/2 helps or hurts. (**P3** is functionally redundant with **P0** because `NextSlot()` already fires at `s.nbuf == 0`.)
5. **How does the proposed experiment relate to Ex-Girlfriend 2.0?**  
   Ex-Girlfriend 2.0 (`BITL_SEQ=0`) implements **P2** (`cmx_switch` clears `h`/`c` on `NextSlot()`, periodic 1,024-bit reset disabled) on top of `comp9`. Our P0 vs P1 vs P2 design isolates that exact mechanism without Ex-Girlfriend's `CMX_FW_BLOCKS=4` or SEMCACHE changes.
6. **What is the safest first functional test?**  
   Decouple `NEURAL_BITLSTM_PERSIST_STATE` and `NEURAL_BITLSTM_RESET_ON_SLOT_SWITCH` in `src/bit_head.{h,cpp}`, verify `P0` produces a binary **byte-identical** to upstream `comp9` (`AUX_BUILD=0`), and run a `Strategy 2` (`CMX_STOP_AT`) encoder screen on `enwik9` preprocessing before committing to a full `enwik9` run.
7. **What requires full `enwik9`?**  
   Any genuine `-e` -> `archive9` execution (`dict_derive`, `split4Comp`/`split4Decomp`, `reorder`) and any true Slot 2 (`pages >= 143227`) or final `archive9` size measurement.
8. **What is the minimum acceptable resource budget?**  
   - **Strategy 2 (`CMX_STOP_AT=50MB`):** `>= 10–16 GiB` RAM, `>= 15 GiB` disk, `~1–2 h` per variant.
   - **Strategy 1 (Full `enwik9` encode + decode):** `>= 16–32 GiB` RAM (`10 GiB` PPMd clamp + `~1.5 GiB` `cmstub` startup + preprocessing), `>= 40 GiB` SSD, `~12–24+ h` total on a self-hosted/cloud runner.
9. **What are the risks of each path?**  
   - **Path A (Official `comp9` + P0–P3):** Expensive `enwik9` qualification; `SEQ=1024`-trained weights could drift over 1.69B bits (mitigated by P2 slot-entry resets and Strategy 2 screening).
   - **Path B (`comp9_r4`):** High engineering cost decoupling `AUX_BUILD` from `NEURAL_HARNESS`, plus losing SEMCACHE/Gate/Prompt/Z3.
   - **Path C (Keep R4 & `comp9` tracks separate while testing Path A):** Lowest risk; keeps R4 intact as a fast lab while qualifying P0–P2 on `comp9`.
10. **Recommendation (distinct from Owner Decision):**  
    Recommend **Path C + Path A** (keep R4 separate, add decoupled `P0`/`P1`/`P2` flags to `comp9`, screen `P0` vs `P1` vs `P2` via `CMX_STOP_AT` on `enwik9` preprocessing, then run full `enwik9` on the winner).

---

## OWNER DECISIONS REQUIRED — DO NOT PROCEED UNTIL ANSWERED

1. **Architecture Track (`Path A` / `Path B` / `Path C`):**
   - **Option 1 — Path C + Path A (Recommended Default):** Keep R4 as a separate reduced-harness research baseline; integrate decoupled persistence controls (`P0`–`P2`) into full official `comp9` (`AUX_BUILD=0`). *Consequence:* Preserves SEMCACHE/Gate/Prompt/Z3 and tests true production `BITL_SEQ=0` semantics.
   - **Option 2 — Path B (`comp9_r4`):** Port R4 (`Slot 1`, `alpha=0.50`, `NEURAL_TF1_ONLY=1`) into `AUX_BUILD=0` `comp9`. *Consequence:* Significant refactor; strips SEMCACHE/Gate/Prompt/Z3 from production.
   - **Option 3 — Freeze/Defer:** Stop persistent-BITLSTM production integration now.

2. **First Production Reset Variant to Test (`P2` vs `P1`+`P2`):**
   - **Option 1 — Screen `P0` vs `P2` first, add `P1` if needed (Recommended Default):** Tests `training.txt`-aligned `NextSlot()` clearing (`BITL_SEQ=0` equivalent) first.
   - **Option 2 — Full `P0` vs `P1` vs `P2` simultaneously.** *Consequence:* +1 additional encoder run, cleanly isolates slot-boundary clearing.

3. **Qualification Strategy & Runner Authorization:**
   - **Option 1 — `Strategy 2` (`CMX_STOP_AT` on `enwik9`) screen first, then `Strategy 1` (full `enwik9` `-e` + `./archive9`) on winner (Recommended Default):** Minimizes wasted compute if `P1`/`P2` regresses early.
   - **Option 2 — Direct `Strategy 1` (full `enwik9` encode + decode):** Requires provisioning a `>= 16–32 GiB` RAM, `>= 40 GiB` disk self-hosted/cloud runner with no 6h timeout.
