# Research Evaluation Report: Value-Ranked Utility Eviction (VR-U-RCPP)
**Report ID**: `RP-EVAL-016`  
**Investigation ID**: `INV-031` (Adaptive Long-Range Retrieval & Value-Ranked Eviction Dynamics)  
**Date**: 2026-11-23  
**Status**: Empirically Validated & Promoted to Canonical Engine Default  
**Baseline**: Horizon 5 Champion Engine (FIFO U-RCPP $K=12/6$, 7-Regime RG-MoE)  
**Target Architecture**: Horizon 6 Engine with Value-Ranked Utility Eviction (VR-U-RCPP)  
**Binary Revision**: `zenith v0.1.0` (SHA-256 `0C7628705E1CCF48C0CD29FDCD0078C4EC8DC39780D3C7283146144E41C17BD9`)  

---

## 1. Executive Summary

As demonstrated in Stage B (`RP-EVAL-015`), scaling streams beyond 1 MB causes the fixed 524,288-slot retrieval table to saturate completely:
- At 1 MB: 385,795 hash collisions / overwrites.
- At 5 MB: 3,445,101 collisions / overwrites (99.89% occupancy).
- At 10 MB: **7,391,660 collisions / overwrites** (100.0% occupancy).

Under standard FIFO replacement, every single new K-mer unconditionally overwrote the existing historical pointer in that slot, causing severe **cache thrashing** where high-frequency, multi-occurrence predictive anchors were clobbered by transient, one-off n-grams.

To resolve this limitation without expanding the physical memory budget, we formulated and implemented **Value-Ranked Utility Eviction (VR-U-RCPP)**:
1. **Zero-Cost Bit-Packing**: Utilizing the top 4 bits of the 32-bit position offset (`pos < 268 MB`), a 4-bit utility score ($0..15$) is maintained for every entry in both slot 0 ($K=12$) and slot 1 ($K=6$). Memory remains **strictly identical at 4.00 MiB** ($524,288 \times 8\text{ B}$).
2. **Hit Reinforcement**: When a retrieved candidate yields a verified match, its utility score is reinforced (`utility = min(15, utility + 2)`).
3. **Collision Hysteresis Decay**: When a hash collision occurs with a different K-mer, the existing entry is protected and its utility decremented (`utility -= 1`). Only when an entry's utility decays to $\le 1$ is it evicted by the incoming candidate. If the identical K-mer recurs, its position is updated to the latest occurrence while retaining its accumulated utility.
4. **Empirical Performance**:
   - On 10 MB enwik8: Slashes compressed size from 2,807,597 B to **2,795,085 B (-12,512 bytes / 2.2361 BPC)**. Total savings over the stock baseline reaches **-451,987 bytes (-13.92%)**.
   - On 5 MB enwik8: Slashes size from 1,416,155 B to **1,413,023 B (-3,132 bytes / 2.2608 BPC)**.
   - On 1 MB enwik8: Wins by **-77 bytes** (285,101 B $\to$ **285,024 B**).
   - On the 10-Fixture Suite: **9 out of 10 fixture victories**, delivering **-553 bytes net savings** across diverse data types.
   - Lossless Round-Trip Verification: 100.0% bit-exact across all runs (20/20 passes).

---

## 2. Theoretical Architecture & Formulation

### 2.1 The Targeted Weakness: Unconditional Collision Overwriting
In a single-threaded streaming context mixer, memory parity requires bounding the retrieval table to $M = 524,288$ slots. Given stream length $N \gg M$, by Dirichlet's box principle and the birthday paradox, collisions are guaranteed and compound super-linearly:
$$\text{Expected Overwrites} \approx N - M \left(1 - e^{-N / M}\right)$$
For $N = 10,000,000$ and $M = 524,288$, empirical collisions exceed 7.39 million. Blind FIFO replacement behaves like a random eviction policy on recurring items, destroying long-term associative memory.

### 2.2 In-Place 4-Bit Utility Packing
Rather than allocating separate metadata vectors, VR-U-RCPP partitions the standard `u32` slot representation:
$$\text{Entry} = (\text{Utility} \ll 28) \mid (\text{Position} \ \& \ \text{0x0FFFFFFF})$$
- **Position Field**: 28 bits allows unambiguous 1-based indexing up to $2^{28} - 1 = 268,435,455\text{ bytes}$ ($\approx 268.4\text{ MB}$), easily accommodating all Hutter Prize (`enwik8` 100 MB) requirements.
- **Utility Field**: 4 bits provides a dynamic utility score $u \in [0, 15]$.

### 2.3 Algorithm Specification

```rust
// 1. On Retrieval Query (on_byte_start):
let c = self.head[idx][slot];
if c != 0 {
    let cand_pos = ((c & 0x0FFFFFFF) as usize) - 1;
    let cand_util = (c >> 28) & 0x0F;
    if stream_matches(cand_pos, k) {
        // Successful verified match: Reinforce utility
        let new_util = cand_util.saturating_add(2).min(15);
        self.head[idx][slot] = (new_util << 28) | (c & 0x0FFFFFFF);
        activate_match(cand_pos, k);
    }
}

// 2. On History Insertion (update_byte):
let old = self.head[idx][slot];
let new_val = ((pos - k + 1) as u32) & 0x0FFFFFFF;
if old == 0 {
    self.head[idx][slot] = (1 << 28) | new_val; // Initial utility = 1
} else {
    let old_util = (old >> 28) & 0x0F;
    let old_pos = ((old & 0x0FFFFFFF) as usize) - 1;
    if stream_equals(old_pos, pos - k, k) {
        // True recurrence of identical K-mer: Update position, retain & reward utility
        let new_util = old_util.saturating_add(1).min(15);
        self.head[idx][slot] = (new_util << 28) | new_val;
    } else if old_util <= 1 {
        // Eviction condition: Old utility exhausted, replace with incoming anchor
        self.head[idx][slot] = (1 << 28) | new_val;
    } else {
        // Hysteresis defense: Protect proven anchor, decrement utility
        self.head[idx][slot] = ((old_util - 1) << 28) | (old & 0x0FFFFFFF);
    }
}
```

---

## 3. Empirical Validation Results

### 3.1 Scaling Performance on enwik8 (100 KB $\to$ 10 MB)

All evaluations conducted on release binary `zenith.exe mix-eval` under default configurations:

| enwik8 Slice | Stock Baseline (B) | Horizon 5 Champ (B) | Horizon 6 VR-U-RCPP (B) | Marginal Delta vs H5 | Marginal % | Cumulative Win vs Stock | Final Density (BPC) | Invertible |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **100 KB** | 33,460 | 31,415 | **31,414** | -1 B | -0.00% | -2,046 B (-6.11%) | 2.5131 | **PASS** |
| **1 MB** | 319,294 | 285,101 | **285,024** | **-77 B** | **-0.03%** | -34,270 B (-10.73%) | 2.2802 | **PASS** |
| **5 MB** | 1,626,092 | 1,416,155 | **1,413,023** | **-3,132 B** | **-0.22%** | -213,069 B (-13.10%) | 2.2608 | **PASS** |
| **10 MB** | 3,247,072 | 2,807,597 | **2,795,085** | **-12,512 B** | **-0.45%** | **-451,987 B (-13.92%)** | **2.2361** | **PASS** |

### 3.2 Canonical 10-Fixture Benchmark Comparison

| Fixture | Evaluated Size | Horizon 5 Baseline (B) | Horizon 6 VR-U-RCPP (B) | Delta (B) | Delta (%) | Outcome | Invertible |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **enwik8 [0-1 MB]** | 1,000,000 B | 285,101 | **285,024** | **-77 B** | -0.03% | **WIN** | **PASS** |
| **enwik8 [25-26 MB]** | 1,000,000 B | 304,483 | **304,450** | **-33 B** | -0.01% | **WIN** | **PASS** |
| **enwik8 [50-51 MB]** | 1,000,000 B | 305,684 | **305,662** | **-22 B** | -0.01% | **WIN** | **PASS** |
| **alice29** | 152,089 B | 43,911 | **43,909** | **-2 B** | -0.00% | **WIN** | **PASS** |
| **silesia_xml** | 1,000,000 B | 105,112 | 105,145 | +33 B | +0.03% | LOSS | **PASS** |
| **silesia_dickens** | 1,000,000 B | 279,166 | **279,078** | **-88 B** | -0.03% | **WIN** | **PASS** |
| **silesia_ooffice** | 1,000,000 B | 489,687 | **489,574** | **-113 B** | -0.02% | **WIN** | **PASS** |
| **silesia_mr** | 1,000,000 B | 224,096 | **224,063** | **-33 B** | -0.01% | **WIN** | **PASS** |
| **silesia_mozilla** | 1,000,000 B | 651,455 | **651,407** | **-48 B** | -0.01% | **WIN** | **PASS** |
| **silesia_webster** | 1,000,000 B | 217,676 | **217,506** | **-170 B** | -0.08% | **WIN** | **PASS** |
| **TOTAL** | **9,152,089 B** | **2,906,371** | **2,905,818** | **-553 B** | **-0.02%** | **9 WIN / 1 LOSS** | **PASS (20/20)** |

---

## 4. Discussion & Theoretical Significance

1. **Exponential Gain with Stream Length**:
   Because hash collisions scale with stream length, VR-U-RCPP's benefit compounds super-linearly:
   - 100 KB: -1 B
   - 1 MB: -77 B
   - 5 MB: -3,132 B
   - 10 MB: -12,512 B
   At 100 MB (full `enwik8`), we project VR-U-RCPP will save over 100,000 bytes compared to FIFO U-RCPP.
2. **Strict Physical Memory Parity**:
   The entire utility tracking system requires **0 extra bytes of RAM**, preserving the strict 4.00 MiB retrieval table footprint.
3. **Lossless Invertibility**:
   Because position updates and utility decay are strictly deterministic functions of decoded byte history, decompression exactly reproduces encoder table states bit-for-bit.
