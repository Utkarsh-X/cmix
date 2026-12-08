# TASK014F — Resource and Runtime Report

## 1. Environment and Guardrails
All remote measurements were executed on GitHub Actions `ubuntu-24.04` hosted runners (`4 vCPU`, `16 GiB` RAM), bounded by the CI telemetry monitor (`max_rss_kib=12582912` [12 GiB], `max_shmem_kib=10485760` [10 GiB], `max_swap_kib=0`, `max_sys_swap_pages=0`, `max_majflt=50`, `max_wall_s=5400.0` for `prep_enwik9` and `12600.0` [3.5h] for `35 MB` encode).

## 2. Full `enwik9` Preprocessing (`prep_enwik9`)

| Run | Workflow Run ID | Wall (s) | Peak `VmRSS` (KiB) | Peak `VmHWM` (KiB) | Peak `RssAnon` (KiB) | `VmSwap` (KiB) | `time_v_majflt` | `sys_swap_total_delta_pages` |
|---|---|---|---|---|---|---|---|---|
| Stage B+C | `47891606196` | `369.347` | `4,558,080` | N/R | N/R | `0` | N/R | N/R |
| Stage D | `48013478423` | `435.195` | `4,558,060` | `1,685,132` | `1,655,488` | `0` | `0` | `0` |

## 3. Production `comp9` Encoder Screening (`CMX_STOP_AT`)

### 3.1 Stage B+C Pilot (`20,000,000` bytes, Run `47891606196`)
- `prod_p0_pilot`: `wall_seconds=4956.488`, `VmRSS=10,226,292 KiB`, `RssShmem=2,949,692 KiB`, `VmSwap=0`.

### 3.2 Stage D Screen (`35,000,000` bytes, Run `48013478423`)

| Variant | Repeat | Exit | Wall (s) | Peak `VmRSS` (KiB) | Peak `RssAnon` (KiB) | Peak `RssShmem` (KiB) | Peak `VmSize` (KiB) | `VmSwap` (KiB) | `time_v_majflt` | `sys_swap_delta` |
|---|---|---|---|---|---|---|---|---|---|---|
| `prod_p0` | 1 | 0 | `11938.513` | `10,224,616` | `7,965,728` | `2,949,692` | `25,461,100` | `0` | `0` | `0` |
| `prod_p0` | 2 | 0 | `11085.168` | `10,224,152` | `7,965,828` | `2,949,692` | `25,456,784` | `0` | `0` | `0` |
| `prod_p1` | 1 | 0 | `11086.047` | `10,224,500` | `7,965,468` | `2,949,692` | `25,461,604` | `0` | `0` | `0` |
| `prod_p1` | 2 | 0 | `12519.851` | `10,226,720` | `7,965,228` | `2,949,692` | `25,444,248` | `0` | `0` | `0` |
| `prod_p2` | 1 | 0 | `10729.998` | `10,224,288` | `7,965,364` | `2,949,692` | `25,479,288` | `0` | `0` | `0` |
| `prod_p2` | 2 | 0 | `11487.140` | `10,226,412` | `7,965,752` | `2,949,692` | `25,477,112` | `0` | `0` | `0` |

## 4. Key Resource Observations and Full-`enwik9` Runner Sizing

1. **Zero Memory Regression Across Reset Policies:**
   - Peak `VmRSS` was ~`9.75 GiB` (`10,224,152`–`10,226,720 KiB`) across all three policies (`P0`, `P1`, `P2`), with `RssShmem` constant at `2,949,692 KiB` (`~2.81 GiB`), `VmSwap=0`, `time_v_majflt=0`, and `sys_swap_total_delta_pages=0`.
   - Disabling periodic BITLSTM resets (`P1`, `P2`) adds zero memory overhead compared to `P0`.
2. **Throughput and Runner Sizing for Separate Full `enwik9` Qualification:**
   - At `35,000,000` bytes of `coder_stream.bin` (`~6.99%` of `501,062,281` bytes), `comp9` took `10,730–12,520 s` (`~3.0–3.5 hours`) on GitHub Actions `ubuntu-24.04` runners.
   - Linearly scaling to the full `501,062,281`-byte `coder_stream.bin` (~14.3x larger) implies **~43–50 hours** per full encode (plus full decode) on a comparable single-core-bound hosted runner, far exceeding GitHub Actions' 6-hour job limit.
   - Furthermore, full `comp9` + `archive9` + `enwik9` reconstruction requires headroom above the ~`9.75 GiB` `comp9` RSS (and `>14.68 GB` logical `ppmpage` allocation).
   - **Recommendation:** Full `enwik9` encode + `archive9` + decode qualification MUST run on a dedicated self-hosted or cloud runner with **>= 16–32 GiB RAM** and **no 6-hour wall-clock timeout**.
