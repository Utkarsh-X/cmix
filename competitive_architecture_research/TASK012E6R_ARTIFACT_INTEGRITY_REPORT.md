# TASK012E6R — Artifact Integrity and Reconciliation Report

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK012E6R`  
**Worktree / Branch:** `E:\compress-neif2-task012-history` (`research/neif2-task012-history`)

---

## 1. Component Gap Matrix CSV Repair (`TASK012E6_COMPONENT_GAP_MATRIX.csv`)

- **Defect Found by Research Agent:** Unquoted commas inside 3 data rows (`Preprocessing & Reordering`, `TF1 Transformer Backbone`, `BITLSTM`) caused column shifts (`13`, `10`, and `14` parsed columns instead of `9`).
- **Repair Applied:**
  - Preserved all `9` header column names (`Component`, `Official_Reference_Implementation`, `Our_Pinned_Source_Implementation`, `Our_Current_R4_Configuration`, `R4_Status`, `Published_Full_Scale_Evidence`, `Measured_Or_Estimated_Cost`, `Evidence_Quality_And_Limitations`, `Potential_Value_And_Next_Validation`).
  - Properly RFC-4180 quoted all multi-clause fields and inline numeric commas.
  - Added inline `ESTIMATE` / `MEASURED` / `INFERENCE` tags, clarified `Arithmetic Coder & Self-Extracting Packer` (`PRESENT_AND_ENABLED (coder) / PRESENT_BUT_DISABLED (packer)`), noted full `tf1_z3` memory components (`head_` `16 MiB` + `entries_` + vectors + `tmpfile()`), and added the `-c` prefix blockers (`tf1_gate` `E215` without `metablock::mk`, `tf1_prompt` hardcoded `enwik9` `page_` ranges, `tf1_z3` `PageEnd()`/`SeparatorIndices()` dependency).
- **Python `csv.reader` Validation:**
  - `TASK012E6_COMPONENT_GAP_MATRIX.csv`: `10` total rows (`1` header + `9` data rows), `9` columns per row, `0` malformed/shifted rows.
  - `TASK012E6_SOURCE_FILE_MANIFEST.csv`: `608` total rows (`1` header + `607` data rows), `4` columns per row, `0` malformed rows.

---

## 2. Research History Manifest Reconciliation (`RESEARCH_HISTORY_MANIFEST.md`)

- Inspected committed manifest via `git show HEAD:competitive_architecture_research/RESEARCH_HISTORY_MANIFEST.md` (at `94008c5`).
- Updated title from `(`TASK012A` – `TASK012E5C`)` to `(`TASK012A` – `TASK012E6R`)` and Section 3 scope note to `TASK012A`–`TASK012E6R`.
- Recorded `TASK012E6` commit hash `94008c5` in Row 14 and added Row 15 for `TASK012E6R`.
- Recorded locally retained official release artifacts in `/root/research/references/cmix-neif-2.0-official/`.

---

## 3. Official Reference Artifact Retention (`/root/research/references/cmix-neif-2.0-official/`)

Acquired and SHA-256 verified against `https://marwoelk.de/cmix-neif-2.0/SHA256SUMS` (never executed, kept outside Git history):

| Artifact | Retained Path | Size (Bytes) | Verified SHA-256 | `SHA256SUMS` Match |
|---|---|---:|---|---|
| `SHA256SUMS` | `/root/research/references/cmix-neif-2.0-official/SHA256SUMS` | `310` | `55b7f6aee9b33399be19b1696e7ff8a43542ad9b89a6401e157d1326f4a8a381` | Index file |
| `entry.env` | `/root/research/references/cmix-neif-2.0-official/entry.env` | `288` | `9a6fe49c9473b80dfa1eda04afcb7cff51991111f5c15be5774826d752caddf7` | Exact match |
| `comp9` | `/root/research/references/cmix-neif-2.0-official/comp9` | `4,042,564` | `976bf2d309707ab555e0c92720da5508ff0e5e6b846fc7082234262b06767f82` | Exact match |
| `archive9` | `/root/research/references/cmix-neif-2.0-official/archive9` | `89,346,392` | `88dd7087404122d010261e6855afd88875d34dde1f0539377d3e832fc0f6b3fd` | Exact match |

---

## 4. Technical Qualifications Recorded for Next Engineering Decision

1. **Gate 0 (`TASK012E4E` Option 3 PPMd Safe-Clamp) remains the immediate prerequisite** before any `>= 20 MB` run (`dyn_setze()` growth `64 MiB -> 256 MiB` and `DYN_KLEMME_KIB = 6.50 GiB` still require runtime verification past `DYN_HALTE`).
2. **Candidate 1 (`tf1_z3` + `tf1_gate`) requires a `-c` prefix adapter audit first** because `tf1_gate` aborts at token `4,097` (`E215`) when `metablock::mk` is inactive and `tf1_z3` depends on `PageEnd()`/`SeparatorIndices()` routing in `tf1_engine.cpp`.
3. **Minor diff-report nuance noted:** `neural_harness.patch` introduces `cmix_neural`; `cmix_neural_r0b` is introduced in `neural_tf1_only.patch`.
