# TASK014E — Production BITLSTM Reset Semantics & Variant Design (Phases 2 & 3)

**Branch:** `exp/task014e-production-bitlstm-design`  
**Base Commit:** `ae87d84a15e779ff53a9023c7274f7a7a574ba73`  

---

## 1. Complete Production BITLSTM State Lifecycle (`AUX_BUILD=0`)

1. **Construction (`bit_head::Init()` -> `Head::Build()`, `src/bit_head.cpp:580-603, 912-944`):**
   - Called once from `Encoder::Encoder()` (`src/coder/encoder.cpp:11-14`) and `Decoder::Decoder()` (`src/coder/decoder.cpp:7-10`).
   - `s.slot = 0`, `s.seq = 1024`, `s.wlen = 1024`, `s.nbuf = 0`, `s.i = 0`, `s.trig = 0`, `s.prev_bit = 0.5f`.
   - `Head::Build()` allocates `s.h`, `s.c`, `s.hprev`, `s.cprev` via `std::calloc` (`+0.0f` IEEE-754) and calls `LoadBlob()` for Slot 0.
2. **Slot 0 Activation (`s.slot == 0`):**
   - `Adjust()` (`src/bit_head.cpp:959-970`): checks `if (s.slot == 0) { if (tf_gate::ctx.zone == 3u) s.seen3 = 1; else if (s.seen3 && s.trig == 0) s.trig = s.i + 1; }`.
3. **Slot 0 -> Slot 1 & Slot 1 -> Slot 2 (`Head::NextSlot()`, `src/bit_head.cpp:637-647, 970`):**
   - `else if (s.slot == 1 && s.trig == 0 && tf_gate::ctx.pages >= 143227) s.trig = s.i + 1;`
   - When `s.trig != 0 && s.nbuf == 0`, `s.NextSlot()` executes: `++slot; trig = 0; prev_bit = 0.5f; if (SlotHas(slot)) LoadBlob();`.
   - **Critical fact:** `Head::NextSlot()` does **NOT** zero `s.h` or `s.c`! In upstream `cmix-neif-2.0`, `s.h`/`s.c` are only zeroed immediately afterward because the periodic reset (`s.nbuf == 0`) runs on the same `Adjust()` call (`bit_head.cpp:973-976`).
4. **1,024-Bit Boundaries & `Observe(bit)` (`src/bit_head.cpp:973-976, 1073-1101`):**
   - In `Adjust()`, `if (s.seq > 0 && (s.tbptt ? (s.nbuf == 0) : ...))` zeroes `s.h[0..cells-1]` and `s.c[0..cells-1]`, then copies `s.h` -> `s.hprev` and `s.c` -> `s.cprev` before `Forward()`.
   - In `Observe(bit)`, `++s.nbuf; if (s.nbuf >= s.wlen) s.nbuf = 0;`, `s.prev_bit = (float)bit;`, `++s.i;`.
5. **Stream End & Decoder Reconstruction:**
   - `Encoder`/`Decoder` call `Adjust()`/`Observe()` under identical guards (`encoder.cpp:40-66`, `decoder.cpp:39-67`) on `temp_path`, guaranteeing bit-exact symmetry.

---

## 2. Weight & Training Provenance (`training/bitl/`)

Verified in `/root/cmix-neif-2.0-src/training/bitl/record/training.txt:14-45` and `training/bitl/tools/bg_kern.py:16-17`:
- **Slot 0 (`metablock`):** 16 cells (widened to 32 with cells 16..31 zeroed), `k=3` bfloat16, trained on `[0, 30,990,992)` with `SEQ = 1024` bit windows.
- **Slot 1 (`text 1`):** 32 cells, `k=4` bfloat16, trained on `[30,991,360, 1,048,449,024)` with `SEQ = 1024` bit windows.
- **Slot 2 (`text 2`):** 32 cells, `k=3` bfloat16, trained on `[1,048,449,024, 1,694,239,343)` with `SEQ = 1024` bit windows.
- **Zone-entry training assumption (`training.txt:19-20`):** *"The first record of text 1 and of text 2 is fed with h = c = 0 and previous bit 0.5, as the compressor switches the weight sets."*
- **Implication:** Slots 0, 1, and 2 were trained as independent `SEQ = 1024` windows with `h = c = 0` at each slot transition. Ex-Girlfriend 2.0's `cmx_switch` reset (`BITL_SEQ=0`) preserves that slot-entry invariant while removing intra-slot `1,024`-bit resets. R4's `alpha = 0.50` was calibrated solely for R4's `NEURAL_TF1_ONLY=1` stack (which lacks SEMCACHE/Gate/Prompt/Z3) and should **not** be transferred to `comp9`.

---

## 3. Proposed 2x2 Production Factorial (`P0`–`P3`)

| Variant | Periodic 1,024-bit Reset | Clear `h`/`c` on `NextSlot()` | Expected Lifecycle & Purpose |
|---|---|---|---|
| **P0** (Control) | **ON** | **OFF** | Existing `comp9` legacy control (`s.nbuf==0` clears `h`/`c` every 1,024 bits and coincidentally on `NextSlot()`). |
| **P1** | **OFF** | **OFF** | Isolates periodic-reset removal alone. `s.h`/`s.c` persist continuously from bit 0 across Slot 0 -> 1 -> 2 (risks Slot 0 state leaking into Slot 1/2). |
| **P2** | **OFF** | **ON** | **Ex-Girlfriend `BITL_SEQ=0` semantics.** Disables periodic 1,024-bit reset, zeroes `s.h`/`s.c` on `NextSlot()` (`0->1` and `1->2`), matching `training.txt:19-20`. |
| **P3** | **ON** | **ON** | Isolates `NextSlot()` clear under periodic reset (functionally redundant with P0 because `NextSlot()` already fires at `s.nbuf == 0`, serving as a sanity/null-control check). |

### Independent Flag Representation (Preserving R4)
- Decouple `NEURAL_BITLSTM_PERSIST_STATE` (`0/1`, disables periodic 1,024-bit reset) from `NEURAL_BITLSTM`, and add `NEURAL_BITLSTM_RESET_ON_SLOT_SWITCH` (`0/1`, clears `s.h`/`s.c` when `NextSlot()` fires).
- Under R4 (`NEURAL_BITLSTM=1`), `NextSlot()` is compiled out, so R4's existing `cmix_neural_r4` (`PERSIST_STATE=0`) and `cmix_neural_r4_bitl_persist` (`PERSIST_STATE=1`) remain **100% unchanged**.

---

## 4. Separation of R4 vs Production

R4 (`Slot 1` locked, `alpha=0.50`, `NEURAL_TF1_ONLY=1`, Option 3 `6.5 GiB` clamp, `-c/-d`) is a distinct architecture from `comp9` (`P0`–`P3`). Any future direct comparison between R4 and `comp9` must control for: preprocessing stream differences (raw vs `dict_derive`/`census`/`reorder`/`phda9`), SEMCACHE/Gate/Prompt/Z3 presence, Slot 0/2 vs Slot 1 lock, and `alpha=1.0` vs `0.50`.
