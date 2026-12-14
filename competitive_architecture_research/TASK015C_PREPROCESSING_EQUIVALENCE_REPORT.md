# TASK015C — Full Official `enwik9` Preprocessing Equivalence Report

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK015C` — Phase 2 Preprocessing Equivalence Verification  
**Workflow Run:** `49156940473` (`prep_enwik9` job, `31m31s`, `✓` success)  
**Workflow Commit SHA:** `1c2470773fc5779bfc3d70db03a6909cdd5f493d`  
**Status:** `PREPROCESSING EQUIVALENCE VERIFIED` (`equivalent_to_neif2: true`)

---

## 1. Objective & Protocol

Before comparing `brainfreeze_v1` (`d4a1b800d38d66d0ed4509bd6e55ef8bd1553345`) against frozen `prod_p2_fw12` (built on pinned `cmix-neif-2.0` `35d1957a5074db802fc134126afc77b76d931761`) on any prefix of `coder_stream.bin`, both implementations must independently execute the complete official `enwik9` preprocessing pipeline on the canonical `1,000,000,000`-byte `enwik9` corpus and produce byte-identical intermediate and coder-stream outputs.

---

## 2. Canonical Input & Output Comparison (`bf_prep_provenance.json`)

| Artifact | Byte Size | Brainfreeze v1.0 SHA-256 | CMIX-NEIF 2.0 SHA-256 | Match |
|---|---:|---|---|---|
| `enwik9` (canonical input) | `1,000,000,000` | `159b85351e5f76e60cbe32e04c677847a9ecba3adc79addab6f4c6c7aa3744bc` | `159b85351e5f76e60cbe32e04c677847a9ecba3adc79addab6f4c6c7aa3744bc` | Exact |
| `dict` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` | Exact |
| `main_reordered` | `902,352,404` | `ca80ef9073428f2b0905ad71af4b60c0a814d9c979b1141e4839d187a6d947f9` | `ca80ef9073428f2b0905ad71af4b60c0a814d9c979b1141e4839d187a6d947f9` | Exact |
| `ready4cmix` | `797,096,359` | `2837ec8be1c3306ced5c96410ade22a31aab784bfe123e8a4e90aef803c7ffa5` | `2837ec8be1c3306ced5c96410ade22a31aab784bfe123e8a4e90aef803c7ffa5` | Exact |
| `coder_stream.bin` | `501,062,281` | `c35d3073eeba70f22a2e08a50202b53eb95466e3e9f1f2702f6f9b3f96fd8718` | `c35d3073eeba70f22a2e08a50202b53eb95466e3e9f1f2702f6f9b3f96fd8718` | Exact |

- **`equivalent_to_neif2`:** `true`

---

## 3. Brainfreeze Preprocessing Resource Telemetry (`bf_prep_telemetry.json`)

| Metric | Measured Value |
|---|---:|
| Wall time | `444.297` s |
| Peak `VmRSS` | `3,951,684` KiB (~3.77 GiB) |
| Peak `VmHWM` | `1,685,112` KiB (~1.61 GiB) |
| Peak `VmSwap` | `0` KiB |
| Major page faults (`time_v_majflt`) | `0` |
| System swap delta (`sys_swap_total_delta_pages`) | `0` |

---

## 4. Conclusion

Full official `enwik9` preprocessing is **byte-for-byte identical** between `brainfreeze_v1` and `cmix-neif-2.0` across `dict`, `main_reordered`, `ready4cmix`, and `coder_stream.bin` (`501,062,281` bytes). Same-prefix coder-stream screening (`10 MB` and `35 MB` of `coder_stream.bin`) is therefore strictly valid on identical byte offsets.
