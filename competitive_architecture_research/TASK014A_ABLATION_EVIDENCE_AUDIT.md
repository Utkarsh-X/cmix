# TASK014A — Published Ablation & Evidence Audit (`Ex-Girlfriend 1.0` & `2.0`)

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK014A`  
**Sources Audited:** `/root/ex-girlfriend-2.0-src/{README.md,EX-GIRLFRIEND.md,CHANGES.md,docs/EX-GIRLFRIEND-1.0.md,docs/BUILD.md,verification/*}`  

---

## 1. Evidence Classification Summary

| Evidence Tier | What It Covers | Basis |
|---|---|---|
| **Verified in repo (Source/Hash)** | `PORT_ENTRY=1` recipe (`EntryApply()`), exact `SemTable`/`FWK`/`BITL_SEQ` code, `makefile` PGO removal, `cut_dpath.py` Rule 4a, `weights` (`729694cb...`) & `pgo_data` (`cc1dc04e...`) byte-identity to `cmix-neif 2.0`, `training/` unmodified | Direct inspection (`diff -rq`, `sha256sum`, `src/`) |
| **Author-reported in repo (`verification/`)** | Full `enwik9` `archive9` (`88,983,124 B`), `comp9` (`4,057,131 B`), total `93,040,255 B`, encode `94.61 h` / `24.29 GiB`, decode `95.13 h` / `24.27 GiB` (`cmp -s` exit `0`), `archive9.cmix.temp` (`501,062,281 B`, `c35d3073...`) | `verification/{encode.log,encode_receipt.json,decode_receipt.json,result.json}` (`comp9`/`archive9`/`enwik9` binaries not in repo) |
| **Author-reported without raw logs (`README.md`)** | All `50 MB` coder-stream screens (`-5,573 B`, `-10,675 B`, `-508 B`, `-2,355 B`, `-1,218 B`), `±200 B` perturbation floor, `+3 h` FastWeights runtime estimate, `v1.0` screens | `README.md` & `docs/EX-GIRLFRIEND-1.0.md` (no raw screen logs, command lines, or RSS/timing CSVs in repo) |

---

## 2. Origin & Methodology of the `50 MB` Component Screens

- **Input stream:** First `50,000,000` bytes (`CMX_STOP_AT=50000000`, `src/runner.cpp:901-920`) of the `501,062,281`-byte preprocessed coder stream (`archive9.cmix.temp`).
- **Execution mode:** `comp9 -n STREAM OUT` (`CmxBedMain` / `CmxRunBed`, `src/runner.cpp:1300-1340`), **encoder-only** (no preprocessing, no decompression, `_exit(0)` at `50 MB`).
- **Repetitions & variance:** Author states **one run per row** with an approximate **`±200 B` run-to-run noise floor** (`README.md`). No repetition logs exist in the repository.
- **Non-additivity:** `README.md` explicitly warns that SEMCACHE benefits **accumulate over longer streams** (`501 MB` vs `50 MB`), so `50 MB` screen deltas **understate** full-stream SEMCACHE gains and **cannot** simply be summed to predict `88,983,124 B`.

| Screen Component (`README.md`) | Reported 50 MB Delta | Reported / Estimated Cost | Status |
|---|---:|---|---|
| Wider SEMCACHE (`kM=63,kFlip=15,2^25/2^26,kPre=512`) | `-5,573 B` | `~+2.2 GiB` (`+4.11 GiB` exact over NEIF 2.0) | Author-reported, single `-n` run |
| 2nd SEMCACHE (Layer 12) | `-5,323 B` alone / `-10,675 B` w/ wider | `~+6 GiB` (`+6.16 GiB` exact) | Author-reported, single `-n` run |
| Layer sweep (Layer 4 / 8 / 12) | `+751 B` / `-1,609 B` / `-5,323 B` | — | Author-reported, single `-n` run |
| 3rd SEMCACHE (Release key, diff seed) | `-508 B` (`-1,123 B` warm) | `~+6 GiB` (`+6.16 GiB` exact) | Author-reported, single `-n` run |
| FastWeights (`8` / `12` / `16` blocks vs `4`) | `-1,985 B` / `-2,355 B` / `-2,385 B` | `+6 MiB`, `~+3 h`/dir est. | Author-reported, single `-n` run |
| BITLSTM persistent state (`BITL_SEQ=0`) | `-1,218 B` | `0 B`, negligible CPU | Author-reported, single `-n` run |

---

## 3. Full `enwik9` Results (`Ex-Girlfriend 2.0` vs `1.0` vs `cmix-neif 2.0`)

- **`cmix-neif 2.0` (`README.md`):** `archive9 = 89,346,392 B` (`comp9` not listed here; payload `85,417,870 B`).
- **`Ex-Girlfriend 1.0` (`docs/EX-GIRLFRIEND-1.0.md`):** `archive9 = 91,778,237 B`, `comp9 = 3,995,122 B`, encode `61.13 h` (`9.965 GiB`), decode `67.12 h` (`9.955 GiB`).
- **`Ex-Girlfriend 2.0` (`verification/result.json`):** `archive9 = 88,983,124 B` (`-363,268 B` / `0.407%` vs `cmix-neif 2.0`), `comp9 = 4,057,131 B`, **Total = `93,040,255 B`**, encode `340,598 s` (`94.61 h`, `24.29 GiB`), decode `342,467.3 s` (`95.13 h`, `24.27 GiB`, `cmp -s` exit `0`), pinned single-core (`taskset -c 10` / `26`) on Threadripper 3970X.
