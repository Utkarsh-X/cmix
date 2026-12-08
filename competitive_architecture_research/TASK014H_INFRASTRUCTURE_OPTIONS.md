# TASK014H — Infrastructure Options Comparison

**Retrieval Date for All Cloud Pricing:** `2026-12-08`  
**Status:** Research & planning only — **no resources provisioned, started, or purchased.**

---

## 1. Memory Tier Classification (Critical Qualification Rule)

`TASK014F` measured `10,224,152–10,226,720 KiB` (~`9.75 GiB`) peak `VmRSS` during a `35,000,000`-byte `CMX_STOP_AT` screen. That measurement does **not** prove `32 GiB` RAM is sufficient for the full `501,062,281`-byte `coder_stream.bin` + `archive9` packaging/decoding lifecycle. Accordingly, options are classified into three tiers:

1. **Minimum Candidate (`32 GiB` RAM):** Suitable for a fail-closed memory qualification run (and full run only if observed peak RSS remains safely below `24–26 GiB` with `VmSwap=0`).
2. **Recommended Headroom Candidate (`64 GiB` RAM or `32 GiB` with `64 GiB` fallback):** Preferred if full-stream PPMd growth pushes RSS beyond `24–26 GiB`, or if the owner chooses to avoid mid-run re-provisioning risk.
3. **Larger Fallback (`>= 64–128 GiB` RAM):** Triggered only if the fail-closed memory gate aborts on `32 GiB` or `64 GiB`.

---

## 2. Concrete Provider & Instance Options

### Option A1 — Hetzner Cloud `CCX33` (32 GiB Dedicated vCPU)
- **Provider / Instance:** Hetzner Cloud `CCX33` (Dedicated vCPU, General Purpose)
- **Region / AZ Assumption:** EU-Central (`fsn1`, `nbg1`, or `hel1`)
- **CPU:** 8 dedicated AMD vCPUs
- **RAM:** 32 GB
- **Storage:** 240 GB local NVMe SSD included; optional Hetzner Cloud Volume block storage at **€0.0572 / GB-month** (net, billed hourly)
- **Multi-Day Uptime:** Yes; no forced 6-hour job timeout
- **Network / Egress:** Inbound and internal traffic free; **20 TB/month** outbound included in EU-Central (`€1.00/TB` overage)
- **On-Demand Compute Price:** **€0.1891 / hour** (net excl. VAT; 730-hour monthly equivalent `€138.04 / month`, verify exact regional cap in Hetzner Cloud Console)
- **Stopped Billing Rule:** **Powering off does NOT stop billing.** Resources remain allocated; you must **delete/destroy** the server (optionally after snapshotting) to stop hourly charges.
- **Account / Quota Restrictions:** Requires active Hetzner Cloud account with verified payment method and default server/vCPU quota; VAT applies by customer billing country; US/APAC DCs have different pricing/egress caps.
- **Official Pricing Source:** `https://www.hetzner.com/cloud/` (retrieved `2026-12-08`)

### Option A2 — AWS EC2 `r6i.xlarge` (32 GiB Memory-Optimized) and `c6i.4xlarge` (Compute-Optimized)
- **Provider / Instance:**
  - `r6i.xlarge` (Minimum 32 GiB candidate): **4 vCPUs** (Intel Xeon Scalable Ice Lake), **32 GiB RAM**, EBS-only — **$0.252 / hour** On-Demand
  - `m6i.2xlarge` (Balanced 32 GiB): **8 vCPUs**, **32 GiB RAM**, EBS-only — **$0.384 / hour** On-Demand
  - `c6i.4xlarge` (Compute-optimized 32 GiB): **16 vCPUs**, **32 GiB RAM**, EBS-only — **$0.680 / hour** On-Demand
- **Region / AZ Assumption:** `us-east-1` (N. Virginia), Linux, Shared Tenancy
- **Storage:** Amazon EBS `gp3` at **$0.08 / GB-month** (3,000 baseline IOPS and 125 MB/s throughput free; `100 GB gp3` = `$8.00/mo` ≈ `$0.0110/hr`). Per-second billing (60 s minimum).
- **Multi-Day Uptime:** Yes; no forced job timeout
- **Network / Egress:** First **100 GB/month** Internet Data Transfer Out free globally; overage ~$0.09/GB (archive + logs < 1 GB, so $0 egress expected).
- **Stopped Billing Rule:** **Stopping the EC2 instance immediately stops compute billing**; attached EBS volumes and public IPv4 addresses continue billing until deleted/released.
- **Account / Quota Restrictions:** New AWS accounts may have low On-Demand vCPU service quotas requiring a free quota increase request; taxes/VAT vary by billing address.
- **Official Pricing Source:** `https://aws.amazon.com/ec2/pricing/on-demand/` and `https://aws.amazon.com/ebs/pricing/` (retrieved `2026-12-08`)

### Option A3 — Google Cloud Compute Engine `n2-highmem-4` (32 GiB) and `c2-standard-8` (32 GiB)
- **Provider / Instance:**
  - `n2-highmem-4`: **4 vCPUs**, **32 GiB RAM** — **~$0.2620 / hour** On-Demand (`~$191.28/mo` before SUD)
  - `c2-standard-8`: **8 vCPUs**, **32 GiB RAM** — **~$0.4176 / hour** On-Demand (`~$304.85/mo` before SUD)
- **Region / AZ Assumption:** `us-central1` (Iowa)
- **Storage:** Persistent Disk SSD (`pd-ssd`) at **$0.17 / GB-month** (`100 GB` = `$17.00/mo` ≈ `$0.0233/hr`)
- **Multi-Day Uptime:** Yes; no forced job timeout (standard non-Spot VM)
- **Stopped Billing Rule:** Stopping the VM stops compute billing; `pd-ssd` continues billing until deleted.
- **Official Pricing Source:** `https://cloud.google.com/compute/vm-instance-pricing` (retrieved `2026-12-08`)

### Option B — 64 GiB RAM Fallback / Headroom Tier
If full `enwik9` memory exceeds `32 GiB` safe headroom (`>24–26 GiB` RSS), the concrete 64 GiB candidates are:
- **Hetzner Cloud `CCX43`:** 16 dedicated AMD vCPUs, **64 GB RAM**, 360 GB NVMe SSD — **€0.3766 / hour** (net, 730-hour monthly equivalent `€274.92/mo`).
- **AWS EC2 `r6i.2xlarge` (`us-east-1`):** 8 vCPUs, **64 GiB RAM**, EBS `gp3` (`$0.08/GB-mo`) — **$0.504 / hour** On-Demand.
- **GCP `n2-highmem-8` (`us-central1`):** 8 vCPUs, **64 GiB RAM**, `pd-ssd` (`$0.17/GB-mo`) — **~$0.5241 / hour** On-Demand.

### Option C — User-Managed Self-Hosted Linux Machine / Runner
- **Hardware Requirements:** Dedicated x86_64 Linux host (`Ubuntu 24.04` LTS), **`>= 32 GiB` RAM minimum (`64 GiB` recommended)**, **`>= 60–100 GiB` free NVMe/SSD**, reliable UPS/power and cooling, stable wired broadband for corpus/artifact sync.
- **Execution / Availability:** Continuous 7–13 day uninterrupted run capability via `systemd-run` / `tmux`, zero incremental cloud fee if existing hardware is owned, optional registration as a private GitHub Actions self-hosted runner (not registered in `TASK014H`).
- **Limitation:** None of the currently inspected local machines (`15.3 GiB` Windows host, `9.7 GiB` WSL `Ubuntu-24.04`) meet this spec.

---

## 3. Summary Recommendation
- **Most Cost-Efficient Dedicated Cloud Option:** **Hetzner Cloud `CCX33` (32 GiB, €0.1891/hr, 240 GB NVMe included)** with **`CCX43` (64 GB, €0.3766/hr)** as the immediate fallback if the fail-closed memory gate approaches `32 GiB` limits.
- **Alternative if US Enterprise Cloud Account Already Exists:** **AWS `r6i.xlarge` ($0.252/hr + `gp3`)** with **`r6i.2xlarge` ($0.504/hr)** as 64 GiB fallback (advantage: stopping instance pauses compute billing cleanly).
