# TASK014A — Source Provenance & Licensing Audit (`Ex-Girlfriend 2.0`)

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `TASK014A`  
**Acquired Source:** `/root/ex-girlfriend-2.0-src/` (`https://github.com/rlanday/ex-girlfriend`, `main` @ `37485763c299f4c376a5a1cf332faf1ea0f5a407`, `tag: v2.0`)  

---

## 1. Upstream Base Identity Verification

- Pinned `cmix-neif 2.0` (`/root/cmix-neif-2.0-src/`, `35d1957a5074db802fc134126afc77b76d931761`) vs `Ex-Girlfriend 2.0` (`/root/ex-girlfriend-2.0-src/`, `37485763c299f4c376a5a1cf332faf1ea0f5a407`):
  - `diff -rq -x '.git'` across all `607` upstream files (`623` files in `Ex-Girlfriend 2.0`) confirms **583 upstream files are byte-identical**, **23 files differ**, and `environment.txt` is replaced by `environment.cmix-neif.txt` (plus `src/port_cfg.h`, `src/cmx_meas.h`, `EX-GIRLFRIEND.md`, `docs/`, `verification/`, `README.cmix-neif.md`).
  - `weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` (`3,744,629 B`, SHA-256 `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563`) and `pgo_data/default.profdata` (`310,704 B`, SHA-256 `cc1dc04e7fb97476f856f479975fdb83e420c4ae4cf6da11857fd5b5642299e0`) are **byte-identical** to `cmix-neif 2.0`.

---

## 2. Licensing & Attribution Requirements

- **Primary License (`LICENSE`, `EX-GIRLFRIEND.md:3-6`):** **`GNU GENERAL PUBLIC LICENSE Version 3` (`GPL-3.0-only`)**. `EX-GIRLFRIEND.md` explicitly states Ex-Girlfriend 2.0 modifications are licensed under `GPL-3.0-only` and all inherited notices remain in force.
- **Inherited Component Notices (`NOTICE.md`, `0 diff` vs `cmix-neif 2.0`):**
  - `GPL-3.0-only`: `ex-girlfriend 1.0` (Ryan Landay), `cmix`, `cmix-hp`, `fast-cmix`, `fx-cmix`, `fx2-cmix`, `cmix-lex`, `cmix-neif-1.0`, `cmix-neif-beehive`, `fx2-cmix-transformer`, `paq7`.
  - `GPL-2.0-or-later`: `fxcm`/`fxcm_v26`, `lpaq1`, `paq8px` v217 form/index (`cm_core.h`).
  - `LGPL-2.1-or-later` / `fdlibm`: `log1p` in `src/final_mix.cpp` (distributed under GPL §3; Sun Microsystems notice preserved).
  - Permissive / Public Domain: `emhash` (MIT, `third_party/`), `SmallVector` (Apache-2.0 WITH LLVM-exception + BSD-3-Clause), `AlignOf` (NCSA + BSD-3-Clause), `xorshift64*` & LZMA SDK range coder/BCJ (public domain).
- **Obligations for Future Derivative Work:** Any derivative incorporating or adapting Ex-Girlfriend 2.0 code must be distributed under **`GPL-3.0-only`** with full corresponding source (including build/packer scripts and `.c5` weights), preserve all notices in `LICENSE`, `NOTICE.md`, `EX-GIRLFRIEND.md`, `third_party/`, and file headers, and clearly document modifications. Reproducing the underlying algorithmic ideas independently in our `GPL-3.0-only` `cmix` fork also remains under `GPL-3.0-only`.
