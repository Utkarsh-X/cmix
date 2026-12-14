# TASK015C — Brainfreeze v1.0 vs P2 + FWK12 Baseline Screen Results

> **NON-OFFICIAL DEVELOPMENT SCREEN**  
> These results measure `10,000,000`-byte and `35,000,000`-byte coder-stream prefixes (`coder_stream.bin` from canonical `enwik9` preprocessing) using early-stop instrumentation (`CMX_STOP_AT`). They are **not** full `enwik9` runs and **must not** be reported as a Hutter Prize score.

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK015C` — Phase 3 Controlled Head-to-Head Screen  
**Workflow Commit SHA:** `1c2470773fc5779bfc3d70db03a6909cdd5f493d`

---

## 1. Runs Executed

| Screen | Workflow Run ID | Variants | Repeats | Outcome |
|---|---|---|---:|---|
| `10 MB` Pilot (`prefix_bytes=10000000`) | `49160709435` | `brainfreeze_v1` | `1` | `PASS` (`24m42s` total job) |
| `35 MB` Head-to-Head (`prefix_bytes=35000000`) | `49165080082` | `brainfreeze_v1`, `prod_p2_fw12` | `2` | `brainfreeze_v1`: `2/2 PASS`; `prod_p2_fw12`: `r2 PASS`, `r1` hit `12,600s` monitor wall limit (`1/2 FAIL` in aggregator) |

---

## 2. Measured Results

### 2.1 `10 MB` Pilot (`prefix_bytes = 10,000,000`)

| Variant | Repeat | Exit | Output Bytes | Output SHA-256 | Wall (s) | Peak VmRSS (KiB) | RssShmem (KiB) | VmSwap (KiB) | `time -v` Majflt |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| `brainfreeze_v1` | 1 | `0` | `2,027,215` | `150f8eb3399144cae2eb131e02a68b60763690a8f5a20e8fe1e79decce8eac79` | `997.677` | `10,115,436` | `1,770,036` | `0` | `0` |

*(Reference comparison from `TASK015A` on identical `10 MB` `coder_stream.bin`: `prod_p2_fw12` wall time was `~1,307.0` s — `brainfreeze_v1` is ~1.31x faster at `10 MB`.)*

### 2.2 `35 MB` Controlled Head-to-Head (`prefix_bytes = 35,000,000`)

| Variant | Repeat | Runner CPU / Kernel | Exit | Output Bytes | Output SHA-256 | Wall (s) | Peak VmRSS (KiB) | RssShmem (KiB) | VmSwap (KiB) | `time -v` Majflt |
|---|---:|---|---|---:|---|---:|---:|---:|---:|---:|
| `brainfreeze_v1` | 1 | `AMD EPYC 7763` / `7.0.0-1020-azure` | `0` | `5,780,782` | `8efa187eecf20aa9a87d2a24a4118b24f34199d32d9bd437cd707d68c44533d2` | `11,691.905` | `10,161,092` | `1,770,036` | `0` | `0` |
| `brainfreeze_v1` | 2 | `Intel Xeon 6975P-C` / `7.0.0-1018-aws` | `0` | `5,780,782` | `8efa187eecf20aa9a87d2a24a4118b24f34199d32d9bd437cd707d68c44533d2` | `12,233.065` | `10,161,360` | `1,770,036` | `0` | `0` |
| `prod_p2_fw12` | 1 | `AMD EPYC 9V74` / `7.0.0-1020-azure` | `-15` | `—` | `—` (`wall_limit_exceeded:12600.1>12600.0`) | `12,602.122` | `10,223,712` | `2,884,152` | `0` | `—` |
| `prod_p2_fw12` | 2 | `AMD EPYC 9V74` / `7.0.0-1020-azure` | `0` | `5,776,631` | `d88d2803aad13cc9d062d5a0b84f84cc8c55814ed9825f235cb1c19489fb7b10` | `9,988.293` | `10,223,848` | `2,884,152` | `0` | `0` |

### 2.3 Cross-Run Determinism of `prod_p2_fw12`

Although `prod_p2_fw12` Repeat 1 in run `49165080082` was terminated by the `12,600` s monitor wall-clock limit (`progress 6.80 %`), Repeat 2 completed cleanly in `9,988.293` s with `5,776,631` output bytes and SHA-256 `d88d2803aad13cc9d062d5a0b84f84cc8c55814ed9825f235cb1c19489fb7b10`, matching **3/3** across `TASK015A` run `49006631902` (both repeats) and `TASK015C` run `49165080082` (Repeat 2).

---

## 3. Head-to-Head Comparison & Interpretation (`NON-OFFICIAL DEVELOPMENT SCREEN`)

- **Coder-stream compression at `35 MB` (`35,000,000` bytes):**
  - `prod_p2_fw12`: **`5,776,631` bytes**
  - `brainfreeze_v1`: **`5,780,782` bytes**
  - **Delta (`prod_p2_fw12 - brainfreeze_v1`):** **`-4,151` bytes** (`prod_p2_fw12` is `4,151` bytes smaller on the first `35 MB` of `coder_stream.bin`).
- **Peak memory (`VmRSS`):**
  - `brainfreeze_v1`: `10,161,360` KiB (`~9.69` GiB), `RssShmem = 1,770,036` KiB (`~1.69` GiB)
  - `prod_p2_fw12`: `10,223,848` KiB (`~9.75` GiB), `RssShmem = 2,884,152` KiB (`~2.75` GiB)
  - Zero process swap (`VmSwap = 0`), zero system swap delta (`0` pages), and zero `time -v` major page faults across all completed runs.
- **Why Brainfreeze still leads on full `enwik9` `S` despite trailing by `4,151` B at `35 MB`:**
  - Brainfreeze's `bf_weights.bin` (`3,223,848` B) is `520,781` B/copy smaller than NEIF 2.0's `weights.bin`, saving `~1,041.6` kB in `S = archive + 2 * compressor`.
  - Longer-stream Brainfreeze mechanisms (`sem2` dual-index cache, `FX2_ACT_U8` quantized cache, `OnFirstArticle()` warm-up, and `Slot 1 -> 2` behavior over the remaining `~466 MB` of `coder_stream.bin`) are not exercised to full horizon in a `35 MB` screen.
  - Conversely, `prod_p2_fw12`'s `FWK=12` (blocks 4–15) + `P2` persistent BITLSTM yields a clear **`-4,151` B** advantage over Brainfreeze's `FWK=4` + `BITL_SEQ=0` on the first `35 MB`.
