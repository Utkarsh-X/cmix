# TASK012E9 — End-to-End Archive Neutrality Report (`19,000,000` Bytes)

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK012E9` (Phase D)  
**Research Branch:** `research/neif2-task012-history`  
**Worktree:** `E:\compress-neif2-task012-history`  
**Verdict:** **`PASS`**

---

## 1. Archive Identity & Determinism Results

| Run | Configuration | Mode | Output Size (B) | Output SHA-256 | Parity Check |
|---|---|---|---:|---|---|
| **Run A** (`comp1`) | Option 3 Diag (`1652b63e...`, `64 -> 128 MiB` live resize) | `-c` | `2,266,554` | `721b75e943ac8499bfef4f43180253d1ecdff7ac6a085affc45742ef8246c462` | Live-resize archive |
| **Run B** (`comp2`) | Option 3 Diag (`1652b63e...`, `64 -> 128 MiB` live resize) | `-c` | `2,266,554` | `721b75e943ac8499bfef4f43180253d1ecdff7ac6a085affc45742ef8246c462` | **`Run A == Run B` (byte-identical)** |
| **Run C** (`ctrl`) | Option 2 Fixed 64 MiB (`4d11f5b6...`) | `-c` | `2,266,554` | `721b75e943ac8499bfef4f43180253d1ecdff7ac6a085affc45742ef8246c462` | **`Option 3 == Option 2` (byte-identical)** |
| **Run D** (`dec`) | Option 3 Diag (`1652b63e...`, `64 -> 128 MiB` live resize) | `-d` | `19,000,000` | `04a89cc497fadef087616893d4d7f496cb143e60acf24ba4341527b3812b0998` | **`Restored == enwik8_19mb.dat` (byte-identical)** |

---

## 2. Conclusion

1. **Deterministic Live Resize:** Two independent Option 3 runs (`Run A` and `Run B`) resized at the exact same `dyn_uhr = 11,470,336` (`56,115,200` B writeback) and produced byte-identical `2,266,554`-byte archives.
2. **End-to-End Archive Neutrality:** `SHA256(Option3 live-resize archive) == SHA256(Option2 fixed64 archive) == 721b75e943ac8499bfef4f43180253d1ecdff7ac6a085affc45742ef8246c462`.
3. **Independent Lossless Decompression:** `Run D` decoded `r4_opt3_19mb_1.cmix` cleanly (with its own `64 -> 128 MiB` live resize) and restored `19,000,000` bytes byte-identical to `/root/benchmark/enwik8_19mb.dat`.
