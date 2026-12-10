# TASK014I — Synthetic CRIU Smoke-Test Plan

## 1. Purpose
Verify whether standard GitHub-hosted Linux runners (`ubuntu-24.04`) support **cross-job CRIU checkpoint and restore** on a deterministic multi-threaded workload **before** integrating CMIX/NEIF.

## 2. Synthetic Test Process (`criu_smoke_test/`)
1. **Deterministic Multi-Threaded Worker (`synth_worker.c`):**
   - Spawns `N=2` deterministic worker threads with fixed PRNG seed.
   - Allocates and touches a deterministic memory buffer (e.g., `64 MiB`) retained across checkpoint/restore.
   - Maintains an open output file (`output.bin`) at a known byte offset, flushing deterministically at checkpoint barriers.
   - Executes deterministic compute steps (`step 0 .. 999`), pausing/signaling at `step 500` for checkpointing.
2. **Control Run (Uninterrupted):**
   - Runs `step 0 .. 999` end-to-end in Job 1; records control `output.bin` size and SHA-256.
3. **Job 1 — Checkpoint:**
   - Runs `criu check` and inspects kernel (`uname -r`), `CONFIG_CHECKPOINT_RESTORE`, `/proc/sys/kernel/yama/ptrace_scope`, and CPU flags. **Fails closed** if CRIU is unsupported.
   - Starts `synth_worker`, lets it reach `step 500`, runs `criu dump --shell-job` (with `sudo` / required capabilities) into `ckpt_dir/`.
   - Compresses `ckpt_dir/` (`tar -I zstd -cf ckpt.tar.zst`), records compressed size, checkpoint duration, and SHA-256, and uploads `ckpt.tar.zst` + `output.bin` partial state as a workflow artifact.
4. **Job 2 — Cross-Job Restore:**
   - Runs on a **fresh GitHub-hosted runner** (separate job).
   - Downloads `ckpt.tar.zst` and `output.bin`, verifies SHA-256, extracts `ckpt_dir/`.
   - Runs `criu restore`, lets `synth_worker` finish `step 500 .. 999`, and exits cleanly.
   - Verifies restored `output.bin` SHA-256 **matches the uninterrupted control SHA-256 byte-for-byte**.

## 3. Required Telemetry
Record: CRIU version, kernel version, CPU capabilities, checkpoint duration, compressed checkpoint size, artifact upload/download durations, restore duration, peak `VmRSS`, disk usage, exit status, and control vs restored output SHA-256.

## 4. Fail-Closed Gate
- If `criu check` or cross-job `criu restore` fails (e.g., due to kernel namespaces, `ptrace_scope`, or container/VM restrictions on GitHub-hosted runners), the smoke test reports **`FAIL / UNSUPPORTED`** and **does not proceed** to CMIX CRIU integration.
