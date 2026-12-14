# TASK015D — Brainfreeze FWK12 Ablation Results

> **NON-OFFICIAL DEVELOPMENT SCREEN**  
> These results measure `10,000,000`-byte and `35,000,000`-byte prefixes of canonical `enwik9` `coder_stream.bin` (`501,062,281` B, SHA-256 `c35d3073eeba70f22a2e08a50202b53eb95466e3e9f1f2702f6f9b3f96fd8718`) using `CMX_STOP_AT`. They are **not** full `enwik9` runs and **must not** be reported as a Hutter Prize score.

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK015D` — Phase 3 & Phase 4 Controlled Ablation  
**Workflow Commit SHA:** `c78adc52418261a2100148f525300338b0c419ef`

---

## 1. `10 MB` Pilot (`brainfreeze_fw12`, Run `49292335836`)

- **Run URL:** `https://github.com/Utkarsh-X/cmix/actions/runs/49292335836`
- **Status:** `PASS` (`27m 24s` encode job, `wall_seconds = 1,072.295` s vs `16,800` s monitor cap)
- **Binary SHA-256:** `1494dffa69f0b52994048f5e998097a6445dd4e1cfa94c9bfaf5224a4e37aa28` (distinct from `BF_FWK=4`)
- **Input verified:** `[CMX_STOP_AT] input_bytes_consumed=10000000 coder_out_bytes=2027215`
- **Output:** `2,027,215` bytes (`150f8eb3399144cae2eb131e02a68b60763690a8f5a20e8fe1e79decce8eac79`) — identical to `brainfreeze_v1` at `10 MB` because `transformer::Active()` is `false` (`BlobForm() == true`) in the initial binary/header section of `coder_stream.bin`.
- **Memory & Swap:** Peak `VmRSS` = `10,121,364` KiB (`+5,928` KiB vs `brainfreeze_v1` `10,115,436` KiB, matching `+6.0` MiB `fw_dW`), `RssShmem` = `1,770,036` KiB, `VmSwap` = `0`, `time -v` majflt = `0`, system swap delta = `0`.

---

## 2. `35 MB` Controlled Comparison (`prefix_bytes = 35,000,000`)

### 2.1 Per-Run Measurements

| Variant | Run ID | Repeat | Runner CPU / Kernel | Exit | Output Bytes | Output SHA-256 | Wall (s) | Peak VmRSS (KiB) | RssShmem (KiB) | VmSwap (KiB) | `time -v` Majflt |
|---|---|---:|---|---|---:|---|---:|---:|---:|---:|---:|
| `brainfreeze_fw4` (`BF_FWK=4`) | `49253125006` | 1 | `Intel Xeon 6975P-C` / `7.0.0-1018-aws` | `0` | `5,780,782` | `8efa187eecf20aa9a87d2a24a4118b24f34199d32d9bd437cd707d68c44533d2` | `11,871.188` | `10,161,488` | `1,770,036` | `0` | `0` |
| `brainfreeze_fw12` (`BF_FWK=12`) | `49301139160` | 1 | `Intel Xeon 6975P-C` / `7.0.0-1018-aws` | `0` | `5,780,207` | `b72c803316f71bc73f79d985dec7d2f297b3fc2260b419a7d4b565272cfc7556` | `12,526.851` | `10,167,496` | `1,770,036` | `0` | `0` |
| `brainfreeze_fw12` (`BF_FWK=12`) | `49301139160` | 2 | `AMD EPYC 9V45` / `7.0.0-1020-azure` | `0` | `5,780,207` | `b72c803316f71bc73f79d985dec7d2f297b3fc2260b419a7d4b565272cfc7556` | `8,109.989` | `10,167,576` | `1,770,036` | `0` | `0` |
| `prod_p2_fw12` (frozen ref, `TASK015C`) | `49165080082` | 2 | `AMD EPYC 9V74` / `7.0.0-1020-azure` | `0` | `5,776,631` | `d88d2803aad13cc9d062d5a0b84f84cc8c55814ed9825f235cb1c19489fb7b10` | `9,988.293` | `10,223,848` | `2,884,152` | `0` | `0` |

### 2.2 Repeatability & Resource Summary

- **`brainfreeze_fw12` determinism:** `2/2` repeats in `49301139160` produced byte-identical `5,780,207` bytes (`b72c803316f71bc73f79d985dec7d2f297b3fc2260b419a7d4b565272cfc7556`); `aggregate_report.json` status = `PASS` (`deterministic: true`).
- **Peak memory delta (`FWK=4 -> FWK=12`):** `10,167,576 - 10,161,488 = +6,088` KiB (`~+5.95` MiB), matching the theoretical `+6.0` MiB `fw_dW` increase (`8 * 1024 * 192 * 4` bytes). `RssShmem` (`1,770,036` KiB), `VmSwap` (`0`), `time -v` major faults (`0`), and system swap delta (`0`) are unchanged.
- **Wall-time impact:** On matching `Intel(R) Xeon(R) 6975P-C` (`7.0.0-1018-aws`), `brainfreeze_fw12` r1 (`12,526.851` s) took `+655.663` s (`+5.52%`) longer than `brainfreeze_fw4` (`11,871.188` s), and completed well within the `16,800` s monitor cap (`295`-minute job limit).

---

## 3. Compression Comparison (`NON-OFFICIAL DEVELOPMENT SCREEN` at `35 MB`)

| Comparison | Delta (bytes) | Relative Change |
|---|---:|---:|
| `brainfreeze_fw12` (`5,780,207`) vs `brainfreeze_fw4` (`5,780,782`) | **`-575` B** | **`-0.00995%`** (FWK12 smaller) |
| `brainfreeze_fw12` (`5,780,207`) vs `prod_p2_fw12` (`5,776,631`) | **`+3,576` B** | `+0.06190%` (`prod_p2_fw12` smaller on first `35 MB`) |

**Conclusion:** Expanding Brainfreeze v1.0 FastWeights from `FWK=4` to `FWK=12` (`BF_FWK=12`) is deterministic (`2/2` PASS), adds `~6.0` MiB RSS with zero swap/majflt, and improves Brainfreeze's `35 MB` `coder_stream.bin` compression by **`575` bytes (`0.00995%`)** at `+5.52%` wall-time cost on matching Xeon 6975P-C hardware. Frozen `prod_p2_fw12` (`5,776,631` B) still leads Brainfreeze FWK12 by `3,576` bytes on the first `35 MB` of `coder_stream.bin`. Full `enwik9` behavior is not inferred from this `35 MB` screen.
