# TASK014H — Runtime and Memory Uncertainty Model

## 1. Evidence Classification Table

| Parameter | Value | Classification | Source / Basis |
|---|---|---|---|
| `coder_stream.bin` size | `501,062,281` B | **Measured** | `TASK014F` `prep_provenance.json` |
| `prep_enwik9` wall time | `369.347 s` / `435.195 s` (~`0.12 h`) | **Measured** | `TASK014F` Runs `47891606196`, `48013478423` |
| `35 MB` screen wall time (`prod_p0`, `prod_p2`) | `10,729.998–11,938.513 s` (`2.981–3.316 h`; `prod_p1` up to `3.478 h`) | **Measured** | `TASK014F` Run `48013478423` (`aggregate_report.json`) |
| `35 MB` screen peak `VmRSS` | `10,224,152–10,226,720 KiB` (~`9.75 GiB`) | **Measured** | `TASK014F` Run `48013478423` |
| `35 MB` screen `RssShmem` / `VmSize` | `2,949,692 KiB` (~`2.81 GiB`) / `~24.27–24.30 GiB` | **Measured** | `TASK014F` Run `48013478423` |
| `35 MB` screen `ppmpage` logical / allocated | `14,680,064,000` B / `~225–227 MB` | **Measured** | `TASK014F` Run `48013478423` |
| Stream scale factor (`501,062,281 / 35,000,000`) | `14.316065x` | **Calculated from measurements** | Exact arithmetic ratio |
| Linear full encode projection | `42.67–49.79 h` (~`43–50 h`) | **Extrapolated** | `(501,062,281 / 35,000,000) × [2.9806..3.4777 h]` |
| Full `comp9` encode wall time (target VM) | Scenario range `36.5–60.0 h` | **Unknown / must be measured** | Depends on target CPU IPC & late-slot PPMd |
| Full `./archive9` decode wall time | Scenario range `32.0–58.0 h` | **Unknown / must be measured** | Never measured in `TASK014F` |
| Full-corpus peak `VmRSS` | `>= 9.75 GiB` (upper bound unmeasured) | **Unknown / must be measured** | PPMd grows after 35 MB up to 10 GiB clamp |

---

## 2. Runtime Scenarios for P0 + P2 (Optional P1 Excluded)

### Why Linear Extrapolation Is Limited
1. `comp9` is single-thread latency-bound; target VM single-core IPC may differ from GitHub Actions `ubuntu-24.04` (`4 vCPU`).
2. `35 MB` only reached `slot=1` (`bit_i=94,236,101`, `6.99%` of stream). Later slots (`slot 1 -> 2`) and deeper PPMd allocation (`226 MB` -> up to `10 GiB` clamp) can alter per-bit throughput.
3. Full decode (`./archive9`) was not executed in `TASK014F`; decode is **not** assumed identical to encode, though neural arithmetic coding symmetry places it in a comparable order of magnitude plus `split4Decomp`/`reconstruct` (`~0.2–0.5 h`).

### Three Planning Scenarios (P0 + P2)

| Component | Optimistic (h) | Central (h) | Conservative (h) | Notes |
|---|---:|---:|---:|---|
| Builds, PGO (`prof_gen`/`prof_use`), prep & packaging (P0+P2) | `3.0` | `4.0` | `6.0` | Both variants + verification |
| P0 Full Encode (`comp9 -e enwik9 archive9`) | `36.5` | `46.5` | `60.0` | `0.85x` / `1.0x` / `1.25x` vs linear |
| P0 Full Decode (`./archive9`) | `32.0` | `44.0` | `58.0` | Unmeasured; modeled independently |
| P2 Full Encode (`comp9 -e enwik9 archive9`) | `36.5` | `46.5` | `60.0` | Same production architecture |
| P2 Full Decode (`./archive9`) | `32.0` | `44.0` | `58.0` | Unmeasured; modeled independently |
| **Base P0 + P2 Compute-Hours** | **`140.0`** | **`185.0`** | **`242.0`** | Sum of above |
| **1 Rerun Reserve (+1 failed/interrupted encode)** | `+36.5` | `+46.5` | `+60.0` | Per Phase 2 requirement |
| **Total P0 + P2 Compute-Hours (incl. Rerun)** | **`176.5`** | **`231.5`** | **`302.0`** | Planning budget basis |
| **Sequential Elapsed Time (1 VM, base / incl. rerun)** | `140.0 h` / `176.5 h` (`5.8–7.4 d`) | `185.0 h` / `231.5 h` (`7.7–9.6 d`) | `242.0 h` / `302.0 h` (`10.1–12.6 d`) | Zero contention |
| **Parallel Elapsed Time (2 VMs, base / incl. rerun on 1 VM)** | `70.0 h` / `106.5 h` (`2.9–4.4 d`) | `92.5 h` / `139.0 h` (`3.9–5.8 d`) | `121.0 h` / `181.0 h` (`5.0–7.5 d`) | Requires 2 independent VMs |

*Note on Parallelism:* Running P0 and P2 concurrently on **one** 32 GiB VM is **prohibited** because two `comp9` processes (`>= 9.75 GiB` each, potentially growing higher) would exceed 32 GiB RAM and cause swap/OOM. Parallel execution requires **two independent VMs** (same compute-hours, shorter calendar time, double the peak disk/VM count, no compute cost savings).

---

## 3. Memory Uncertainty & Fail-Closed Qualification Gate

### Why `9.75 GiB` at 35 MB Does Not Guarantee `32 GiB` Is Enough
- In `TASK014F`, `ppmpage_allocated_bytes` was only `~225–227 MB` out of `14.68 GB` logical reservation (`VmSize ~24.27–24.30 GiB`, `RssAnon ~7.60 GiB`, `RssShmem ~2.81 GiB`).
- Over the remaining `93%` of `coder_stream.bin` (`466 MB`), PPMd's dynamic page allocator can grow up to the production `10 GiB` clamp, and `archive9` packaging + `./archive9` reconstruction (`split4Decomp` / `reconstruct`) introduce distinct peak memory phases.
- Therefore, **32 GiB is treated as a Minimum Candidate**, NOT a guaranteed ceiling.

### Fail-Closed Memory Qualification Plan (Mandatory Before/During Full Run)
1. **Sampling:** Poll `/proc/<pid>/status` (`VmRSS`, `VmHWM`, `VmSwap`, `RssAnon`, `RssShmem`), `/proc/vmstat` (`pswpin`, `pswpout`), `free -m`, and `df -B1` every **1–5 seconds** to append-only SSD logs.
2. **Pre-Run Headroom Gate:** Confirm available physical RAM at idle is **`>= 28 GiB`** (on a 32 GiB VM) or **`>= 58 GiB`** (on a 64 GiB VM) with `SwapTotal = 0` or swap-delta threshold = `0`.
3. **Hard Stop Thresholds (Fail-Closed):**
   - `VmSwap > 0` or `/proc/vmstat` `pswpin`/`pswpout` delta `> 0` sustained for `> 10 s` -> **ABORT cleanly, preserve logs, escalate to 64 GiB fallback**.
   - `VmRSS >= 85%` of physical RAM (`~27.2 GiB` on 32 GiB VM) -> **WARN & prepare 64 GiB migration if still climbing**.
   - Free SSD space `< 10 GiB` -> **ABORT before disk exhaustion**.
