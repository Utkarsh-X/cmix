# TASK015A — Production FastWeights Expansion (`FWK=8`, `FWK=12`) on `P2`

## 1. Executive Summary
Under full official NEIF production `comp9` (`AUX_BUILD=0`) on the canonical `enwik9` `coder_stream.bin` (`501,062,281` bytes, SHA-256 `c35d3073eeba70f22a2e08a50202b53eb95466e3e9f1f2702f6f9b3f96fd8718`) with `CMX_STOP_AT=35000000` (GitHub Actions run `49006631902`, `$0` hosted runners), expanding FastWeights stacked cleanly and additively on top of `prod_p2`:

- **`prod_p2_fw8` (`FWK=8`, blocks `8..15`):** `5,776,742` B (**`-958` B vs `prod_p2`**, **`-1,975` B / `-0.03418%` vs `prod_p0`**, 2/2 deterministic).
- **`prod_p2_fw12` (`FWK=12`, blocks `4..15`):** `5,776,631` B (**`-1,069` B vs `prod_p2`**, **`-2,086` B / `-0.03610%` vs `prod_p0`**, 2/2 deterministic).
- **Zero Memory Regression:** Peak `VmRSS` was `10,223,868 KiB` (`prod_p2_fw8`) and `10,224,816 KiB` (`prod_p2_fw12`) vs `10,226,528 KiB` (`prod_p2` r1), with `VmSwap=0`, `time_v_majflt=0`, and `sys_swap_total_delta_pages=0`.

## 2. Controlled Results (`35,000,000` Coder-Input Bytes)

| Variant | FastWeights Range | Run ID | `coder_out_bytes` | Delta vs `prod_p2` | Delta vs `prod_p0` | Rate vs `prod_p0` | Deterministic | Peak `VmRSS` (KiB) | `VmSwap` / `majflt` | Wall (s) |
|---|---|---|---:|---:|---:|---:|---|---:|---|---|
| `prod_p0` *(ref)* | `12..15` (`FWK=4`) | `48013478423` | `5,778,717` | `+1,017` B | `0` B | `0.00` B/MB | `2/2` (`68e119c6...`) | `10,224,616` | `0 / 0` | `11,085–11,939` |
| `prod_p2` | `12..15` (`FWK=4`) | `49006631902` (r1) + `48013478423` (r1,r2) | `5,777,700` | `0` B | `-1,017` B | `-29.06` B/MB | `3/3` across runs (`742836de...`) | `10,226,528` | `0 / 0` | `7,568` *(r2 hit 12,600s cap)* |
| `prod_p2_fw8` | `8..15` (`FWK=8`) | `49006631902` | **`5,776,742`** | **`-958` B** | **`-1,975` B** | **`-56.43` B/MB** | **`2/2`** (`3a512660...`) | `10,223,868` | `0 / 0` | `10,742–11,969` |
| `prod_p2_fw12` | `4..15` (`FWK=12`) | `49006631902` | **`5,776,631`** | **`-1,069` B** | **`-2,086` B** | **`-59.60` B/MB** | **`2/2`** (`d88d2803...`) | `10,224,816` | `0 / 0` | `10,188–12,117` |

## 3. Timing Pilot (`10,000,000` Bytes, Run `49001478032`)
- `prod_p2_fw12`: `2,026,496` B (`826a2f53b8e74e269b968d2e3160aa3e2b75054e5ba3d758dd0677c67c0fa12e`), `wall_seconds=1307.012`, `VmRSS=10,162,068 KiB`, `RssShmem=2,884,152 KiB`, `VmSwap=0`, `time_v_majflt=0`, `bit_i=24,798,568`, `slot=0`.

## 4. Key Scientific Findings
1. **Diminishing Returns Match Ex-Girlfriend 2.0's Curve:** `prod_p2_fw8` captured **`89.6%` (`958 / 1,069` bytes)** of `prod_p2_fw12`'s additional gain over `prod_p2`, while `prod_p2_fw12` added another **`111` bytes** (comparable to Ex-Girlfriend 2.0's reported `1,985 / 2,355 = 84.3%` ratio on 50 MB).
2. **Clean Additivity With `P2`:** `P2` saved `1,017` B vs `P0`, and `FWK=12` saved `1,069` B on top of `P2` — total **`2,086` B saved (`-0.03610%`)** at `35 MB`.
3. **Note on `prod_p2` r2 Timeout:** In run `49006631902`, `prod_p2` r2 hit the `12,600 s` (`3.5h`) monitor cap on a slower hosted runner, causing `aggregate` to mark overall run status `FAIL` due to `1/2` repeats for `prod_p2` in that run. However, `prod_p2` r1 reproduced the exact `TASK014F` byte count (`5,777,700`) and SHA-256 (`742836de2d971327ef1ff3845fb3160176a10a4f04dc93df24412687492bed5c`), giving `3/3` cross-run deterministic verification for `prod_p2`.
4. **Scope Limitation:** As in `TASK014F`, `35 MB` reaches `slot=1` (`switch from=0 to=1` at `bit_i=30,989,312`) but does not reach `slot 1 -> 2`, and full lossless `./archive9` decode (`lossless: null`) remains deferred to a dedicated non-6h-limited full `enwik9` run.
