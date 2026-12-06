# TASK014C — Independent Review Record

**Branch:** `exp/task014c-bitlstm-19m` (`90168c414c0c52a106e1ccc2a2badfdf1200c3fb` at audit time)  
**Reviewer:** `TASK014C Independent Reviewer` (`71199c6e-d8a4-4d5c-91e6-944b26afc76e`)  
**Remote CI Run Audited:** `47662893066` (`neif2-47662893066-1`)

---

## 1. Independent Audit Checklist

1. **Patch Isolation (`neural_bitlstm_persist.patch`):** **PASS**
   - Unchanged vs `8d9486b244e09a45f47a0645e79af513570aa85e` (`git diff` empty).
   - Isolated to `makefile`, `src/bit_head.cpp`, `src/bit_head.h`, and `src/transformer.h` behind `NEURAL_BITLSTM_PERSIST_STATE`.
   - LF-normalized SHA-256 `8f8c5d2119f92bca71bf9b7ea9da1cc237e6e56a1960bc6245fd52e4dacd2ab2` matches `aggregate_report.json`.
2. **TASK014B Manifest Update (`TASK014B_REPRODUCIBILITY_MANIFEST.md`):** **PASS**
   - Verified `8d9486b244e09a45f47a0645e79af513570aa85e` (`research/neif2-task012-history` == `origin/research/neif2-task012-history`) and untouched `master` SHAs (`d093f0cae2017a62aaa4c9ba4ca493e16dda8591` local, `17a3915ea7eb84d735ca46bb0d325f67f53d46c2` origin).
3. **Raw CSV & Ablation Report (`TASK014C_RAW_RESULTS.csv`, `TASK014C_19MB_ABLATION_RESULTS.md`):** **PASS**
   - All 6 rows (`opt3` enc r1/r2/dec, `opt3_bitl_persist` enc r1/r2/dec) match `aggregate_report.json` and `enc-*/provenance.json` + `archive.cmix` with zero discrepancies:
     - `opt3`: `2,266,554` B (`721b75e943ac8499bfef4f43180253d1ecdff7ac6a085affc45742ef8246c462`), `2/2` deterministic, lossless decode `19,000,000` B, `max_VmRSS_kib = 5,772,100`, `max_RssShmem_kib = 131,072`, `0` swap/`time_v_majflt`.
     - `opt3_bitl_persist`: `2,266,239` B (`891864f5f70e921b80220f25bc0d32234cf5a17fcb386cbfd74f9c2454fbff4d`), `2/2` deterministic, lossless decode `19,000,000` B, `max_VmRSS_kib = 5,772,864`, `max_RssShmem_kib = 131,072`, `0` swap/`time_v_majflt`.
   - Derived calculations (`+315 B`, `-0.01390%`, `16.58 B/MB`, `+764 KiB`, `+0.013%`, `-1144.970 s`) and scope boundaries (no extrapolation to full `enwik9` or full `-e` pipeline) verified accurate.
4. **Reproducibility Manifest (`TASK014C_REPRODUCIBILITY_MANIFEST.md`):** **PASS**
   - All corpus, upstream, patch stack, and CI binary SHA-256 digests match `aggregate_report.json`.
5. **Git Cleanliness:** **PASS**
   - `master` and `origin/master` untouched; `exp/task014c-bitlstm-19m` clean prior to adding this review record.

---

## 2. Final Verdict

**PASS** — `exp/task014c-bitlstm-19m` is approved to merge into `research/neif2-task012-history`.
