# TASK 012B — Stage 2 Integrity Manifest

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task Order:** `TASK ORDER 012B — FastWeights Activation Implementation (Stage 2 / R2)`

---

## 1. Repository & Workspace Identities

| Milestone | Path | Tracked Commit / Tree Hash / Files | Cleanliness / Integrity Check |
|---|---|---|---|
| **Pinned Upstream** | `/root/cmix-neif-2.0-src/` (`sources/cmix-neif-2.0/`) | Commit `35d1957a5074db802fc134126afc77b76d931761` / Tree `0084a8876b81e7eac41903337dbb8b4762f0e6c7` (`607` files) | Clean (`git status -s` empty) |
| **Stage 0** | `/root/cmix-neif-2.0-neural/` | `8` modified files vs upstream (`neural_harness.patch`); `cmix_neural` `5e65efa6...` | Untouched |
| **Stage 1** | `/root/cmix-neif-2.0-neural-stage1/` | `14` modified files vs upstream; tree hash (`607` files): `e1cd334d845268277b710fe381fe537623de356e9e2573504861e3957f88abc7` | Untouched (`neural_tf1_only.patch` SHA-256 `25d6383b0c3b462eace94439b612da52532af967069822915886615988759695`) |
| **Stage 2 Initial** | `/root/cmix-neif-2.0-neural-stage2/` | Derived via `cp -a` from Stage 1 (`607` files): `e1cd334d845268277b710fe381fe537623de356e9e2573504861e3957f88abc7` | Clean clone verified before editing |
| **Stage 2 Final** | `/root/cmix-neif-2.0-neural-stage2/` | `14` modified tracked files (`5` changed incrementally from Stage 1); final tree hash (`607` files): **`8030feb32fe910d1b49dcab67590d7f644564750dd4ef593d6a29775ab050a04`** | Clean (`0` compression runs executed) |

---

## 2. Stage-2 Patch & Modified Source SHA-256 Digests

| Artifact / File | Bytes / Lines | SHA-256 | Relation to Stage 1 |
|---|---:|---|---|
| **`neural_fastweights.patch`** | `7,626` B (`161` lines) | **`dc581b1104a3e7dc00ff596bfc2e15fa0636d5f8ccbfcc0245a5b41b7c4a2c22`** | Incremental Stage 2 vs Stage 1 |
| `makefile` | — | `047fcb26ea4d4cb6b9bb2b5f426b46bd89bd714d6d16218388bcc740dd106014` | Modified (Stage 2) |
| `src/transformer.h` | — | `6ca0da1c1b43fe5b75925ddb9a966db2dec7502383b46287cc0a7603c92d0234` | Modified (Stage 2) |
| `src/tf1/tf1_engine.cpp` | — | `42bb5c76e2144527b7d21cd43c5ec71405b87061ae1882c9107d91fe5abc2ec7` | Modified (Stage 2) |
| `src/tf1/opt/model_opt.cpp` | — | `6fd905f995d1fe8d814ae19d94859d5bab7113969a481787308907e969818d1c` | Modified (Stage 2) |
| `src/predictor.cpp` | — | `90b3ff9798dba3d3a31831d8737f69962d3ca45bb13733adeb4ad246a0fa2405` | Modified (Stage 2) |
| `src/bit_head.h` | — | `b942986c41de13906efb9d34ba1a2f5286c27cfc505bc315255f597e917c3f14` | Unchanged from Stage 1 |
| `src/coder/decoder.cpp` | — | `abea79174b386738cdc31919e68be97c32538e3524a1fac268d977e317c15e56` | Unchanged from Stage 1 |
| `src/coder/encoder.cpp` | — | `b8cc117794a7e4c0febbea948c765f13898977102314e7f08845a8fb533d7d0b` | Unchanged from Stage 1 |
| `src/console_progress.h` | — | `287bb587160464d2bf3a9c9be319d0a0b65f0b3192a5b96089ff5c4410dc4b13` | Unchanged from Stage 1 |
| `src/runner.cpp` | — | `3c74d9bb01fbbcf8c7157bde0016d537eb5aaf490502ca32e24bf2b2c0da6344` | Unchanged from Stage 1 |
| `src/tf1/tf1_gate.cpp` | — | `3480fa1bea6c7d74193e3cf6547ec518089c561448acbdc522366a95f18cd05d` | Unchanged from Stage 1 |
| `src/tf1/tf1_prompt.h` | — | `69a823ac614a20918d43e2a80340e6a099c850763895a072912d413cde345b56` | Unchanged from Stage 1 |
| `src/tf1/tf1_prompt.cpp` | — | `34c8958d69bdc00d460299afbd072308d44ede5c6e1e64e5d4b82a7cc4f321fb` | Unchanged from Stage 1 |
| `src/tf1/tf1_z3.cpp` | — | `a8aa697f92ae90e1575299eb83f0e84a59997d8291a40349e9fffa2101c7dc03` | Unchanged from Stage 1 |

---

## 3. Binary Hashes, Compiler, Linker & Build Flags

- **Compiler:** `Ubuntu clang version 18.1.3 (1ubuntu1)`
- **Linker:** `Ubuntu LLD 18.1.3 (compatible with GNU linkers)`
- **Sequential Build Command Template (`stage2_artifacts/build_scripts/build_stage2.sh`):**
  ```bash
  make -f makefile clean && make -f makefile CC=clang++-18 CFLAGS_DEFINES="-DSEED=923 -DUPDATE_LIMIT=3000" -j16 <target>
  ```
- **Per-Group Flags Verified (`build_r0b.log`, `build_r1.log`, `build_r2.log`):**
  - `CPPFLAGS_PART-THAT-SHOULD-BE-FAST`: `-DSEED=923 -DUPDATE_LIMIT=3000 -DNDEBUG -m64 -std=c++17 -ffp-model=fast -mrecip=none -march=x86-64-v3 -mtune=znver2 -O3 -flto -DAUX_BUILD=1 -DNEURAL_HARNESS=1 -DNEURAL_TF1_ONLY=<0|1> -DNEURAL_FASTWEIGHTS=<0|1>`
  - `TF1_CXXFLAGS`: `-O3 -m64 -std=c++17 -march=x86-64-v3 -mtune=znver2 -mrecip=none -ffp-model=precise -ffp-contract=off -DNEURAL_HARNESS=1 -DNEURAL_TF1_ONLY=<0|1> -DNEURAL_FASTWEIGHTS=<0|1>`
  - `MXSDET_CXXFLAGS`: `-Os -m64 -std=c++17 -march=x86-64-v3 -mtune=znver2 -ffp-model=precise -ffp-contract=off`
  - `BITL_CXXFLAGS`: `-O3 -m64 -std=c++17 -march=x86-64-v3 -mtune=znver2 -ffp-model=precise -ffp-contract=off -DNEURAL_HARNESS=1 -DNEURAL_TF1_ONLY=<0|1> -DNEURAL_FASTWEIGHTS=<0|1>`
  - `LFLAGS`: `-m64 -fuse-ld=lld-18 -Wl,--gc-sections -Wl,-O2 -std=c++17 -no-pie -Wl,--icf=all -Wl,-z,norelro -Wl,--version-script=runtime_exports.map -Wl,--as-needed -Wl,--build-id=none -Wl,-T,.../encoder_split.lds -flto`
  - No `-fprofile-use` (`pgo = 0` mentions across all three build logs).

| Binary | Path | Size (B) | SHA-256 | Gate Result |
|---|---|---:|---|---|
| `cmix_neural_r0b` | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r0b` | `480,248` | `5e65efa61e1356653236ab7969501ab6080710cdbfae24ba71bff6cd398e97fe` | **PASS** (matches Stage 0/1) |
| `cmix_neural_r1` | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r1` | `433,080` | `aea8e4b95186577949acc413804dfbd70e164a7de9e25f1e9785147f439f4ab8` | **PASS** (matches Stage 1) |
| `cmix_neural_r2` | `/root/cmix-neif-2.0-neural-stage2/cmix_neural_r2` | `444,344` | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` | **PASS** (distinct `R2`) |

---

## 4. Cleanliness & Prohibition Compliance

- No `.o` object files left in `/root/cmix-neif-2.0-neural-stage2/`.
- Zero fixture compression or decompression executions (`-c`, `-d`, `100KB`, `1MB`, or larger) performed during Task Order 012B.
- Upstream (`/root/cmix-neif-2.0-src/`), Stage 0 (`/root/cmix-neif-2.0-neural/`), and Stage 1 (`/root/cmix-neif-2.0-neural-stage1/`) untouched.
