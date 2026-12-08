# TASK014F — Reproducibility Manifest

## 1. Repository and Branch Provenance
- **Repository:** `Utkarsh-X/cmix`
- **Base Research Branch (`TASK014E`):** `research/neif2-task012-history` at `f9694eda01c47b21741586d0c9d54ade45a84e5a`
- **Experimental Branch (`TASK014F`):** `exp/task014f-production-bitlstm-screen`
- **Final Reviewed Feature Commit (`TASK014F`):** `5139b7f18c090e620987d93fb8e70025d02ccf7f`
- **Merged Commit (`research/neif2-task012-history`):** `5139b7f18c090e620987d93fb8e70025d02ccf7f` (fast-forward merge; current research HEAD)
- **Master Branch:** Untouched (`d093f0cae2017a62aaa4c9ba4ca493e16dda8591` local / `17a3915ea7eb84d735ca46bb0d325f67f53d46c2` on `origin/master`)
- **Workflow Commit Evaluated in CI:** `6a778e5446354d92ae1696490ed19423b6ebe469`

## 2. Canonical Inputs and Preprocessing Provenance (Shared Across Run `47891606196` and Run `48013478423`)

| Artifact | Size (bytes) | SHA-256 |
|---|---|---|
| `enwik9` | `1,000,000,000` | `159b85351e5f76e60cbe32e04c677847a9ecba3adc79addab6f4c6c7aa3744bc` |
| `derived_dict.bin` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| `.main_reordered` | `902,352,404` | `ca80ef9073428f2b0905ad71af4b60c0a814d9c979b1141e4839d187a6d947f9` |
| `.ready4cmix` | `797,096,359` | `2837ec8be1c3306ced5c96410ade22a31aab784bfe123e8a4e90aef803c7ffa5` |
| `coder_stream.bin` | `501,062,281` | `c35d3073eeba70f22a2e08a50202b53eb95466e3e9f1f2702f6f9b3f96fd8718` |
| `upstream_tarball` | N/A | `62da32b97f9909ce5f2d4988a84e1b9cfbff4c9947538cbc6659a2915b024874` |
| `weights` (`english.bin` / `paq8` weights) | N/A | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |

## 3. Production Patches Applied (`AUX_BUILD=0`)

| Patch | SHA-256 | Role |
|---|---|---|
| `prod_bitlstm_reset_policy.patch` | `d17d15b3f58ed5a42f928064ea1bf612d6af19c29caa08af01bdc7ab9250995f` | Compile-time `BITLSTM_PERIODIC_RESET` and `BITLSTM_RESET_ON_SLOT_SWITCH` policy flags |
| `prod_screen_diag.patch` | `be8c5044faee6e66a5304817516501329a5fead26236255cc405da80272e7417` | `CMX_STOP_AT` encoder-side early-stop screening hook and `[BITL_TRACE]` instrumentation |

## 4. Binary and Output Digests (`Run 48013478423`, `prefix_bytes=35000000`)

| Variant | `binary_sha256` | `archive_bytes` | `archive_sha256` (r1 = r2) |
|---|---|---|---|
| `prod_p0` | `5d9e3463c4f92cc12b8c7dbf1631b199bdac5adb72cee3f49cc6b3c715548868` | `5,778,717` | `68e119c6049ff26f5ab2d0fd21c04bf00a98d6b886cbe8c03dfe685efd9ef9e6` |
| `prod_p1` | `b38770af6ae36f7e386032c3d231e0532a552c3769e0d335b097a78cae6233aa` | `5,777,700` | `da1c4f6bc8372d76c2b81d5740d2bcfa3205cdc2f1a15e939a0f28db5d3e747d` |
| `prod_p2` | `e63b50fcf2ade32581f0e7d607a4a96d06e935f23dc90f3e240b0c7ff56b46b9` | `5,777,700` | `742836de2d971327ef1ff3845fb3160176a10a4f04dc93df24412687492bed5c` |

## 5. Reproduction Command (CI Dispatch)
```bash
gh workflow run neif2-benchmark.yml --ref exp/task014f-production-bitlstm-screen \
  -f prefix_bytes=35000000 \
  -f 'variants=["prod_p0","prod_p1","prod_p2"]' \
  -f repeats=2 \
  -f run_decode=false
# Note: --max-wall-s 12600 is configured in .github/workflows/neif2-benchmark.yml step args.
```
