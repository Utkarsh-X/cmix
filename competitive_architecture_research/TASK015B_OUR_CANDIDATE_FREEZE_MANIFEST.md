# TASK015B — Our Candidate (`P2 + FWK12`) Freeze Manifest

## 1. Frozen Source & Patch Provenance
- **Repository:** `https://github.com/Utkarsh-X/cmix`
- **Research Branch:** `research/neif2-task012-history`
- **Frozen Commit SHA:** `11c4f302ef24790fa119f0dcef3a9c09c2526cce` (`TASK015A` merged)
- **Pinned Upstream Base (`cmix-neif-2.0`):** `35d1957a5074db802fc134126afc77b76d931761`
- **Master Branch (untouched):** `d093f0cae2017a62aaa4c9ba4ca493e16dda8591` (local) / `17a3915ea7eb84d735ca46bb0d325f67f53d46c2` (`origin/master`)
- **R4 Research Patch (`neural_bitlstm_persist.patch`, untouched):** LF SHA-256 `8f8c5d2119f92bca71bf9b7ea9da1cc237e6e56a1960bc6245fd52e4dacd2ab2`

## 2. Production Patches & Build Configuration (Release vs Screen)

| Patch | LF SHA-256 | Included in Release Build? |
|---|---|---|
| `prod_bitlstm_reset_policy.patch` | `d17d15b3f58ed5a42f928064ea1bf612d6af19c29caa08af01bdc7ab9250995f` | **YES** |
| `prod_fastweights_range.patch` | `1a48ae0189f993c99b3e4deb7464988f353d0cc596fba1a2e443fc22f934523b` | **YES** |
| `prod_screen_diag.patch` | `be8c5044faee6e66a5304817516501329a5fead26236255cc405da80272e7417` | **NO** (excluded from release build) |

- **Release Compiler Flags (`AUX_BUILD=0`):**
  `PROD_BITLSTM_DEFINES="-DBITLSTM_PERIODIC_RESET=0 -DBITLSTM_RESET_ON_SLOT_SWITCH=1 -DPROD_FWK=12"`
  *(No `-DPROD_SCREEN_DIAG=1`, no `CMX_STOP_AT`, no `[BITL_TRACE]`.)*
- **Build Command:** `bash ./build_and_construct_comp.sh` (full official pipeline: `prof_gen` -> `prof_use` -> LTO -> packer -> embedded hints/weights).
- **Canonical Input (`enwik9`):** `1,000,000,000` B, SHA-256 `159b85351e5f76e60cbe32e04c677847a9ecba3adc79addab6f4c6c7aa3744bc`.
- **Canonical `enwik9` `coder_stream.bin` (for reference only, not for cross-compressor comparison):** `501,062,281` B, SHA-256 `c35d3073eeba70f22a2e08a50202b53eb95466e3e9f1f2702f6f9b3f96fd8718`.

## 3. Screening Evidence (`TASK015A`, Non-Official `35 MB` Screen)
- `prod_p2_fw12` (`CMX_STOP_AT=35000000`, Run `49006631902`, `2/2` deterministic): `5,776,631` B (`d88d2803aad13cc9d062d5a0b84f84cc8c55814ed9825f235cb1c19489fb7b10`), **`-1,069` B vs `prod_p2`**, **`-2,086` B (`-0.03610%`) vs `prod_p0`**, `VmRSS=10,224,816 KiB`, `VmSwap=0`.
