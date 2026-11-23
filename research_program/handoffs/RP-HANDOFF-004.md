# ENGINEERING HANDOFF: RP-HANDOFF-004
## Technical Specification & Integration Package for Unified Stratified Retrieval (U-RCPP) in Zenith Horizon 3.2

**Author:** Independent Research & Architecture Discovery Agent  
**Date:** 2026-11-23  
**Status:** READY FOR CANONICAL INTEGRATION / PRODUCTION DEFAULT  
**Target Engine:** `zenith` (High-Ratio Balanced Lossless Compression Engine)  
**Evaluations:** `RP-EVAL-010` (`INV-021`), `DEC-021`  

---

### 1. Executive Summary & Research Hypothesis

#### 1.1 The Architectural Dilemma
In Horizon 2 and 3, two competing retrieval architectures emerged:
1. **Dedicated Single $K=6$ (`DEC-019`)**: Allocated all 524,288 slots to short phrases ($K=6$). Minimized collision rates on general natural language text, saving 5,443 to 5,612 B/MB on Wikipedia, but lost 2,942 bytes on structured XML templates.
2. **Hierarchical Cascading Retrieval (H-RCPP, `DEC-018`)**: Partitioned the 524,288 slots into two separate 262,144-slot tables ($K=12$ and $K=6$). Captured long-range structural schemas on XML (saving 2,942 bytes), but suffered a **Memory Division Collision Penalty** on natural text because halving the short-head table doubled load factor and increased collisions by $6.8\times$ ($131\text{k} \to 902\text{k}$).

#### 1.2 The U-RCPP Solution
**Unified Stratified Retrieval (U-RCPP)** co-locates two retrieval scales ($K=12$ and $K=6$) within a single 524,288-bucket hash table:
$$\text{Table} \in \mathbb{R}^{524288 \times 2}$$
- Slot `[0]`: 1-way candidate for Long Head ($K=12$).
- Slot `[1]`: 1-way candidate for Short Head ($K=6$).
- **Total Physical Memory**: Exactly 524,288 buckets $\times$ 2 words $\times$ 4 bytes = **4,194,304 bytes (4.00 MiB)**.

By granting **both** scales the full 524,288-slot address space, U-RCPP reduces hash collisions by 58% on enwik8 while maintaining access to 12-byte structural schemas.

---

### 2. Empirical Verification Across Benchmark Suites

Evaluated across 10 diverse corpus fixtures (50 release-binary runs) under strict memory parity:

| Corpus Fixture | Data Type | Single K=8 (Baseline) | Single K=6 (Discovered) | H-RCPP (Dual) | **U-RCPP (Unified)** | **Net Win vs Baseline** |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| **enwik8 [0-1 MB]** | Wikipedia Prose | 300,487 B | 295,002 B | 295,195 B | **294,367 B** | **-6,120 B** |
| **enwik8 [25-26 MB]** | Wikipedia Disjoint | 319,587 B | 314,144 B | 314,466 B | **313,560 B** | **-6,027 B** |
| **enwik8 [50-51 MB]** | Wikipedia Disjoint | 320,976 B | 315,364 B | 315,643 B | **314,821 B** | **-6,155 B** |
| **alice29.txt** | Literary Prose | 45,776 B | 45,278 B | 45,162 B | **45,148 B** | **-628 B** |
| **silesia/xml** | Structured Markup | 112,665 B | 112,701 B | 109,723 B | **109,648 B** | **-3,017 B** |
| **silesia/dickens** | 19th Century Text | 291,824 B | 288,130 B | 288,132 B | **287,304 B** | **-4,520 B** |
| **silesia/ooffice** | Office XML/Document | 498,055 B | 495,815 B | 496,099 B | **495,473 B** | **-2,582 B** |
| **silesia/mr** | Medical Imaging Binary | 228,792 B | 228,233 B | 228,268 B | **228,223 B** | **-569 B** |
| **silesia/mozilla** | Source Code & Tar Archive | 654,988 B | 655,041 B | 654,732 B | **654,200 B** | **-788 B** |
| **silesia/webster** | English Dictionary | 226,992 B | 224,161 B | 223,359 B | **222,828 B** | **-4,164 B** |
| **TOTAL (10 Fixtures)** | Multi-Domain Corpus | 2,999,142 B | 2,973,869 B | 2,970,779 B | **2,965,572 B** | **-34,570 B** |

#### Key Empirical Milestones
- **10/10 Unanimous Dominance**: Outperformed Single $K=6$ on every tested fixture (-8,297 bytes total savings).
- **XML Schema Recovery**: Matches and surpasses H-RCPP on Silesia XML, dropping archive size from 112,701 B to **109,648 B (-3,053 B win, 0.8772 BPC)**.
- **Calibrated Confidence**: Setting `rcpp_confidence_factor = 45` achieves **293,617 B (2.3489 BPC)** on enwik8 [0-1 MB], extracting an additional -1,674 bytes across fixtures.
- **Invertibility**: 50/50 test passes ($100.0\%$) with bit-exact round-trip verification.

---

### 3. Implementation Requirements & Critical Invariants

#### 3.1 The Query-Before-Update Timing Invariant (`INV-021`)
**Mandatory Requirement**: In a 1-way table, table slot insertion MUST occur *after* the query at the current stream position $pos$.
If insertion occurs prior to querying, the most recently completed $K$-mer at offset $pos-K$ overwrites the slot. Because $(pos-K)+K = pos$, candidate validity $(c\_start + K) < pos$ fails identically, causing 0% continuation recall on periodic sequences with period $P \le K$.

```rust
// Inside on_byte_start():
// 1. Advance active match
if self.match_len >= k { ... }

// 2. Query hash table if no active match
if self.match_len < k {
    // Check Long Head (K=12) via slot [0]
    ...
    // Check Short Head (K=k, e.g. 6) via slot [1]
    ...
}

// 3. Update table AFTER query
if pos >= 12 {
    let idx = fnv_hash(pos - 12, 12) & mask;
    self.head[idx][0] = (pos - 12 + 1) as u32;
}
if pos >= k {
    let idx = fnv_hash(pos - k, k) & mask;
    self.head[idx][1] = (pos - k + 1) as u32;
}
```

#### 3.2 Canonical Configuration in `MixerConfig`
```rust
impl Default for MixerConfig {
    fn default() -> Self {
        Self {
            learning_rates: [16, 32, 48, 64, 80, 96, 64, 128, 48, 160],
            initial_weights: [100, 150, 200, 250, 300, 300, 200, 350, 150, 400],
            apm_rate: 32,
            match_confidence_factor: 60,
            rcpp_confidence_factor: 45,       // Calibrated Horizon 3.2 standard
            rcpp_min_len: 6,                 // Short head K=6
            rcpp_window_size: 0,             // 0 = unbounded, or 2097152 for 11.6 MB capped RAM
            hrccp_enabled: false,            // Retired in favor of unified table
            urcpp_enabled: true,             // Canonical Horizon 3.2 default
            arm_enabled: false,              // Rejected via Martingale Invariant (DEC-022)
            ...
        }
    }
}
```

---

### 4. Resource Accounting & Constraints

- **Table RAM**: Exactly $524,288 \times 8\text{ bytes} = 4,194,304\text{ bytes}$ (4.00 MiB).
- **Process Peak RSS**: Strictly bounded at $16.5 \pm 0.8\text{ MB}$ ($\ll 10\text{ GB}$).
- **Single-Core Speed**: Encode $> 710\text{ KB/s}$, Decode $> 720\text{ KB/s}$ on modern x86-64.

---

### 5. Recommended Next Engineering & Research Experiments

1. **Inter-Byte Recurrent State Tracking (`INV-024`)**:
   Having proven that intra-byte bit residuals are martingale differences (`DEC-022`), investigate recurrent context vectors conditioned across word/token boundaries (lag-8, lag-16).
2. **Scale-Stratified Dynamic Retrieval Gating (`INV-023`)**:
   Provide separate probability inputs for Long Head ($p_{\text{rcpp, long}}$) and Short Head ($p_{\text{rcpp, short}}$) into the neural mixer, enabling the RG-MoE to assign independent weights in Tag vs Long Match vs Short Match regimes.

---
*Verified and submitted by the Independent Research Agent.*
