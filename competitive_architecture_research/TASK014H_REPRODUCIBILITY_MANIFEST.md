# TASK014H — Reproducibility Manifest

## 1. Git & Branch Provenance
- **Repository:** `https://github.com/Utkarsh-X/cmix`
- **Feature Branch:** `exp/task014h-provisioning-decision`
- **Base Commit (`TASK014G` HEAD):** `ae7725c16b9c9ffd4a25aa36eb83795716a761e8`
- **Research Branch (`TASK014F` HEAD):** `5139b7f18c090e620987d93fb8e70025d02ccf7f` (`research/neif2-task012-history`)
- **Master Branch:** `d093f0cae2017a62aaa4c9ba4ca493e16dda8591` local / `17a3915ea7eb84d735ca46bb0d325f67f53d46c2` `origin/master` (untouched)
- **Pinned Upstream (`cmix-neif-2.0`):** `35d1957a5074db802fc134126afc77b76d931761`
- **Preserved Production Patch:** `prod_bitlstm_reset_policy.patch` (LF SHA-256 `d17d15b3f58ed5a42f928064ea1bf612d6af19c29caa08af01bdc7ab9250995f`)

## 2. Official Pricing Retrieval Sources (Retrieved `2026-12-08`)
- **Hetzner Cloud (`CCX33`, `CCX43`, Volumes, Traffic, Stopped Billing):** `https://www.hetzner.com/cloud/`
- **AWS EC2 On-Demand (`r6i.xlarge`, `r6i.2xlarge`, `m6i.2xlarge`, `c6i.4xlarge`, `us-east-1`) & EBS `gp3`:** `https://aws.amazon.com/ec2/pricing/on-demand/`, `https://aws.amazon.com/ebs/pricing/`
- **Google Cloud Compute Engine (`n2-highmem-4`, `n2-highmem-8`, `c2-standard-8`, `us-central1`, `pd-ssd`):** `https://cloud.google.com/compute/vm-instance-pricing`

## 3. Core Formulas Used
- **Stream Scale Factor:** `501,062,281 / 35,000,000 = 14.316065`
- **Compute-Hours (P0 + P2):** `Builds_PGO_Prep + P0_Encode + P0_Decode + P2_Encode + P2_Decode (+ 1_Rerun_Encode)`
  - Optimistic: `3.0 + 36.5 + 32.0 + 36.5 + 32.0 = 140.0 h` (`176.5 h` with `+36.5 h` rerun)
  - Central: `4.0 + 46.5 + 44.0 + 46.5 + 44.0 = 185.0 h` (`231.5 h` with `+46.5 h` rerun)
  - Conservative: `6.0 + 60.0 + 58.0 + 60.0 + 58.0 = 242.0 h` (`302.0 h` with `+60.0 h` rerun)
- **Storage Hourly Equivalent (`100 GB`):** `Monthly_Rate_Per_GB × 100 / 730` (`$8.00/730 = $0.010959/hr` AWS `gp3`; `$17.00/730 = $0.023288/hr` GCP `pd-ssd`)
