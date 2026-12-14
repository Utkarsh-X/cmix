# TASK015D — Brainfreeze FWK4 Default-Build Baseline Reproduction

> **NON-OFFICIAL DEVELOPMENT SCREEN**  
> All `35,000,000`-byte measurements below use early-stop instrumentation (`CMX_STOP_AT=35000000`) on canonical `coder_stream.bin` and must not be reported as a Hutter Prize score.

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK015D` — Phase 2 Default-Build Preservation (`BF_FWK=4`)  
**Workflow Run ID:** `49253125006` (`https://github.com/Utkarsh-X/cmix/actions/runs/49253125006`)  
**Workflow Commit SHA:** `c78adc52418261a2100148f525300338b0c419ef`  
**Status:** `BASELINE REPRODUCTION VERIFIED`

---

## 1. Build & Output Equivalence Check

| Metric | `TASK015C` `brainfreeze_v1` (`FWK=4`) | `TASK015D` `brainfreeze_fw4` (`BF_FWK=4`) | Match |
|---|---|---|---|
| `comp9` binary SHA-256 | `f6ab2af9b38b74df5dcaf9853cc1ae95c9fba98fa680737e0ec92b754d6fda1d` | `f6ab2af9b38b74df5dcaf9853cc1ae95c9fba98fa680737e0ec92b754d6fda1d` | Bit-identical |
| `coder_stream.bin` SHA-256 | `c35d3073eeba70f22a2e08a50202b53eb95466e3e9f1f2702f6f9b3f96fd8718` | `c35d3073eeba70f22a2e08a50202b53eb95466e3e9f1f2702f6f9b3f96fd8718` | Exact |
| `35 MB` output bytes | `5,780,782` | `5,780,782` | Exact |
| `35 MB` output SHA-256 | `8efa187eecf20aa9a87d2a24a4118b24f34199d32d9bd437cd707d68c44533d2` | `8efa187eecf20aa9a87d2a24a4118b24f34199d32d9bd437cd707d68c44533d2` | Exact |

---

## 2. Resource & Runner Telemetry (`49253125006`)

| Metric | Measured Value |
|---|---|
| Runner CPU / Kernel | `Intel(R) Xeon(R) 6975P-C` / `7.0.0-1018-aws` |
| Exit code / termination | `0` / `normal_exit` |
| Wall time | `11,871.188` s (`3h 26m 21s` job) |
| Peak `VmRSS` / `VmHWM` | `10,161,488` KiB / `10,161,488` KiB |
| Peak `RssShmem` | `1,770,036` KiB |
| Peak `VmSwap` / `time -v` majflt | `0` KiB / `0` |
| System swap delta | `0` pages |

---

## 3. Verdict

`BF_FWK=4` (`brainfreeze_fw4`) reproduced both the exact `comp9` binary hash and the exact `35 MB` output byte count and SHA-256 of `TASK015C` `brainfreeze_v1`, confirming zero unintended build or algorithmic drift from `bf_fwk_range.patch`.
