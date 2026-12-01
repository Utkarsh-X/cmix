# TASK012E0 — INTEGRITY MANIFEST

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** Task Order `012E0` — BITLSTM (`BITLSTM32`) Read-Only Architecture Audit  
**Workspace:** `/root/cmix-neif-2.0-neural-stage2-validation/`  
**Execution Mode:** Strictly read-only (zero source modifications, zero builds, zero compression/decompression executions)

---

## 1. Upstream Repository State (Before & After Audit)

- **Repository Path:** `/root/cmix-neif-2.0-src/`
- **Pinned HEAD Commit (Pre & Post):** `35d1957a5074db802fc134126afc77b76d931761`
- **Git Tree Hash (Pre & Post):** `0084a8876b81e7eac41903337dbb8b4762f0e6c7`
- **Git Working Tree (`git status -s`, Pre & Post):** `<clean / empty>`

---

## 2. Stage 2 Production Workspace & Binaries (Before & After Audit)

- **Workspace Path:** `/root/cmix-neif-2.0-neural-stage2/`
- **`git status -s` (Pre & Post):** Unchanged (`14` existing Stage 2 `M` files: `makefile`, `src/bit_head.h`, `src/coder/decoder.cpp`, `src/coder/encoder.cpp`, `src/console_progress.h`, `src/predictor.cpp`, `src/runner.cpp`, `src/tf1/opt/model_opt.cpp`, `src/tf1/tf1_engine.cpp`, `src/tf1/tf1_gate.cpp`, `src/tf1/tf1_prompt.cpp`, `src/tf1/tf1_prompt.h`, `src/tf1/tf1_z3.cpp`, `src/transformer.h`; existing untracked: `TASK012B_*`, `cmix.map`, `cmix_neural_r0b`, `cmix_neural_r1`, `cmix_neural_r2`, `neural_fastweights.patch`, `results/`, `stage2_artifacts/`).

| Binary | Path | Size (B) | SHA-256 (Pre & Post Verified) |
|---|---|---:|---|
| Stage-2 `R1` | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r1` | `433,080` | `aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8` |
| Stage-2 `R2` | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r2` | `444,344` | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` |

---

## 3. Audit Deliverables (`TASK012E0`)

Created in `/root/cmix-neif-2.0-neural-stage2-validation/`:

| Deliverable | Size (B) | SHA-256 |
|---|---:|---|
| `TASK012E0_BITLSTM_SOURCE_LIFECYCLE_INTEGRATION_AUDIT.md` | `35,400` | `57104bf1c8c22ac6632cdbd1162a3eca3e26146a9d7714333f73d72b5654717a` |
| `TASK012E0_INTEGRATION_MAP.md` | `7,762` | `30562798f2d2865d77c5c2bdf14b056a9726231cf5b3811a188f84ddc3085c4c` |
| `TASK012E0_INTEGRITY_MANIFEST.md` | See file post-write stat | Self-referential (this manifest) |

---

## 4. Temporary Notes / Scripts & Non-Modification Confirmation

- **Permanent Scripts or Notes Added Outside Deliverables:** None. Ephemeral Python/PowerShell read-only inspection queries ran in memory, and temporary staging files in the agent scratch directory were removed immediately after copying the deliverables.
- **Explicit Confirmation:** Zero source files, headers, makefiles, patches, binaries, test fixtures, or prior validation artifacts were created, edited, rebuilt, or executed across `/root/cmix-neif-2.0-src/`, `/root/cmix-neif-2.0-neural-stage2/`, or `/root/cmix-neif-2.0-neural-stage2-validation/`.
