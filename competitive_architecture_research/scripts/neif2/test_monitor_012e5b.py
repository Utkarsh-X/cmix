#!/usr/bin/env python3
"""Unit and harmless dummy-child integration tests for run_012e5_10mb_instrumented.py."""
import csv
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

MON_DIR = "/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64-validation/monitor_012e5b"
sys.path.insert(0, MON_DIR)
import run_012e5_10mb_instrumented as mon  # noqa: E402


def make_synthetic_proc(base, meminfo_text, vmstat_text="pswpin 0\npswpout 0\n", swaps_text="Filename\tType\tSize\tUsed\tPriority\n/dev/sdc\tpartition\t3145728\t0\t-2\n", procs=None):
    os.makedirs(base, exist_ok=True)
    with open(os.path.join(base, "meminfo"), "w") as f:
        f.write(meminfo_text)
    with open(os.path.join(base, "vmstat"), "w") as f:
        f.write(vmstat_text)
    with open(os.path.join(base, "swaps"), "w") as f:
        f.write(swaps_text)
    for pid, pinfo in (procs or {}).items():
        pdir = os.path.join(base, str(pid))
        os.makedirs(pdir, exist_ok=True)
        if pinfo.get("status") is not None:
            with open(os.path.join(pdir, "status"), "w") as f:
                f.write(pinfo["status"])
            if pinfo.get("chmod0"):
                os.chmod(os.path.join(pdir, "status"), 0)
        if pinfo.get("stat") is not None:
            with open(os.path.join(pdir, "stat"), "w") as f:
                f.write(pinfo["stat"])


class TestMonitor012E5B(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="test_012e5b_")

    def tearDown(self):
        # Restore permissions so rmtree succeeds
        for dp, dns, fns in os.walk(self.tmp):
            for n in dns + fns:
                try:
                    os.chmod(os.path.join(dp, n), 0o755)
                except Exception:
                    pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_01_02_03_04_meminfo_parsing_and_swap_calc(self):
        p = os.path.join(self.tmp, "proc1")
        make_synthetic_proc(
            p,
            "MemTotal:       10182300 kB\nMemFree:         8000000 kB\nMemAvailable:    9000000 kB\n"
            "SwapCached:            0 kB\nSwapTotal:       3145728 kB\nSwapFree:        3145728 kB\nShmem:              3576 kB\n",
        )
        mi = mon.read_meminfo(proc_root=p)
        self.assertEqual(mi["swap_total_kb"], 3145728)
        self.assertEqual(mi["swap_free_kb"], 3145728)
        self.assertEqual(mi["swap_used_kb"], 0)
        self.assertIsNone(mon.evaluate_abort_condition(mi, {"VmRSS": 1000, "VmSwap": 0}, 0, 65544))

        # Nonzero system swap (268 KiB) with process VmSwap = 0 must abort
        make_synthetic_proc(
            p,
            "MemTotal:       10182300 kB\nMemFree:         8000000 kB\nMemAvailable:    9000000 kB\n"
            "SwapCached:           12 kB\nSwapTotal:       3145728 kB\nSwapFree:        3145460 kB\nShmem:              3576 kB\n",
        )
        mi2 = mon.read_meminfo(proc_root=p)
        self.assertEqual(mi2["swap_used_kb"], 268)
        reason = mon.evaluate_abort_condition(mi2, {"VmRSS": 5574440, "VmSwap": 0}, 0, 65544)
        self.assertEqual(reason, "Swap detected: sys=268 proc=0")

    def test_05_independent_process_vmswap_detection(self):
        mi = {"swap_used_kb": 0}
        reason = mon.evaluate_abort_condition(mi, {"VmRSS": 100000, "VmSwap": 64}, 0, 65544)
        self.assertEqual(reason, "Swap detected: sys=0 proc=64")

    def test_06_07_missing_inaccessible_and_raced_pids(self):
        p = os.path.join(self.tmp, "proc_race")
        make_synthetic_proc(
            p,
            "SwapTotal: 100 kB\nSwapFree: 100 kB\n",
            procs={
                101: {"status": "Name:\tdummy_a\nVmRSS:\t   1024 kB\nVmSwap:\t      0 kB\n"},
                102: {"status": "Name:\tdummy_b\nVmRSS:\t   2048 kB\nVmSwap:\t    268 kB\n"},
                103: {"status": None},  # missing status file -> simulates disappeared PID
                104: {"status": "Name:\tsecret\nVmRSS:\t100 kB\nVmSwap:\t100 kB\n", "chmod0": True},
            },
        )
        inv = mon.scan_process_swap_inventory(proc_root=p)
        # Note: as root in WSL2, chmod 000 may still be readable; also test PermissionError explicitly via mock
        self.assertGreaterEqual(inv["scanned"], 2)
        self.assertGreaterEqual(inv["raced_or_inaccessible"], 1)
        self.assertEqual(inv["inventory"][0]["pid"], 102)
        self.assertEqual(inv["inventory"][0]["vmswap_kb"], 268)

        orig_open = open
        def flaky_open(path, *a, **kw):
            if path.endswith("/102/status"):
                raise PermissionError("simulated EACCES")
            return orig_open(path, *a, **kw)
        with mock.patch("builtins.open", side_effect=flaky_open):
            inv2 = mon.scan_process_swap_inventory(proc_root=p)
        self.assertGreaterEqual(inv2["raced_or_inaccessible"], 2)

    def test_08_paired_utc_and_monotonic_timestamps(self):
        t0 = time.monotonic()
        u1, m1 = mon.capture_paired_ts(t0)
        time.sleep(0.05)
        u2, m2 = mon.capture_paired_ts(t0)
        self.assertTrue(u1.endswith("+00:00"))
        self.assertTrue(u2.endswith("+00:00"))
        self.assertGreater(m2, m1)

    def test_09_abort_snapshot_before_child_termination_dummy_proc(self):
        p = os.path.join(self.tmp, "proc_abort")
        rdir = os.path.join(self.tmp, "run_abort")
        # Dummy stat line with 12+ fields after ')'
        stat_line = "999 (python3) S 1 1 1 0 -1 0 100 0 0 0 0 0 0 0 20 0 1 0 10 0 0 18446744073709551615\n"
        make_synthetic_proc(
            p,
            "MemTotal: 10182300 kB\nMemFree: 8000000 kB\nMemAvailable: 9000000 kB\n"
            "SwapCached: 0 kB\nSwapTotal: 3145728 kB\nSwapFree: 3145460 kB\nShmem: 3576 kB\n",
            "pswpin 0\npswpout 67\n",
            "Filename\tType\tSize\tUsed\tPriority\n/dev/sdc\tpartition\t3145728\t268\t-2\n",
            procs={
                200: {"status": "Name:\tdummy_other\nVmRSS:\t4096 kB\nVmSwap:\t268 kB\n"},
            },
        )
        observed_alive_at_snapshot = {}

        # Hook sample_proc so we attach the real dummy proc pid to synthetic proc_root cleanly
        def fake_sample(pid, run_dir, proc_root="/proc"):
            return ({"VmRSS": 100000, "VmHWM": 100000, "RssAnon": 90000, "RssFile": 10000, "RssShmem": 65544, "VmSwap": 0},
                    {"Rss": 100000, "Pss": 100000, "AnonHugePages": 0, "ShmemPmdMapped": 0},
                    100, 0, -1, -1)

        def before_kill_hook(proc_obj, child_pid):
            observed_alive_at_snapshot["poll_before_kill"] = proc_obj.poll()
            observed_alive_at_snapshot["snap_exists"] = os.path.exists(os.path.join(rdir, "abort_snapshot.json"))
            observed_alive_at_snapshot["inv_exists"] = os.path.exists(os.path.join(rdir, "abort_process_inventory.csv"))
            observed_alive_at_snapshot["swaps_exists"] = os.path.exists(os.path.join(rdir, "abort_swaps.txt"))

        with mock.patch.object(mon, "sample_proc", side_effect=fake_sample):
            res = mon.monitor_command(
                run_id="smoke_abort",
                run_dir=rdir,
                cmd=["python3", "-c", "import time; time.sleep(10)"],
                proc_root=p,
                poll_fast_s=0.05,
                check_concurrent=False,
                on_abort_before_kill=before_kill_hook,
            )

        self.assertIsNotNone(res["aborted_reason"])
        self.assertIn("sys=268 proc=0", res["aborted_reason"])
        self.assertIsNone(observed_alive_at_snapshot["poll_before_kill"])  # STILL ALIVE when snapshot finished!
        self.assertTrue(observed_alive_at_snapshot["snap_exists"])
        self.assertTrue(observed_alive_at_snapshot["inv_exists"])
        self.assertTrue(observed_alive_at_snapshot["swaps_exists"])

        with open(os.path.join(rdir, "abort_snapshot.json")) as f:
            snap = json.load(f)
        self.assertEqual(snap["meminfo"]["swap_used_kb"], 268)
        self.assertEqual(snap["vmstat"]["pswpout"], 67)
        self.assertEqual(snap["process_inventory_summary"]["nonzero_vmswap_count"], 1)

    def test_10_diagnostic_write_failure_does_not_disable_abort(self):
        rdir = os.path.join(self.tmp, "run_ro")
        os.makedirs(rdir, exist_ok=True)
        with mock.patch("builtins.open", side_effect=OSError("disk full")):
            errs = mon.write_abort_snapshot(
                rdir, "Swap detected: sys=4 proc=0", "2026-01-01T00:00:00+00:00", 1.0, 123,
                {"swap_used_kb": 4}, {"pswpin": 0, "pswpout": 1}, "", {"inventory": []}, {}, {}, 0, 0
            )
        self.assertEqual(len(errs), 3)

    def test_11_strict_constants_preserved(self):
        self.assertEqual(mon.RSS_ABORT_KB, 7340032)
        self.assertEqual(mon.MAJFLT_ABORT_LIMIT, 5)
        self.assertEqual(mon.PPMD_BOUNDARY_ABORT_KB, 80000)
        self.assertEqual(mon.MIN_MEM_AVAIL_MIB, 7500.0)
        self.assertEqual(mon.evaluate_abort_condition({"swap_used_kb": 1}, {"VmRSS": 1, "VmSwap": 0}, 0, 65544), "Swap detected: sys=1 proc=0")

    def test_12_live_proc_dummy_smoke_and_overhead(self):
        rdir = os.path.join(self.tmp, "run_live_smoke")
        t0 = time.monotonic()
        inv = mon.scan_process_swap_inventory("/proc")
        t_scan_ms = (time.monotonic() - t0) * 1000.0

        res = mon.monitor_command(
            run_id="live_dummy_smoke",
            run_dir=rdir,
            cmd=["python3", "-c", "import time; time.sleep(1.1)"],
            proc_root="/proc",
            proc_scan_interval_s=0.5,
            poll_fast_s=0.20,
            check_concurrent=True,
            enforce_ppmd_boundary=True,
        )
        self.assertIsNone(res["aborted_reason"])
        self.assertEqual(res["rc"], 0)
        self.assertGreaterEqual(res["samples"], 4)
        self.assertTrue(os.path.exists(os.path.join(rdir, "telemetry.csv")))
        self.assertTrue(os.path.exists(os.path.join(rdir, "system_vmstat.csv")))
        self.assertTrue(os.path.exists(os.path.join(rdir, "periodic_nonzero_swap_processes.csv")))
        print(f"SMOKE_OVERHEAD: proc_scan_ms={t_scan_ms:.2f}ms scanned_pids={inv['scanned']} samples={res['samples']} end_mono={res['end_mono_s']:.3f}s")


if __name__ == "__main__":
    unittest.main(verbosity=2)
