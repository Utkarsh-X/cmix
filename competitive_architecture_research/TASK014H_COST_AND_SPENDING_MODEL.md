# TASK014H — Provider-Specific Total Cost & Spending Controls

**Pricing Retrieval Date:** `2026-12-08`  
**Scope:** Primary qualification (**P0 + P2** only). Optional **P1** is excluded from the primary budget and shown separately.  
**Authorization Status:** **PROPOSED ONLY — NOT AUTHORIZED.**

---

## 1. Cost Model Assumptions & Formulas
- **Billable VM-hours (Sequential, 1 VM):** Equal to `Total Compute-Hours` (`140.0 h` Optimistic base, `185.0 h` Central base, `231.5 h` Central + rerun, `302.0 h` Conservative + rerun).
- **Billable VM-hours (Parallel, 2 VMs):**
  - On **Hetzner** (where stopped VMs still bill) or **AWS/GCP** (if VM 1 is stopped/deleted immediately when finished): Sum of VM 1 hours + VM 2 hours equals `Total Compute-Hours` (with small ~1–2h setup overlap).
- **Storage Sizing:** `100 GB` persistent SSD (`gp3` on AWS `$8.00/mo` = `$0.0110/hr`; `pd-ssd` on GCP `$17.00/mo` = `$0.0233/hr`; Hetzner `CCX33`/`CCX43` include `240 GB`/`360 GB` local NVMe at `$0` extra, plus optional `100 GB` Hetzner Volume `€5.72/mo` for post-deletion artifact retention).
- **Egress:** Corpus download is inbound (free). Uploading `archive9` (~`115–120 MB` × 2) + logs (~`< 500 MB`) is `< 1 GB` total -> **$0.00** under Hetzner `20 TB` free and AWS `100 GB` free.
- **Taxes:** All quoted cloud prices are **net (excluding VAT/sales tax)**.

---

## 2. Provider-Specific Cost Scenarios (P0 + P2)

### Scenario 1 — Sequential P0 + P2 on 1 VM (32 GiB Minimum Tier)

| Provider & Instance | Rate (Compute + 100GB Disk) | Optimistic Base (`140.0 h`) | Central Base (`185.0 h`) | Central + Rerun (`231.5 h`) | Conservative + Rerun (`302.0 h`) |
|---|---|---:|---:|---:|---:|
| **Hetzner `CCX33`** (32 GB, 240 GB NVMe incl.) | `€0.1891/hr` (+`€0` disk) | **€26.47** | **€34.98** | **€43.78** | **€57.11** |
| **AWS `r6i.xlarge`** (32 GiB + 100 GB `gp3`) | `$0.252/hr` + `$0.0110/hr` | **$36.82** | **$48.66** | **$60.88** | **$79.43** |
| **GCP `n2-highmem-4`** (32 GiB + 100 GB `pd-ssd`) | `$0.262/hr` + `$0.0233/hr` | **$39.94** | **$52.78** | **$66.05** | **$86.16** |

*Note: On Hetzner, adding a `100 GB` backup Volume for 1 week adds `~€1.32` (`€5.72/mo × 7/30.4`). On AWS/GCP, retaining `100 GB` EBS/PD for 48 hours between runs adds `$0.53` (AWS) or `$1.12` (GCP).*

### Scenario 2 — Parallel P0 + P2 on 2 VMs (32 GiB Minimum Tier)
- **Compute-hours:** Same (`140.0–302.0 h`), **Elapsed time:** halved (`2.9–7.5 days`), **Storage:** 2× `100 GB` disks during active window (`+$1–$3` on AWS/GCP).
- Total cost is within **$1–$5** of Sequential (provided the faster-finishing VM is stopped/deleted promptly).

### Scenario 3 — 64 GiB RAM Fallback Tier (Recommended Headroom if >32 GiB Needed)

| Provider & Instance | Rate (Compute + 100GB Disk) | Optimistic Base (`140.0 h`) | Central Base (`185.0 h`) | Central + Rerun (`231.5 h`) | Conservative + Rerun (`302.0 h`) |
|---|---|---:|---:|---:|---:|
| **Hetzner `CCX43`** (64 GB, 360 GB NVMe incl.) | `€0.3766/hr` | **€52.72** | **€69.67** | **€87.18** | **€113.73** |
| **AWS `r6i.2xlarge`** (64 GiB + 100 GB `gp3`) | `$0.504/hr` + `$0.0110/hr` | **$72.10** | **$95.28** | **$119.22** | **$155.53** |
| **GCP `n2-highmem-8`** (64 GiB + 100 GB `pd-ssd`) | `$0.5241/hr` + `$0.0233/hr` | **$76.64** | **$101.27** | **$126.72** | **$165.31** |

### Scenario 4 — Optional P1 (Excluded from Primary Budget)
Adding **P1** adds `~90.5 h` (Central) to `~118 h` (Conservative), increasing total cost by **+50%**:
- Hetzner `CCX33`: `+€17.11` to `+€22.31` | Hetzner `CCX43`: `+€34.08` to `+€44.44`
- AWS `r6i.xlarge`: `+$23.80` to `+$31.03` | AWS `r6i.2xlarge`: `+$46.61` to `+$60.77`

---

## 3. Audit of `TASK014G`'s `$25–$75` Estimate
- `TASK014G` estimated `$25–$75` using an informal `$0.15–$0.35/hr` assumption over `160–215 h`.
- **Verification Verdict:** **Partially substantiated ONLY for the 32 GiB tier under Optimistic-to-Central assumptions** (Hetzner `CCX33` `€26.47–€57.11`, AWS `r6i.xlarge` `$36.82–$60.88`).
- It is **NOT substantiated** if: (1) Conservative runtime (`302 h`) occurs (`$79–$86` on AWS/GCP 32 GiB), (2) the **64 GiB fallback** is required (`€53–€114` Hetzner, `$72–$165` AWS/GCP), or (3) VAT/taxes or optional P1 apply.

---

## 4. Proposed Spending & Shutdown Controls (Policy Only — Not Configured)
1. **Proposed Hard Spending Ceiling (P0 + P2):**
   - **32 GiB Tier (`CCX33` / `r6i.xlarge`):** **`$85 USD` (or `€65 EUR`)** net (covers Central + Rerun with margin).
   - **64 GiB Tier (`CCX43` / `r6i.2xlarge`):** **`$165 USD` (or `€120 EUR`)** net (covers Conservative + Rerun).
   - **Owner Approval Gate:** Ceiling cannot be raised without explicit owner approval; **0** resources may be provisioned without preflight cost confirmation.
2. **Billing Alerts (where supported, e.g., AWS Budgets / GCP Budgets):** Configure notifications at **50%**, **75%**, and **90%** of the approved ceiling.
3. **Concurrency Cap:** Maximum **1 VM** (Sequential) or **2 VMs** (Parallel, only if explicitly authorized).
4. **Idle Auto-Shutdown & Hetzner Deletion Rule:**
   - On AWS/GCP: Auto-stop VM after **2 hours** of CPU `< 5%` once `comp9`/`archive9` is not running.
   - On Hetzner: Since stopped servers still bill, trigger an **alert + artifact offload check** after 2 hours idle, then **delete the server only after owner confirms artifacts are backed up**.
5. **Failure & Retention Policy:**
   - **Never** blindly restart an interrupted encoder in the same directory; preserve partial logs/outputs, diagnose root cause, and obtain owner go-ahead.
   - **Never** auto-delete unique `archive9`, decoded `enwik9`, `comp9`, or raw telemetry logs; clean up cloud volumes/VMs only after explicit owner sign-off that hashes and artifacts are safely archived.
