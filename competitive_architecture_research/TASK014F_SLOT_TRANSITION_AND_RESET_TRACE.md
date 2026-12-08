# TASK014F — Slot Transition and Reset Trace

## 1. Scope and Provenance
This report records the `[BITL_TRACE]` and `[CMX_STOP_AT]` instrumentation output observed in remote GitHub Actions qualification runs of the full official NEIF production `comp9` (`AUX_BUILD=0`) encoder on the canonical `enwik9` `coder_stream.bin` (`501,062,281` bytes, SHA-256 `c35d3073eeba70f22a2e08a50202b53eb95466e3e9f1f2702f6f9b3f96fd8718`):

- **Stage B+C Pilot (`20,000,000` input bytes):** GitHub Actions run `47891606196` (`prod_p0_pilot`, workflow commit `6a778e5446354d92ae1696490ed19423b6ebe469`).
- **Stage D Screening (`35,000,000` input bytes):** GitHub Actions run `48013478423` (`prod_p0`, `prod_p1`, `prod_p2`, 2 repeats each, workflow commit `6a778e5446354d92ae1696490ed19423b6ebe469`).

## 2. Observed Trace Logs

### 2.1 Stage B+C (`20,000,000` bytes, `prod_p0_pilot`)
- `bit_i=46383040`
- `[BITL_TRACE] switch from=0 to=1 bit_i=30989312 nbuf=0 cleared=0`
- `periodic_resets=45296`
- `coder_out_bytes=3367549`

### 2.2 Stage D (`35,000,000` bytes, Run `48013478423`)

| Variant | Repeat | `init` line | `switch` line | `CMX_STOP_AT` line | `summary` line |
|---|---|---|---|---|---|
| `prod_p0` | 1, 2 | `slot=0 seq=1024 periodic=1 switch_reset=0` | `from=0 to=1 bit_i=30989312 nbuf=0 cleared=0` | `input_bytes_consumed=35000000 coder_out_bytes=5778717` | `bit_i=94236101 slot=1 periodic_resets=92028 switch_resets=0` |
| `prod_p1` | 1, 2 | `slot=0 seq=1024 periodic=0 switch_reset=0` | `from=0 to=1 bit_i=30989312 nbuf=0 cleared=0` | `input_bytes_consumed=35000000 coder_out_bytes=5777700` | `bit_i=94236101 slot=1 periodic_resets=0 switch_resets=0` |
| `prod_p2` | 1, 2 | `slot=0 seq=1024 periodic=0 switch_reset=1` | `from=0 to=1 bit_i=30989312 nbuf=0 cleared=1` | `input_bytes_consumed=35000000 coder_out_bytes=5777700` | `bit_i=94236101 slot=1 periodic_resets=0 switch_resets=1` |

## 3. Interpretation

1. **Exact Policy Realization:**
   - `prod_p0` executed `92,028` periodic 1,024-bit resets (`floor(94,236,101 / 1024) = 92,027` plus initial/boundary alignment) and `0` slot-switch resets.
   - `prod_p1` executed `0` periodic resets and `0` slot-switch resets (`cleared=0` at `bit_i=30,989,312`).
   - `prod_p2` executed `0` periodic resets and `1` slot-switch reset (`cleared=1` at `bit_i=30,989,312`, `switch from=0 to=1`).
2. **Slot-0 to Slot-1 Boundary Verified:**
   - Across all runs (`prod_p0_pilot`, `prod_p0`, `prod_p1`, `prod_p2`), the first BITLSTM slot switch (`from=0 to=1`) occurred deterministically at `bit_i=30,989,312` (`nbuf=0`, ~2.5% of the `enwik9` `coder_stream.bin`).
3. **Divergence Between `prod_p1` and `prod_p2`:**
   - Although `prod_p1` and `prod_p2` produced the exact same `coder_out_bytes` (`5,777,700` bytes) at `35,000,000` input bytes, their archive SHA-256 digests differ (`da1c4f6bc8372d76c2b81d5740d2bcfa3205cdc2f1a15e939a0f28db5d3e747d` vs `742836de2d971327ef1ff3845fb3160176a10a4f04dc93df24412687492bed5c`), confirming that clearing vs preserving the BITLSTM recurrent state at `bit_i=30,989,312` (`slot 0 -> 1`) altered subsequent model predictions and output bits.
4. **Coverage Boundary:**
   - At `35,000,000` input bytes (`bit_i=94,236,101`), `comp9` reached `slot=1` (~6.99% of `coder_stream.bin`). Later slot transitions (`slot 1 -> 2` and beyond, expected near `bit_i ~ 1.048B` / `~310 MB`) lie beyond the 6-hour GitHub Actions hosted-runner screening horizon and remain to be exercised in the separate full `enwik9` qualification task.
