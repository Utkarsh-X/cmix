# TASK014F — Encoder Screen Results and Decision Summary

## 1. Executive Summary
Under full official NEIF production `comp9` (`AUX_BUILD=0`) on the canonical `enwik9` `coder_stream.bin` (`501,062,281` bytes) with `CMX_STOP_AT=35000000` (GitHub Actions run `48013478423`), both persistent BITLSTM policies (`prod_p1` and `prod_p2`) achieved a **deterministic 1,017-byte compression improvement (`-0.01760%`, `29.06` bytes/MB)** over the production baseline `prod_p0`:

- **`prod_p0` (Control — periodic reset ON, slot-switch reset OFF):** `5,778,717` bytes (2/2 deterministic, SHA-256 `68e119c6049ff26f5ab2d0fd21c04bf00a98d6b886cbe8c03dfe685efd9ef9e6`).
- **`prod_p1` (Periodic reset OFF, slot-switch reset OFF):** `5,777,700` bytes (**`-1,017 B`**, 2/2 deterministic, SHA-256 `da1c4f6bc8372d76c2b81d5740d2bcfa3205cdc2f1a15e939a0f28db5d3e747d`).
- **`prod_p2` (Periodic reset OFF, slot-switch reset ON):** `5,777,700` bytes (**`-1,017 B`**, 2/2 deterministic, SHA-256 `742836de2d971327ef1ff3845fb3160176a10a4f04dc93df24412687492bed5c`).

All variants completed with `exit_code=0`, `VmSwap=0`, `time_v_majflt=0`, and identical ~`9.75 GiB` peak RSS (`10,224,152`–`10,226,720 KiB`).

## 2. Detailed Comparison (`35,000,000` Coder-Input Bytes)

| Policy | `BITLSTM_PERIODIC_RESET` | `BITLSTM_RESET_ON_SLOT_SWITCH` | `coder_out_bytes` | Delta vs `prod_p0` | Rate (B/MB) | Deterministic (2/2) | `periodic_resets` | `switch_resets` | Peak `VmRSS` (KiB) |
|---|---|---|---|---|---|---|---|---|---|
| `prod_p0` | `1` | `0` | `5,778,717` | `0` | `0.00` | Yes | `92,028` | `0` | `10,224,616` |
| `prod_p1` | `0` | `0` | `5,777,700` | `-1,017` | `-29.06` | Yes | `0` | `0` | `10,226,720` |
| `prod_p2` | `0` | `1` | `5,777,700` | `-1,017` | `-29.06` | Yes | `0` | `1` | `10,226,412` |

## 3. Analysis of `prod_p1` vs `prod_p2`

1. **Both eliminate the 1,024-bit periodic reset penalty:** Removing the `92,028` periodic resets over the first `94,236,101` bits (`35 MB` input) yielded a clear `-1,017`-byte saving.
2. **Bitstreams diverge after `slot 0 -> 1`, but byte lengths tie at `35 MB`:**
   - `prod_p1` (`cleared=0` at `bit_i=30,989,312`) and `prod_p2` (`cleared=1` at `bit_i=30,989,312`) produced distinct archive SHA-256 digests (`da1c4f6b...` vs `742836de...`), proving the slot-switch reset visibly changed model predictions after `bit_i=30,989,312`.
   - At `35,000,000` input bytes (which only exercises `slot 0` and the first `~63.2M` bits of `slot 1`), both policies tied at `5,777,700` bytes.
   - Later slot transitions (`slot 1 -> 2` and beyond, expected around `bit_i ~ 1.048B` / `~310 MB`) occur beyond the `CMX_STOP_AT=35000000` hosted-runner screening limit.

## 4. Owner Decision Summary & Recommendation for Next Task

1. **Control Baseline (`prod_p0`):** Retain `prod_p0` as the unmodified-behavior control (verified bit-identical to upstream `cmix` `AUX_BUILD=0`, SHA-256 `df9c16a40b912feb2edeb6fe0f4fd3ade38bb9b2505116377fc563109260f1fa`).
2. **Primary Candidate (`prod_p2` vs `prod_p1`):** Recommend **`prod_p2` (with `prod_p1` retained as a secondary comparison if runner capacity permits)** for full `enwik9` qualification:
   - `prod_p2` matches `prod_p1` byte-for-byte in size at `35 MB` (`-1,017` bytes vs `prod_p0`), while explicitly resetting BITLSTM recurrent state at slot boundaries (`switch_reset=1`), matching the multi-slot hygiene rationale from `TASK014E`.
   - If the dedicated full-`enwik9` runner supports running both `prod_p1` and `prod_p2` alongside `prod_p0`, comparing both across `slot 1 -> 2` and higher slots will settle whether `switch_reset=0` (`P1`) or `switch_reset=1` (`P2`) wins at full `enwik9` scale.
3. **Infrastructure Requirement for Full `enwik9`:**
   - Do **not** run full `enwik9` on GitHub Actions `ubuntu-24.04` hosted runners (6-hour timeout vs ~43–50 hour estimated full `comp9` encode time).
   - Provision a dedicated self-hosted or cloud runner with **>= 16–32 GiB RAM** and **no 6-hour wall-clock timeout**, and execute full `enwik9` encode + `archive9` + independent lossless decode verification.
