# TASK014F — Full Canonical `enwik9` Preprocessing & Pilot Manifest (Stages B & C)

**Branch:** `exp/task014f-production-bitlstm-screen`  
**Pilot CI Run:** `47891606196` (`neif2-47891606196-1`, https://github.com/Utkarsh-X/cmix/actions/runs/47891606196)  
**Workflow Commit:** `e98ac1e882bb306be42551f48eee8d2712f10e77`

---

## 1. Canonical `enwik9` Preprocessing Artifacts (`prep_enwik9`)

- **Preprocessing Wall Time:** `369.347 s` (~`6.15 min`)
- **Preprocessing Peak `VmRSS`:** `4,558,080 KiB` (`~4.35 GiB`), `VmSwap = 0`, `time_v_majflt = 0`

| Artifact | Size (Bytes) | SHA-256 | Notes |
|---|---:|---|---|
| `enwik9` | `1,000,000,000` | `159b85351e5f76e60cbe32e04c677847a9ecba3adc79addab6f4c6c7aa3744bc` | Canonical `enwik9.zip` |
| `derived_dict.bin` (`.dict`) | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` | Exact match with `dictionary/english.dic` |
| `.main_reordered` | `902,352,404` | `ca80ef9073428f2b0905ad71af4b60c0a814d9c979b1141e4839d187a6d947f9` | After `census`, `split4Comp`, `cmtidx`, `reorder` |
| `.ready4cmix` | `797,096,359` | `2837ec8be1c3306ced5c96410ade22a31aab784bfe123e8a4e90aef803c7ffa5` | After `phda9_prepr` + `.intro` + `.coda` |
| `coder_stream.bin` (`temp_path`) | `501,062,281` | `c35d3073eeba70f22a2e08a50202b53eb95466e3e9f1f2702f6f9b3f96fd8718` | Exact match with `training/bitl/record/training.txt:7` |

---

## 2. Stage C `prod_p0_pilot` (`20,000,000` Coder-Input Bytes)

- **Consumed / Output:** `input_bytes_consumed = 20,000,000`, `coder_out_bytes = 3,367,549` (`40a3fc8bbd38521e4bf1d22755ea4cd452f720ae390a9dcc9fa69c292478fb15`)
- **Slot Transition:** `[BITL_TRACE] switch from=0 to=1 bit_i=30989312 nbuf=0 cleared=0` (~12.8 MB into `coder_stream.bin`)
- **Summary:** `bit_i = 46,383,040`, `slot = 1`, `periodic_resets = 45,296`, `switch_resets = 0`
- **Runtime & Memory:** `wall_seconds = 4956.488 s` (~82.6 min), `VmRSS = 10,226,292 KiB` (~9.75 GiB), `RssShmem = 2,949,692 KiB`, `VmSwap = 0`
- **Stage D Sizing Decision:** Extrapolating `82.6 min` at `20 MB` to `50 MB` yields `~206.5 min` + `~5 min` build (`~211.5 min`), which risks hitting `--max-wall-s 12600` (`210 min`) on shared runners. Selecting **`35,000,000` bytes (`35 MB`, ~`145 min` + `5 min` = `~150 min`)** gives a `~60 min` safety margin while capturing `~22.2 MB` of Slot 1 post-switch history. (Slot 1 -> Slot 2 at `bit_i ~ 1.048B` / `~310 MB` is outside hosted-runner limits and will be explicitly noted as out of reach for this screen.)
