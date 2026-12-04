# TASK012E8 — Archive Neutrality Validation Report

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK012E8` (Phase E)  
**Research Branch:** `research/neif2-task012-history`  
**Worktree:** `E:\compress-neif2-task012-history`  
**Verdict:** **`BLOCKED`** *(Phase E gated on Phase D observing a live `64 -> 128 MiB` resize within `<= 17,000,000` bytes; live resize requires `dyn_uhr >= 11,469,824` [`~18.44 MB` raw], so `19,000,000` bytes must be authorized in a follow-up task.)*

---

## 1. Phase E Gate Status

Per `TASK012E8` Section 6 ("Proceed only if Phase D successfully observed a live resize"), Runs A, B, C (`Option 2` control), and D (independent decompression) were **not executed** because Phase D was blocked by the `17,000,000`-byte fixture ceiling (`dyn_uhr` needed `11,469,824` model bytes vs `~10,576,000` max at `17 MB`).

## 2. Diagnostic Parity Observation

- `r4_opt3_16mb_diag.cmix` (`opt3_diag`, `1652b63e...`, `1,913,318` B, SHA-256 `abdb288c05b2676384ff7abbdd2c50b130b007fb01b41069b9b853180899c7e1`) matched `r4_opt3_16mb_1.cmix` (`opt3`, `8187831d...`) **byte-for-byte**, verifying that `ppmd_option3_diag_trace.patch` introduces zero coder/model drift.

## 3. Recommended Follow-Up

Authorize a `19,000,000`-byte (`19 MB`) `enwik8` prefix (`~11.82M` model bytes `> 11,469,824`) for Option 3 (`opt3_diag` / `opt3`) vs Option 2 (`4d11f5b6...`) to observe the first live `64 -> 128 MiB` `dyn_setze()` transition and verify `SHA256(Option3) == SHA256(Option2)`.
