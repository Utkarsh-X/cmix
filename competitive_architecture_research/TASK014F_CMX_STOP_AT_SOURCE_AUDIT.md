# TASK014F — Early-Stop (`CMX_STOP_AT`) & Reset-Ordering Source Audit (Phases 1.2 & 4)

**Branch:** `exp/task014f-production-bitlstm-screen`  

---

## 1. Reset Ordering in `bit_head::Adjust()` & Proof of `P3 == P0`

Verified in `/root/cmix-neif-2.0-src/src/bit_head.cpp:637-647, 962-986`:
1. Slot-switch detection (`bit_head.cpp:962-968`): sets `s.trig = s.i + 1` when `zone == 3u` ends (`s.slot == 0`) or `tf_gate::ctx.pages >= 143227` (`s.slot == 1`).
2. `if (s.trig != 0 && s.nbuf == 0) s.NextSlot();` (`bit_head.cpp:969`): `NextSlot()` increments `slot`, clears `trig`, sets `prev_bit = 0.5f`, and calls `LoadBlob()`. It does **not** zero `h` or `c`.
3. Periodic 1,024-bit reset (`bit_head.cpp:973-976`): `if (s.seq > 0 && (s.tbptt ? (s.nbuf == 0) : ...))` zeroes `s.h[0..cells-1]` and `s.c[0..cells-1]`.
4. `std::memcpy(s.hprev, s.h, ...)` and `std::memcpy(s.cprev, s.c, ...)` (`bit_head.cpp:985-986`), followed by `s.Forward()`.

**Proof that `P3` (`BITLSTM_PERIODIC_RESET=1`, `BITLSTM_RESET_ON_SLOT_SWITCH=1`) == `P0` (`1`, `0`):**
- `NextSlot()` only executes when `s.nbuf == 0` (`bit_head.cpp:969`).
- Since `s.seq = 1024 > 0` and `s.tbptt = 1`, step 3 (`s.nbuf == 0`) immediately zeroes `s.h` and `s.c` on that exact same `Adjust()` call whenever `BITLSTM_PERIODIC_RESET=1`.
- Furthermore, `s.hprev` and `s.cprev` are overwritten from `s.h` and `s.c` at lines `985-986`, so clearing `s.h`/`s.c` in `NextSlot()` (for `P2`) automatically propagates `0.0f` to `s.hprev`/`s.cprev`.

---

## 2. Ex-Girlfriend 2.0 `CMX_STOP_AT` Audit (`ex-girlfriend-2.0-src`)

Inspected `/root/ex-girlfriend-2.0-src/src/runner.cpp:901-913, 941-991` and `src/cmx_meas.h:18, 369`:
- **What `g_stop_at` counts:** `pos + 1` inside `Compress()` (`runner.cpp:991`), which is **preprocessed coder-input bytes** (`temp_path`), **not** original `enwik9` bytes and **not** compressed output bytes.
- **How it stops:** Calls `e.Flush()`, `fflush(os)`, prints `CMX stop at %llu`, and calls `_exit(0)` (bypassing `fclose`, `dict_article::Pruefen()`, and `archive9` packaging).
- **Required adaptation for TASK014F (`prod_screen_diag.patch`):**
  1. `CMX_DUMP_CODER_STREAM=<path>`: after `text_start::Pack()` (`runner.cpp:796`), copies `temp_path` to `<path>` and exits `0` cleanly without running `Compress()`.
  2. `CMX_USE_CODER_STREAM=<path>`: in `-e`, skips `selfextract_comp` and preprocessing (requiring immutable `<path>`, `.dict`, and `weights-...c5` in cwd), opens `<path>` read-only, writes header, runs `dict_article::Verbergen()` (`text_start_pack.h:478-484`, renames `.dict` -> `.dict.ta`), constructs `Predictor p(vocab)`, and runs `Compress()`.
  3. `CMX_STOP_AT=<N>`: inside `Compress()`, when `pos + 1 >= stop_at`, calls `e.Flush()`, sets `*output_bytes = ftell(os)`, logs `[CMX_STOP_AT] input_bytes_consumed=%llu coder_out_bytes=%llu`, breaks cleanly out of `Compress()`, skips `dict_article::Pruefen()` and `archive9` packaging, and closes `temp_in`/`data_out` cleanly.
