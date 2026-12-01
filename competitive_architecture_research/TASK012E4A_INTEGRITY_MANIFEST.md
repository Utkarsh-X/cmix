# TASK012E4A — INTEGRITY MANIFEST

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `012E4A` — BITLSTM Feature-Contract and Calibration Decision Audit  
**Workspace:** `/root/cmix-neif-2.0-neural-stage3-diagnostics-validation/`  
**Execution Mode:** Strictly read-only source audit and offline trace analysis (zero builds, zero binary modifications, zero runtime compression/decompression)

---

## 1. Upstream, Production & Diagnostic Workspace Immutability

- **Pinned Upstream (`/root/cmix-neif-2.0-src/`):** Commit `35d1957a5074db802fc134126afc77b76d931761`, tree `0084a8876b81e7eac41903337dbb8b4762f0e6c7`, `git status -s = ""` (clean, pre & post).
- **Stage 3 Production Workspace (`/root/cmix-neif-2.0-neural-stage3/`):** Untouched (`git status -s` SHA-256 = `7d1b4812adc29d568a1853191907dc66862828c6a18293d9206b6d40879c2271`, identical pre & post).
- **Stage 3 Diagnostic Workspace (`/root/cmix-neif-2.0-neural-stage3-diagnostics/`):** Untouched.
- **Stage 2 / Stage 1 / Stage 0 Workspaces:** Untouched.

---

## 2. Production, Diagnostic Binaries & Patch Hashes

| Component | Path | Size (B) | SHA-256 (Verified Unchanged) |
|---|---|---:|---|
| Stage 3 Production `R2` | `/root/cmix-neif-2.0-neural-stage3/cmix_neural_r2` | `444,344` | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` |
| Stage 3 Production `R3` | `/root/cmix-neif-2.0-neural-stage3/cmix_neural_r3` | `499,896` | `118b1afd3f567e272c5dda5ab82e660b50b778ffebc0f40cdae60170e5715604` |
| Stage 3 Patch (`neural_bitlstm.patch`) | `/root/cmix-neif-2.0-neural-stage3/neural_bitlstm.patch` | `4,744` | `674f7f6f297da38af8744fd1c2041bdb638eeff71953e1cd87bd69f8268d9344` |
| Diagnostic `R2D` Binary | `/root/cmix-neif-2.0-neural-stage3-diagnostics/cmix_neural_r2d` | `454,008` | `b8883ff47fc0f926337714d9d4e16f8b132129894713f4b5de239a6a65e25092` |
| Diagnostic `R3D` Binary | `/root/cmix-neif-2.0-neural-stage3-diagnostics/cmix_neural_r3d` | `513,272` | `830e5df1521f979f2747e5613898f421f03ae218d31fcd286d37855d2788bc7b` |
| Diagnostic Patch | `/root/cmix-neif-2.0-neural-stage3-diagnostics-validation/neural_bitlstm_diagnostics.patch` | `51,140` | `004a8cb360f8ecadfe19b446d9cdb928dd0ba35b4658818af94b77f5c58bfbe1` |

---

## 3. Existing `012E3-DIAG` Evidence Verified Pre-Analysis

All `19` top-level `012E3-DIAG` artifacts/assets and all `128` run trace/summary/restore artifacts across `results_012e3_diag/{100kb,1mb}_{r2d,r3d}_{comp,dec}/` matched `TASK012E3_DIAG_INTEGRITY_MANIFEST.md` with **`0` size or SHA-256 mismatches**:

| Top-Level `012E3-DIAG` Input | Size (B) | SHA-256 |
|---|---:|---|
| `TASK012E3_DIAG_BITLSTM_PREDICTION_ATTRIBUTION.md` | `36,963` | `74d86c1f259fdcef7fc400e358545225196717190f2d15a58f0b3a930ba41f3e` |
| `TASK012E3_DIAG_RAW_RESULTS.csv` | `3,597` | `ffe1ab306cf66eb708435e3fc7bc69ef84a857b2e9f03ff175f23df2b1d287fc` |
| `TASK012E3_DIAG_FEATURE_STATS.csv` | `64,951` | `5718ea8e46fe1423dd058e79b5291e1234d9f8daa36696b8720c6e6bc513c4b1` |
| `TASK012E3_DIAG_PROBABILITY_COMPARISON.csv` | `20,191` | `3856b2395def3a4f8db34b1d42b8a9b993641ff1d722241c68a8979b66d9f0bb` |
| `100kb_r2d_comp/diag_trace_p32.bin` | `1,732,440` | `7dc9917f69547b0678d1e6b4f40cd9c870ba83f71f823f11d405566034e64c90` |
| `100kb_r3d_comp/diag_trace_p32.bin` | `1,732,440` | `d3814e0409de7ad48dee08cccd9ae1df6fa272336b554c6eef82e7a607967ddf` |
| `1mb_r2d_comp/diag_trace_p32.bin` | `18,478,292` | `6fa03c403b29b1f6188317be7f26cdd540c296eda811e94d0a286a47f70ef69f` |
| `1mb_r3d_comp/diag_trace_p32.bin` | `18,478,292` | `f58f459e314526cdbe0ce2c45a56f180f0a2c7f101fb677581c9ab3f4d94684b` |

---

## 4. `TASK012E4A` Deliverables Generated (`/root/cmix-neif-2.0-neural-stage3-diagnostics-validation/`)

| Deliverable | Size (B) | SHA-256 |
|---|---:|---|
| `TASK012E4A_BITLSTM_FEATURE_CONTRACT_AND_CALIBRATION_AUDIT.md` | `24,508` | `020d45f082fcbf5e597adbb603ec49a00c7a1b869934285f38145f6b4fdff708` |
| `TASK012E4A_ALPHA_SENSITIVITY.csv` | `20,700` | `6deb4b95dd4cc6eee05eb3478f412fac98fc9347a6ba1cbc0699064efe7ed08d` |
| `TASK012E4A_SEMCACHE_FEATURE_ONLY_FEASIBILITY.md` | `8,564` | `2fcfe07058a8379b3ca7d066f8d134c9b5def6d9056ae3386218c5dbd9ee7a45` |
| `TASK012E4A_INTEGRITY_MANIFEST.md` | Self-referential | Recorded post-copy |

---

## 5. Non-Modification & Non-Execution Confirmation

- Zero builds, recompilations, patch edits, weight edits, calibration edits, SEMCACHE activations, `hidC` changes, or compression/decompression executions occurred.
- No `4MB`, `10MB`, or Task `012E4` runtime work was initiated.
- All temporary offline Python scripts in agent scratch space were cleaned up after verification.
