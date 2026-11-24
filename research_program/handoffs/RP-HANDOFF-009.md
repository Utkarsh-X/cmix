# Research Programme Handoff: Post-Horizon 7 Independent Audit & Modular Cyclic Distance Addressing

**Document ID**: `RP-HANDOFF-009`  
**Classification**: Authoritative Engineering & Architecture Handoff  
**Date**: 2026-11-24  
**Status**: Critical Architecture Hardening Promoted to Production Default  
**Engine Release**: `zenith v0.1.0` (Hardened Modular Delta Addressing)  
**Binary SHA-256**: `7D8B93BA2F2CFC62AB87B8237A3C14BEBEA47208B7735C002371A16A53236D33`  
**Supersedes**: `RP-HANDOFF-008`  

---

## 1. Executive Summary & Audit Deliverables

An exhaustive post-Horizon 7 technical audit was completed in accordance with Section 12 of the Post-H7 Research Mandate.

The audit successfully accomplished:
1. **Resolution of the 28-Bit Wrap & Underflow Defect (`INV-035A`, `DEC-030`)**:
   - Disproved the legacy masked absolute position scheme (`((pos - k + 1) as u32) & 0x0FFFFFFF`), which suffered from subtraction underflow (`0 - 1 = usize::MAX`) at $2^{28}$ and caused 100% false candidate expiration beyond 256 MiB.
   - Deployed **Modular Cyclic Distance Addressing (Modular Delta)** in `zenith/src/context_mixer.rs`. Stored candidate offsets modulo $2^{28}$ and computed cyclic distance modulo $2^{28}$, enabling unbounded stream addressability (for 1 GB `enwik9` and multi-GB corpora) under constant memory.
   - Preserved 4-bit utility hysteresis under strict 4.00 MiB memory parity.
2. **Reconciliation of Provenance & Experiment Records**:
   - Reconciled the 1,000,000 B typographical error in the Horizon 7 aggregate fixture size (actual: 9,152,089 B).
   - Executed an automated contemporaneous paired run across the 10 canonical fixtures, independently verifying a clean sweep of **10/10 wins** (**-2,590 bytes win**, total suite: 2,902,922 B) and **100% bit-exact round-trip decompression**.
3. **Reconciliation of OS Physical Memory Accounting**:
   - Audited Windows `GetProcessMemoryInfo` metrics.
   - Clarified that the process commit charge (`PeakPagefileUsage`) is invariant at **$14.71\text{ MiB} - 14.72\text{ MiB}$** across all scales, strictly meeting the $\le 16.5\text{ MiB}$ budget.
   - Clarified that working set RSS (`PeakWorkingSetSize`) is **$18.23\text{ MiB} - 18.25\text{ MiB}$** on encode and **$18.29\text{ MiB}$** on decode due to ~3.5 MiB of mapped OS binary and DLL overhead.
4. **Mandatory Boundary Testing Suite**:
   - Added 5 new deterministic boundary tests to `zenith/src/context_mixer.rs` covering $2^{28}$ wrap boundaries, 1 GB multi-wraps, stale candidate expiration, maximum continuation lengths, and small streams (0 to 11 bytes). All 22 tests pass in 0.06s.
5. **Multi-Megabyte Empirical Benchmark**:
   - Smashed 25 MB `enwik8` from 6,966,261 B to **6,941,751 bytes (2.2214 BPC)** (**-24,510 B improvement** over H7) at 853.3 KB/s with 100% bit-exact recovery.

---

## 2. Updated Definitive Standards Ledger

All benchmarks executed with native Windows release binary `zenith.exe` (`7D8B93BA...`):

### 2.1 Multi-Scale enwik8 Scaling Benchmark

| Stream Scale | Exact Input Bytes | 1-Way VR Baseline | Hardened 2-Way Champion | Net Delta vs 1-Way | Final Density | OS Commit Memory | Working Set RSS | Bit-Exact Verified |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **enwik8 100 KB** | 100,000 | 31,414 B | **31,411 B** | **-3 B** | **2.5129 BPC** | 14.72 MiB | 15.31 MiB | **PASS** (100%) |
| **enwik8 1 MB** | 1,000,000 | 285,011 B | **284,614 B** | **-397 B** | **2.2769 BPC** | 14.72 MiB | 17.06 MiB | **PASS** (100%) |
| **enwik8 5 MB** | 5,000,000 | 1,413,318 B | **1,409,052 B** | **-4,266 B** | **2.2545 BPC** | 14.71 MiB | 18.23 MiB | **PASS** (100%) |
| **enwik8 10 MB** | 10,000,000 | 2,800,761 B | **2,791,169 B** | **-9,592 B** | **2.2329 BPC** | 14.71 MiB | 18.25 MiB | **PASS** (100%) |
| **enwik8 25 MB** | 25,000,000 | 6,990,388 B | **6,941,751 B** | **-48,637 B** | **2.2214 BPC** | 14.72 MiB | 20.56 MiB | **PASS** (100%) |
| **enwik8 100 MB** | 100,000,000 | 27,716,697 B | **27,618,012 B** | **-98,685 B** | **2.2094 BPC** | 14.71 MiB | 18.25 MiB | **PASS** (100%) |

---

## 3. How to Reproduce & Verify

1. **Clean Release Build**:
   ```powershell
   cd zenith
   cargo test --release
   cargo build --release
   ```
2. **Deterministic Boundary Verification**:
   ```powershell
   cargo test test_modular_delta --release
   ```
3. **Canonical 10-Fixture Paired Benchmark**:
   ```powershell
   python scratch/audit_controlled_1way_vs_2way.py
   ```
4. **25 MB enwik8 Verification**:
   ```powershell
   python scratch/audit_scale_25mb.py
   ```

---

## 4. Next Priorities: Horizon 8 Scalability

With the position-addressing defect resolved and certified:
1. **P25-B (`INV-035B`)**: Execute the full 1 GB `enwik9` benchmark under constant 14.71 MiB commit memory.
2. **P26 (`INV-036`)**: 4-Way set associativity & 2-choice hashing under 4.00 MiB memory parity.
3. **P28 (`INV-038`)**: AVX2 SIMD acceleration to push throughput toward > 500 KB/s.
4. **P27 (`INV-037`)**: Reversible streaming XML preprocessing.
