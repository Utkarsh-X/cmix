# TASK015B — Runtime and Resource Feasibility

## 1. Status Matrix

| Gate | Status | Basis |
|---|---|---|
| **Source Audit** | **`SOURCE VERIFIED`** | `RileyLeff/cmix-neif-brainfreeze` (`d4a1b800d38d66d0ed4509bd6e55ef8bd1553345`, `v1.0`) & `Sejder/fx2-cmix-T2` (`c604748e...`) verified |
| **Build Gate** | **`BUILD BLOCKED`** *(pending review/auth)* | `TASK015B` prohibits builds/modifications before audit review |
| **Development Screen** | **`SCREEN READY`** *(once authorized)* | Both `P2 + FWK12` and `Brainfreeze v1.0` (`~9.69 GiB` RSS) fit inside free `15 GiB` GitHub-hosted `ubuntu-24.04` runners for bounded `<= 35 MB` screens |
| **Full `enwik9` Qualification** | **`INFRASTRUCTURE BLOCKED`** | Requires continuous `~50–55 h` encode + `~50–55 h` decode per compressor (~`200–220 h` total for head-to-head) on `>= 16–32 GiB` non-timeout Linux host/VM (`TASK014H`) |

## 2. Resource Comparison (`enwik9`)

| Compressor | Peak RSS | Peak Temp Disk | Encode Time | Decode Time | Fits 6h Hosted Runner? |
|---|---|---|---|---|---|
| **`P2 + FWK12`** *(est. from `TASK014H`/`TASK015A`)* | `~9.75+ GiB` *(full unmeasured)* | `~13 GB` | `~43–60 h` *(est.)* | `~32–58 h` *(est.)* | **NO** |
| **`Brainfreeze v1.0`** *(author-reported HPJA `c2d`)* | `9.69 GiB` (`10,162,092 KiB`) | `12.48 GB` (`8.06 GB` decomp) | `51.84 h` (`186,607 s`) | `52.28 h` | **NO** |

## 3. Infrastructure Path Forward
- **Zero-cost (`$0`) GitHub Actions:** Suitable for bounded `<= 35 MB` **Experiment A** screens only (e.g., testing `Brainfreeze` innovations like `FX2_ACT_U8` or `BFSGA002` weights or `FWK=12` on top of `Brainfreeze`!).
- **Full `enwik9` head-to-head (Experiment B):** Requires owner provisioning authorization for a dedicated non-timeout Linux VM/host (e.g., `Hetzner CCX33`/`CCX43`, `TASK014H`). No paid resources provisioned in `TASK015B`.
