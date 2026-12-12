# TASK015A — Reproducibility Manifest

## 1. Repository & Patch Provenance
- **Repository:** `Utkarsh-X/cmix`
- **Feature Branch:** `exp/task015a-prod-fw12` (branched from `research/neif2-task012-history` at `e25bedfe908edaaa5086eeaa20982364fece4f0f`)
- **Workflow Commit Evaluated in CI:** `aa03b080d269a3f3ce9fa12f7ec5127b3dbceffd`
- **Master Branch:** Untouched (`d093f0cae2017a62aaa4c9ba4ca493e16dda8591` local / `17a3915ea7eb84d735ca46bb0d325f67f53d46c2` `origin/master`)
- **New Patch:** `prod_fastweights_range.patch` (zero fuzz, LF SHA-256 `1a48ae0189f993c99b3e4deb7464988f353d0cc596fba1a2e443fc22f934523b`)
- **Preserved Production Patches:** `prod_bitlstm_reset_policy.patch` (`d17d15b3f58ed5a42f928064ea1bf612d6af19c29caa08af01bdc7ab9250995f`), `prod_screen_diag.patch` (`be8c5044faee6e66a5304817516501329a5fead26236255cc405da80272e7417`)

## 2. Canonical Inputs (`enwik9` `coder_stream.bin`)
- **Input SHA-256:** `c35d3073eeba70f22a2e08a50202b53eb95466e3e9f1f2702f6f9b3f96fd8718` (`501,062,281` bytes)
- **Weights SHA-256:** `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563`
- **Dictionary SHA-256:** `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535`

## 3. Binary & Archive Digests (`Run 49006631902`, `prefix_bytes=35000000`)

| Variant | `binary_sha256` | `archive_bytes` | `archive_sha256` |
|---|---|---:|---|
| `prod_p2` (r1) | `e63b50fcf2ade32581f0e7d607a4a96d06e935f23dc90f3e240b0c7ff56b46b9` | `5,777,700` | `742836de2d971327ef1ff3845fb3160176a10a4f04dc93df24412687492bed5c` |
| `prod_p2_fw8` (r1=r2) | `57e6f3b56282a218f2e3c7ce00f0ee0ee93947d2e45e5ac5c19d2470af555728` | `5,776,742` | `3a512660f54e0447bf38bcc9ef9dc27c15cc0d692c84025bbbe39af15a3accd3` |
| `prod_p2_fw12` (r1=r2) | `9ce34ba9a59223c9e9d2cb4e568d5193eceee35fe9eaeb25f9b39ef598d6ecb2` | `5,776,631` | `d88d2803aad13cc9d062d5a0b84f84cc8c55814ed9825f235cb1c19489fb7b10` |

## 4. CI Runs
- **10 MB Pilot:** `49001478032` (`https://github.com/Utkarsh-X/cmix/actions/runs/49001478032`)
- **35 MB Ablation:** `49006631902` (`https://github.com/Utkarsh-X/cmix/actions/runs/49006631902`)
