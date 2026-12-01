# TASK012E3-DIAG — BITLSTM PREDICTION ATTRIBUTION AND FEATURE-DISTRIBUTION AUDIT

**Programme:** Hutter Prize — Competitive Architecture Research  
**Task:** `012E3-DIAG` — Stage 3 `BITLSTM` Diagnostic Attribution  
**Diagnostic Workspace:** `/root/cmix-neif-2.0-neural-stage3-diagnostics/`  
**Validation Directory:** `/root/cmix-neif-2.0-neural-stage3-diagnostics-validation/`  
**Authorized Fixtures:** `enwik8_100kb.dat` (`100KB`) and `enwik8_1mb.dat` (`1MB`) only  

---

## 1. Executive Summary

Task Order `012E3-DIAG` introduced non-intrusive `NEURAL_DIAGNOSTICS=1` instrumentation into an isolated clone of Stage 3 (`/root/cmix-neif-2.0-neural-stage3-diagnostics/`) to determine why `R3` (`TF1 + FastWeights + BITLSTM`) produces larger archives than `R2` (`+37` B on `100KB`, `+161` B on `1MB`). All eight serialized diagnostic runs (`R2D`/`R3D` `-c` and `-d` on `100KB` and `1MB`) passed exact instrumentation transparency (`cmp -s == 0` against clean `R2`/`R3` archives), exact lossless roundtrip, and exact encoder/decoder coder-trace parity (`0` mismatches).

**Key Diagnostic Answers (Measured Facts):**
1. **Lifecycle & Weights Verified:** `BITLSTM` initializes cleanly into Slot `1` (`init=1`, `build=1`, `slot=1`, `0` transitions to Slot `0`/`2`), loads all `11,009` pretrained BF16 weights (`kBlobTafelN[1]=22,426`, `192` padding zeros, `0` non-finite weights, `weights_fnv1a64=4315af72ce939c86`), and preserves exact `82`-active / `88`-padded geometry (`n_stage1=39`, `frozen=1`, `prec=0`, `AuxOff()=false`).
2. **Zero Predictor Interference:** Across all `433,110` (`100KB`) and `4,619,573` (`1MB`) coder decisions, `R2D` and `R3D` share 100% identical pre-BITLSTM `base_p` arrays (`r2d_vs_r3d_base_p16_equal=true`) and coded bit streams, proving `100%` of the archive divergence originates in `bit_head::Adjust()` (`floor_` only adjusts `adepth_skipped` bits; `SemCorrect` changes `0` decisions).
3. **Input Feature Audit (`82` Dimensions):** All `82` inputs (`x[0..81]`) have `nonfinite_count=0`. The four SEMCACHE columns (`x[33..36]`) are strictly `0.0f` on every call (`268,248` at `100KB`; `2,331,534` at `1MB`). Notice also a structural alignment detail: `bit_head::Adjust()` recomputes `hidC[0..31]` (`x[50..81]`) every `8` *BITLSTM-active* bits (`s.i >> 3`: `33,531` recomputations at `100KB`, `291,442` at `1MB`), whereas `adepth_` skips `38.06%` (`100KB`) and `49.53%` (`1MB`) of coder bits.
4. **Exact Probability & Cross-Entropy Localization:**
   - Ideal Shannon code-length delta `-log2(p_R3(bit)) + log2(p_R2(bit))` sums to **`+296.58` bits (`+37.07` B)** on `100KB` (vs `+37` B actual) and **`+1,285.39` bits (`+160.67` B)** on `1MB` (vs `+161` B actual).
   - Spatially, the loss is **broadly distributed** across `4,096`-byte source blocks (`12/14` blocks losing at `100KB`; `105/147` losing at `1MB`; all four `1MB` quartiles lose: `+69.24 B, +20.01 B, +34.96 B, +36.46 B`).
   - **By Confidence Regime (Primary Mechanism):** At `1MB`, BITLSTM **saves `-79.84` B** in confident probability tails (`<0.1`: `-58.80 B`, `>=0.9`: `-21.04 B`), while losing **`+240.51` B** in the uncertain mid-probability regime **`[0.1, 0.9)`** (`[0.3, 0.7)` alone loses **`+147.87` B** on `1MB` and **`+22.05` B** on `100KB`). Across `2,327,683` diverging `1MB` decisions (`|delta| mean = 0.316`), `46.23%` (`1,076,083`, `-55,867.47` bits) improve log-loss while `53.77%` (`1,251,600`, `+57,152.86` bits) worsen it—meaning frozen Slot-1 logit perturbations carry slightly sub-break-even signal-to-noise where log-loss variance curvature `p(1-p)` peaks.

**Final Verdict:** **`PASS — DIAGNOSTIC ATTRIBUTION ESTABLISHED`**

---

## 2. Immutable Baselines and Diagnostic Workspace

All production baselines remained unmodified before, during, and after all diagnostic builds and runs:

| Asset | Path | Size (B) | SHA-256 / Git State |
|---|---|---:|---|
| Pinned Upstream Repo | `/root/cmix-neif-2.0-src/` | — | Commit `35d1957a5074db802fc134126afc77b76d931761`, tree `0084a8876b81e7eac41903337dbb8b4762f0e6c7`, clean |
| Stage-3 Production `R2` | `/root/cmix-neif-2.0-neural-stage3/cmix_neural_r2` | `444,344` | `3eac1b5de40bc98b8ce27ece7771659470916a89c2ca8a9e2ddc6decd715cfea` |
| Stage-3 Production `R3` | `/root/cmix-neif-2.0-neural-stage3/cmix_neural_r3` | `499,896` | `118b1afd3f567e272c5dda5ab82e660b50b778ffebc0f40cdae60170e5715604` |
| Diagnostic `R2D` Binary | `/root/cmix-neif-2.0-neural-stage3-diagnostics/cmix_neural_r2d` | `454,008` | `b8883ff47fc0f926337714d9d4e16f8b132129894713f4b5de239a6a65e25092` |
| Diagnostic `R3D` Binary | `/root/cmix-neif-2.0-neural-stage3-diagnostics/cmix_neural_r3d` | `513,272` | `830e5df1521f979f2747e5613898f421f03ae218d31fcd286d37855d2788bc7b` |
| Incremental Patch | `neural_bitlstm_diagnostics.patch` | `51,140` | `004a8cb360f8ecadfe19b446d9cdb928dd0ba35b4658818af94b77f5c58bfbe1` |
| `100KB` Fixture | `/root/benchmark/enwik8_100kb.dat` | `100,000` | `581bee9758c531de3795885a1adb331b9c51bfdeefd9a63407815479e22a9072` |
| `1MB` Fixture | `/root/benchmark/enwik8_1mb.dat` | `1,000,000` | `369b688978f649681136198fb96db14c1616756260c55fb4b65e9bc049552cad` |
| Dictionary | `/root/cmix-neif-2.0-src/dictionary/english.dic` | `520,804` | `0ab9f2d2733003577b53b206791f382fd31b91eff9975041b2173bb5585c5535` |
| TF1 Weights | `/root/cmix-neif-2.0-neural-stage3/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5` | `3,744,629` | `729694cba4969b7d833686ed3f597ff04d3b226da849d5f8004ec020a0ed9563` |

Stage-3 production `git status -s` hash (`7d1b4812adc29d568a1853191907dc66862828c6a18293d9206b6d40879c2271`, `409` B) remained untouched throughout.

---

## 3. Diagnostic Instrumentation Design

Instrumentation was isolated behind `#ifndef NEURAL_DIAGNOSTICS` (`0` by default in `src/transformer.h` and `src/bit_head.h`), enabled solely for targets `cmix_neural_r2d` (`R2D`: `-DNEURAL_DIAGNOSTICS=1`) and `cmix_neural_r3d` (`R3D`: `-DNEURAL_BITLSTM=1 -DNEURAL_DIAGNOSTICS=1`):
- **Collector Translation Unit (`src/neural_diag.h`, `src/neural_diag.cpp`):** Compiled with `DIAG_CXXFLAGS` (`-O2 -ffp-model=precise -ffp-contract=off -fno-exceptions -fno-rtti -fno-c++-static-destructors`) so `double` Welford online accumulators (`min`, `max`, `mean`, `stddev`, zero/non-finite counts) and buffered binary trace writers never interact with fast-math flags or C++ static destructors.
- **Lifecycle, Input & Output Hooks (`src/bit_head.cpp`):** `struct Head` layout was kept untouched (file-scope counters track `LoadBlob()` live weights). Hooks read `s.x[0..81]` immediately before `s.Forward()`, read `s.delta`, `pnew`, and `q` after `Adjust()` computes them without mutating any float value or order, and count `Init()`, `Build()`, `Adjust()`, `Forward()`, `Observe()`, `hidC` recomputes, and `nbuf==0` window resets.
- **Coder-Boundary Hooks (`src/coder/encoder.{h,cpp}`, `src/coder/decoder.{h,cpp}`, `src/runner.cpp`):** Inside `Encode()`/`Decode()` (excluding `ChrForced()`), recorded exact little-endian `uint32_t p32_final` passed to `floor_stage::Mid(x1_, x2_, p32_final)` (`diag_trace_p32.bin`, scale `p = p32 / 2^32`), `uint16_t base_p` (`diag_trace_base_p16.bin`), coded bit `uint8_t` (`diag_trace_bits.bin`), stream byte `uint32_t pos` (`diag_trace_byte_pos.bin`), and per-4,096-byte-block FNV-1a-64 hashes (`diag_block_hashes.csv`). `BeginRun`/`EndRun` bracket `Compress()`/`Decompress()` cleanly around byte coding.

---

## 4. Runtime BITLSTM Lifecycle

Measured identically in compression and decompression (`diag_summary.json`, `lifecycle_eq == true` in all pairs):

| Metric | `100KB R2D` | `100KB R3D` (`-c` = `-d`) | `1MB R2D` | `1MB R3D` (`-c` = `-d`) |
|---|---:|---:|---:|---:|
| `bit_head::Enabled()` | `false` | `true` | `false` | `true` |
| `bit_head::AuxOff()` | `true` | `false` | `true` | `false` |
| `bit_head::MetaOff()` | `false` | `false` | `false` | `false` |
| `vocab_frozen::g_aux` | `false` | `false` | `false` | `false` |
| `tf_gate::ctx.zone` / `pages` | `0 / 0` | `0 / 0` | `0 / 0` | `0 / 0` |
| Stream bytes (`post-WRT/IP`) | `55,608` | `55,608` | `599,778` | `599,778` |
| Total coding decisions (`Mid`) | `433,110` | `433,110` | `4,619,573` | `4,619,573` |
| `ChrForced()` skipped bits | `11,754` | `11,754` | `178,651` | `178,651` |
| `ObserveKnownBit()` calls | `0` | `0` | `0` | `0` |
| `AdepthSkipped()` coder decisions | `164,862` | `164,862` | `2,288,039` | `2,288,039` |
| `bit_head::Init()` calls | `0` | `1` | `0` | `1` |
| `Head::Build()` calls | `0` | `1` | `0` | `1` |
| `bit_head::Adjust()` calls | `0` | `268,248` | `0` | `2,331,534` |
| `Head::Forward()` calls | `0` | `268,248` | `0` | `2,331,534` |
| `bit_head::Observe()` calls | `0` | `268,248` | `0` | `2,331,534` |
| `override_active` inside `Adjust()` | `0` | `0` | `0` | `0` |
| `nbuf == 0` window resets (`seq=1024`) | `0` | `262` | `0` | `2,277` |
| `hidC` recomputations (`s.i >> 3`) | `0` | `33,531` | `0` | `291,442` |
| Misaligned `hidC` (`(s.i & 7) != 0`) | `0` | `0` | `0` | `0` |
| `floor_.P32` changed decisions | `164,397` | `164,397` | `2,287,476` | `2,287,476` |
| `SemCorrect` changed decisions | `0` | `0` | `0` | `0` |

Note exact arithmetic identities in `R3D`:
- `100KB`: `433,110` coder decisions + `11,754` `ChrForced()` = `444,864` = `55,608 * 8`; `268,248` BITLSTM calls + `164,862` `adepth` skips = `433,110`; `268,248 / 8 = 33,531` `hidC` recomputations.
- `1MB`: `4,619,573` coder decisions + `178,651` `ChrForced()` = `4,798,224` = `599,778 * 8`; `2,331,534` BITLSTM calls + `2,288,039` `adepth` skips = `4,619,573`; `ceil(2,331,534 / 8) = 291,442` `hidC` recomputations.

---

## 5. Slot and Weight Loading Verification

Measured inside `bit_head::Init()` and `Head::LoadBlob()` on `R3D` (`100KB` and `1MB`, both `-c` and `-d`):
- **Slot Selection:** `initial_slot = 1`, `final_slot = 1`, `slot_transitions = 0`, `slot0_calls = 0`, `slot2_calls = 0`, `slot1_calls = 268,248` (`100KB`) / `2,331,534` (`1MB`).
- **Geometry & Flags:** `cells = 32`, `nin = 81`, `active_cols = 82`, `inw = 88`, `n1 = 39`, `n_stage1` observed `min=max=39`, `hid_proj = 1` (`aux_n_hid = 192`), `aux_n_tf = 4`, `frozen = 1`, `prec = 0`, `seq = 1024`, `tbptt = 1`, `xscale = 0`, `clamp = 8`.
- **Weight Blob Verification:** `kBlobTafelN[1] = 22,426`, `nparams = 11,009`, **`live_weights_loaded = 11,009`**, **`zero_filled_weights = 192`** (exact `32 * 6` zero padding entries in `win` cols `82..87`), **`weights_nonfinite = 0`**, unpacked weight FNV-1a-64 **`4315af72ce939c86`** identical across all four `R3D` runs.

---

## 6. Complete 82-Dimensional Input Statistics

Aggregated over all active inputs `x[0..81]` immediately before `Head::Forward()` in `R3D` (`TASK012E3_DIAG_FEATURE_STATS.csv`; `nonfinite_count == 0` for all `82` features across both fixtures and identical between `-c` and `-d`):

| `idx` | Source Feature Name | `100KB` Min / Max | `100KB` Mean +- Std | `100KB` Zeros | `1MB` Min / Max | `1MB` Mean +- Std | `1MB` Zeros |
|---:|---|---:|---:|---:|---:|---:|---:|
| `0` | `stage1[1] mixer_0[1] (mx10)` | `-0.5939` / `0.8614` | `0.0002152` +- `0.03492` | `9,380` | `-2.424` / `2.903` | `-0.001463` +- `0.1398` | `10,001` |
| `1` | `stage1[2] mixer_0[2] (recent_bytes[2])` | `-2.473` / `2.864` | `0.01845` +- `0.2864` | `196` | `-5.101` / `5.411` | `0.007628` +- `0.4773` | `204` |
| `2` | `stage1[3] mixer_0[3] (line_break)` | `-2.37` / `2.855` | `0.0239` +- `0.334` | `100` | `-3.876` / `4.053` | `0.01524` +- `0.3184` | `100` |
| `3` | `stage1[4] mixer_0[4] (longest_match)` | `-5.438` / `5.1` | `0.002694` +- `0.4703` | `8` | `-7.706` / `7.076` | `0.009026` +- `0.7465` | `8` |
| `4` | `stage1[5] mixer_0[5] (mx19cxt)` | `-1.606` / `1.493` | `-0.0005126` +- `0.1112` | `5,107` | `-9.475` / `10.44` | `-3.309e-05` +- `0.5078` | `10,001` |
| `5` | `stage1[6] mixer_0[6] (auxiliary_context)` | `-0.6798` / `1.798` | `0.04162` +- `0.1528` | `15` | `-3.534` / `4.374` | `0.04551` +- `0.3924` | `15` |
| `6` | `stage1[7] mixer_0[7] (mx18)` | `-3.646` / `2.998` | `0.0133` +- `0.3925` | `65` | `-4.343` / `4.731` | `0.02043` +- `0.4834` | `81` |
| `7` | `stage1[8] mixer_0[8] (mx7)` | `-3.455` / `3.62` | `0.02948` +- `0.4265` | `177` | `-9.166` / `9.528` | `0.03645` +- `0.8326` | `227` |
| `8` | `stage1[9] mixer_0[9] (wordscxt)` | `-8.269` / `9.106` | `0.003262` +- `0.2727` | `10,001` | `-8.512` / `9.254` | `0.01122` +- `0.4807` | `10,001` |
| `9` | `stage1[10] mixer_0[10] (b2streamcxt)` | `-1.439` / `1.236` | `-0.004` +- `0.1371` | `758` | `-3.302` / `3.234` | `-0.007363` +- `0.3236` | `980` |
| `10` | `stage1[11] mixer_0[11] (mx5)` | `-0.7276` / `0.7396` | `-0.001382` +- `0.05723` | `5,770` | `-2.491` / `2.134` | `-0.002355` +- `0.1525` | `10,001` |
| `11` | `stage1[12] mixer_0[12] (mx6)` | `-5.252` / `5.576` | `0.00673` +- `0.3602` | `8,504` | `-7.03` / `7.547` | `0.01696` +- `0.6112` | `10,001` |
| `12` | `stage1[13] mixer_0[13] (b3streamcxt)` | `-2.528` / `2.764` | `0.00138` +- `0.2633` | `359` | `-7.292` / `7.585` | `0.004004` +- `0.5897` | `455` |
| `13` | `stage1[14] mixer_0[14] (mx8)` | `-0.7681` / `0.6989` | `-0.001742` +- `0.06907` | `4,794` | `-2.592` / `2.739` | `-0.0003465` +- `0.2195` | `10,001` |
| `14` | `stage1[15] mixer_0[15] (mx17)` | `-12.21` / `12.2` | `-0.02349` +- `0.7502` | `5,092` | `-12.21` / `12.2` | `-0.001209` +- `1.289` | `7,651` |
| `15` | `stage1[16] mixer_0[16] (mx16)` | `-7.196` / `6.424` | `0.001047` +- `0.3465` | `10,001` | `-7.751` / `8.026` | `0.01513` +- `0.6444` | `10,001` |
| `16` | `stage1[17] mixer_0[17] (mx14)` | `-12.21` / `12.2` | `-0.004449` +- `0.8389` | `5,079` | `-12.21` / `12.2` | `0.01233` +- `1.23` | `9,951` |
| `17` | `stage1[18] mixer_0[18] (mx15)` | `-4.377` / `4.488` | `-0.002822` +- `0.3469` | `4,982` | `-10.62` / `11.17` | `-0.002346` +- `0.6589` | `9,830` |
| `18` | `stage1[19] mixer_0[19] (lx1_agree)` | `-7.574` / `8.22` | `-0.009084` +- `0.6697` | `1,759` | `-11.65` / `12.2` | `-0.006503` +- `1.028` | `1,810` |
| `19` | `stage1[20] aux_fxcm_input` | `-9.161` / `9.261` | `-0.2325` +- `2.69` | `0` | `-9.161` / `9.261` | `-0.178` +- `2.873` | `0` |
| `20` | `stage1[21] tf1_slot_output (stretched)` | `-12.21` / `12.2` | `-0.3355` +- `4.13` | `12` | `-12.21` / `12.2` | `-0.2032` +- `3.676` | `87` |
| `21` | `stage1[22] fw_slot_output (FwSetStage1 stretched)` | `-12.21` / `12.2` | `-0.2864` +- `4.147` | `9` | `-12.21` / `12.2` | `-0.1791` +- `3.855` | `96` |
| `22` | `stage1[24] tf_path.ps_0 (fav in interval)` | `0` / `1` | `0.7135` +- `0.4521` | `76,846` | `0` / `1` | `0.7099` +- `0.4538` | `676,413` |
| `23` | `stage1[25] tf_path.ps_1 (rank<=2)` | `0` / `1` | `0.1034` +- `0.3044` | `240,521` | `0` / `1` | `0.1068` +- `0.3089` | `2,082,535` |
| `24` | `stage1[26] tf_path.ps_2 (rank==3)` | `0` / `1` | `0.048` +- `0.2138` | `255,373` | `0` / `1` | `0.04882` +- `0.2155` | `2,217,720` |
| `25` | `stage1[27] tf_path.ps_3 (rank<=5)` | `0` / `1` | `0.0468` +- `0.2112` | `255,695` | `0` / `1` | `0.04836` +- `0.2145` | `2,218,779` |
| `26` | `stage1[28] tf_path.ps_4 (rank<=10)` | `0` / `1` | `0.04384` +- `0.2047` | `256,488` | `0` / `1` | `0.04364` +- `0.2043` | `2,229,779` |
| `27` | `stage1[29] tf_path.ps_5 (rank>10)` | `0` / `1` | `0.04445` +- `0.2061` | `256,324` | `0` / `1` | `0.0425` +- `0.2017` | `2,232,451` |
| `28` | `stage1[30] tf_path.conf_0 (<0.5)` | `0` / `1` | `0.5551` +- `0.497` | `119,350` | `0` / `1` | `0.5711` +- `0.4949` | `1,000,031` |
| `29` | `stage1[31] tf_path.conf_1 (<0.9)` | `0` / `1` | `0.2676` +- `0.4427` | `196,452` | `0` / `1` | `0.2725` +- `0.4453` | `1,696,105` |
| `30` | `stage1[32] tf_path.conf_2 (<0.99)` | `0` / `1` | `0.1258` +- `0.3316` | `234,509` | `0` / `1` | `0.1199` +- `0.3248` | `2,052,049` |
| `31` | `stage1[33] tf_path.conf_3 (>=0.99)` | `0` / `1` | `0.05147` +- `0.221` | `254,440` | `0` / `1` | `0.0365` +- `0.1875` | `2,246,424` |
| `32` | `stage1[34] tf_path.d (bipolar)` | `-1` / `1` | `-0.07655` +- `0.9971` | `7` | `-1` / `1` | `-0.06197` +- `0.9981` | `7` |
| `33` | `stage1[35] SemAppend[0] (sem.rx)` | `0` / `0` | `0` +- `0` | `268,248` | `0` / `0` | `0` +- `0` | `2,331,534` |
| `34` | `stage1[36] SemAppend[1] (sem.rc)` | `0` / `0` | `0` +- `0` | `268,248` | `0` / `0` | `0` +- `0` | `2,331,534` |
| `35` | `stage1[37] SemAppend[2] (sem.b_smax)` | `0` / `0` | `0` +- `0` | `268,248` | `0` / `0` | `0` +- `0` | `2,331,534` |
| `36` | `stage1[38] SemAppend[3] (sem.agr)` | `0` / `0` | `0` +- `0` | `268,248` | `0` / `0` | `0` +- `0` | `2,331,534` |
| `37` | `m1raw (end_z_)` | `-12.7` / `12.97` | `-0.2942` +- `4.019` | `1` | `-16.86` / `18.12` | `-0.1787` +- `3.914` | `1` |
| `38` | `t / 12.203 (base_p logit scaled)` | `-0.9088` / `0.852` | `-0.02377` +- `0.3288` | `1` | `-0.9088` / `0.852` | `-0.01418` +- `0.318` | `15` |
| `39` | `(t / 12.203)^2` | `0` / `0.826` | `0.1087` +- `0.1189` | `1` | `0` / `0.826` | `0.1013` +- `0.1163` | `15` |
| `40` | `Sgn(t)` | `-1` / `1` | `-0.06067` +- `0.9982` | `1` | `-1` / `1` | `-0.04458` +- `0.999` | `15` |
| `41` | `bpos_onehot[0]` | `0` / `1` | `0.09309` +- `0.2906` | `243,276` | `0` / `1` | `0.08552` +- `0.2797` | `2,132,145` |
| `42` | `bpos_onehot[1]` | `0` / `1` | `0.1627` +- `0.3691` | `224,613` | `0` / `1` | `0.1632` +- `0.3695` | `1,951,106` |
| `43` | `bpos_onehot[2]` | `0` / `1` | `0.128` +- `0.3341` | `233,920` | `0` / `1` | `0.1266` +- `0.3325` | `2,036,349` |
| `44` | `bpos_onehot[3]` | `0` / `1` | `0.1198` +- `0.3248` | `236,104` | `0` / `1` | `0.1232` +- `0.3287` | `2,044,227` |
| `45` | `bpos_onehot[4]` | `0` / `1` | `0.1562` +- `0.363` | `226,355` | `0` / `1` | `0.1605` +- `0.3671` | `1,957,208` |
| `46` | `bpos_onehot[5]` | `0` / `1` | `0.126` +- `0.3318` | `234,460` | `0` / `1` | `0.1232` +- `0.3286` | `2,044,399` |
| `47` | `bpos_onehot[6]` | `0` / `1` | `0.1088` +- `0.3114` | `239,069` | `0` / `1` | `0.1108` +- `0.3139` | `2,073,213` |
| `48` | `bpos_onehot[7]` | `0` / `1` | `0.1055` +- `0.3072` | `239,939` | `0` / `1` | `0.107` +- `0.3091` | `2,082,091` |
| `49` | `kPrev (prev_bit)` | `0` / `1` | `0.4747` +- `0.4994` | `140,914` | `0` / `1` | `0.4826` +- `0.4997` | `1,206,237` |
| `50` | `kHid[0] (hidC[0])` | `-3.551` / `2.612` | `-0.5472` +- `0.8095` | `8` | `-3.644` / `3.708` | `-0.4948` +- `0.8168` | `8` |
| `51` | `kHid[1] (hidC[1])` | `-3.283` / `3.3` | `0.2628` +- `0.7297` | `8` | `-3.601` / `3.553` | `0.2236` +- `0.7576` | `8` |
| `52` | `kHid[2] (hidC[2])` | `-3.98` / `3.527` | `0.1954` +- `0.9369` | `8` | `-3.837` / `3.85` | `0.1475` +- `0.9381` | `8` |
| `53` | `kHid[3] (hidC[3])` | `-3.569` / `3.063` | `-0.4023` +- `0.8437` | `8` | `-3.78` / `3.669` | `-0.3591` +- `0.8559` | `8` |
| `54` | `kHid[4] (hidC[4])` | `-3.939` / `4.156` | `0.7659` +- `0.9677` | `8` | `-4.271` / `4.189` | `0.6879` +- `0.9887` | `8` |
| `55` | `kHid[5] (hidC[5])` | `-3.952` / `2.535` | `-1.299` +- `0.9472` | `8` | `-4.805` / `3.457` | `-1.155` +- `0.965` | `8` |
| `56` | `kHid[6] (hidC[6])` | `-3.565` / `3.72` | `0.5183` +- `0.9325` | `8` | `-3.587` / `4.229` | `0.5723` +- `0.9504` | `8` |
| `57` | `kHid[7] (hidC[7])` | `-3.647` / `3.096` | `-0.7336` +- `0.8106` | `8` | `-3.949` / `4.137` | `-0.6437` +- `0.8277` | `8` |
| `58` | `kHid[8] (hidC[8])` | `-3.321` / `3.186` | `-0.1305` +- `0.785` | `8` | `-3.71` / `4.157` | `-0.1043` +- `0.8372` | `8` |
| `59` | `kHid[9] (hidC[9])` | `-3.505` / `3.07` | `-0.08585` +- `0.7866` | `8` | `-3.45` / `3.944` | `-0.03635` +- `0.7772` | `8` |
| `60` | `kHid[10] (hidC[10])` | `-2.645` / `3.312` | `0.4003` +- `0.7909` | `8` | `-3.853` / `3.904` | `0.4213` +- `0.8289` | `8` |
| `61` | `kHid[11] (hidC[11])` | `-3.077` / `3.76` | `0.6242` +- `0.7752` | `8` | `-3.056` / `4.053` | `0.5638` +- `0.7853` | `8` |
| `62` | `kHid[12] (hidC[12])` | `-3.66` / `3.451` | `0.01062` +- `0.9569` | `8` | `-4.351` / `3.864` | `0.08889` +- `0.9595` | `8` |
| `63` | `kHid[13] (hidC[13])` | `-3.887` / `2.781` | `-0.4753` +- `0.7744` | `8` | `-3.887` / `3.587` | `-0.4129` +- `0.7893` | `8` |
| `64` | `kHid[14] (hidC[14])` | `-2.906` / `3.612` | `0.7429` +- `0.7294` | `8` | `-3.423` / `4.089` | `0.7223` +- `0.7771` | `8` |
| `65` | `kHid[15] (hidC[15])` | `-4.099` / `2.553` | `-0.8743` +- `0.9163` | `8` | `-4.509` / `2.725` | `-0.8852` +- `0.8985` | `8` |
| `66` | `kHid[16] (hidC[16])` | `-3.893` / `3.197` | `0.2723` +- `0.8943` | `8` | `-4.005` / `4.126` | `0.2017` +- `0.8771` | `8` |
| `67` | `kHid[17] (hidC[17])` | `-2.647` / `3.759` | `-0.02542` +- `0.766` | `8` | `-3.326` / `3.893` | `-0.02864` +- `0.7692` | `8` |
| `68` | `kHid[18] (hidC[18])` | `-2.773` / `3.792` | `0.5914` +- `0.791` | `8` | `-3.565` / `3.872` | `0.5234` +- `0.8176` | `8` |
| `69` | `kHid[19] (hidC[19])` | `-3.756` / `2.658` | `-0.4646` +- `0.8916` | `8` | `-4.086` / `2.965` | `-0.4149` +- `0.8754` | `8` |
| `70` | `kHid[20] (hidC[20])` | `-3.537` / `2.955` | `-0.5566` +- `0.8706` | `8` | `-4.176` / `3.336` | `-0.513` +- `0.8853` | `8` |
| `71` | `kHid[21] (hidC[21])` | `-3.375` / `3.443` | `0.2775` +- `0.7907` | `8` | `-3.969` / `3.752` | `0.3261` +- `0.8083` | `8` |
| `72` | `kHid[22] (hidC[22])` | `-2.992` / `3.682` | `0.2523` +- `0.7915` | `8` | `-3.914` / `3.885` | `0.1953` +- `0.8545` | `8` |
| `73` | `kHid[23] (hidC[23])` | `-2.259` / `3.479` | `0.3908` +- `0.7973` | `8` | `-2.779` / `4.28` | `0.5092` +- `0.8221` | `8` |
| `74` | `kHid[24] (hidC[24])` | `-2.884` / `4.493` | `0.4307` +- `0.8779` | `8` | `-3.498` / `4.486` | `0.4326` +- `0.9045` | `8` |
| `75` | `kHid[25] (hidC[25])` | `-3.381` / `3.064` | `-0.002691` +- `0.7688` | `8` | `-3.699` / `3.142` | `-0.01941` +- `0.7861` | `8` |
| `76` | `kHid[26] (hidC[26])` | `-4.26` / `3.313` | `-0.4043` +- `0.7952` | `8` | `-4.283` / `3.243` | `-0.4564` +- `0.8392` | `8` |
| `77` | `kHid[27] (hidC[27])` | `-2.989` / `3.536` | `0.5295` +- `0.9101` | `8` | `-3.803` / `3.975` | `0.5378` +- `0.8953` | `8` |
| `78` | `kHid[28] (hidC[28])` | `-2.807` / `3.296` | `0.2918` +- `0.7701` | `8` | `-3.614` / `3.652` | `0.2113` +- `0.796` | `8` |
| `79` | `kHid[29] (hidC[29])` | `-3.748` / `2.961` | `-0.06216` +- `0.786` | `8` | `-4.043` / `3.386` | `0.04071` +- `0.8431` | `8` |
| `80` | `kHid[30] (hidC[30])` | `-2.951` / `3.856` | `0.1538` +- `0.8184` | `8` | `-3.099` / `4.121` | `0.1351` +- `0.8001` | `8` |
| `81` | `kHid[31] (hidC[31])` | `-3.363` / `3.77` | `-0.2263` +- `0.8428` | `8` | `-3.674` / `4.217` | `-0.1239` +- `0.858` | `8` |

*(Observation count: `268,248` per dimension on `100KB`; `2,331,534` per dimension on `1MB`.)*

---

## 7. SEMCACHE-Derived Feature Analysis (`x[33..36]`)

- **Indices:** `x[33]` (`stage1[35]`, `SemAppend[0]` = `sem_.rx`), `x[34]` (`stage1[36]`, `sem_.rc`), `x[35]` (`stage1[37]`, `sem_.b_smax`), `x[36]` (`stage1[38]`, `sem_.agr`).
- **Measured State:** In all four `R3D` runs (`100KB`/`1MB`, `-c`/`-d`), `zero_count == observation_count` (`268,248` at `100KB`; `2,331,534` at `1MB`), **`semcache_any_nonzero == 0`**, `min = max = mean = stddev = 0`.
- **Significance Boundaries:** `kSlotCols[1]` enables bits `33..36`, so Slot 1's pretrained `win` matrix expects SEMCACHE inputs when trained on full `enwik9` with SEMCACHE enabled, whereas in Stage 3 (`SEMCACHE=OFF`) those four columns are strictly constant zero. Per Workstream F rules, zeroed `x[33..36]` is documented as a verified feature mismatch candidate, **not** claimed as proven sole root cause without a controlled counterfactual.

---

## 8. TF1 Hidden Projection Analysis (`x[50..81]`) & `prev_bit` (`x[49]`)

- **Previous Bit (`x[49]`, `kPrev`):**
  - `100KB`: `0.5f` = `1`, `0.0f` = `140,914`, `1.0f` = `127,333`, `other = 0`, `nonfinite = 0` (`mean = 0.47469`).
  - `1MB`: `0.5f` = `1`, `0.0f` = `1,206,237`, `1.0f` = `1,125,296`, `other = 0`, `nonfinite = 0` (`mean = 0.48264`).
- **TF1 Hidden Projection (`x[50..81]`, `hidC[0..31]`):**
  - Finite across all observations (`nonfinite = 0`), bounded in `[-4.26, +4.49]` (`100KB`) and `[-4.81, +4.49]` (`1MB`), with exactly `zero_count = 8` on every dimension `50..81` (corresponding to the initial `s.i = 0..7` window before the first `Tf1Engine::Step()` produces non-zero hidden states).
  - Encoder/decoder projection parity is exact (`hid_fnv1a64`: `642ff82fb1289c22` identical `-c == -d` on `100KB`, `413439705cc9f338` identical `-c == -d` on `1MB`).
  - **Recomputation Cadence Observation (`bit_head.cpp:1043`):** `Adjust()` triggers `hidC` projection whenever `(s.i >> 3) != s.hid_byte`. Because `s.i` only advances on BITLSTM `Observe()` bits (`~61.9%` of coded bits at `100KB`, `~50.5%` at `1MB`), `hid_recompute_misaligned_count = 0` with respect to `s.i`, meaning `hidC` refreshes once every `8` BITLSTM-active bits (roughly every ~1.6–2.0 stream bytes) rather than on every raw stream-byte boundary.

---

## 9. BITLSTM Output Distribution

From source (`src/bit_head.cpp:695, 1068-1076`), BITLSTM outputs a scalar **logit correction** `s.delta = DotPadded(wout, h, 32) + bout`, clamps it to `[-8.0, +8.0]`, and computes `pnew = Sigmoidf(t + d)` and `q = clamp((uint32)(1 + 65534 * pnew), 1, 65535)` where `t = log((base_p / 65536) / (1 - base_p / 65536))`:

| Metric | `100KB R3D` (`268,248` calls) | `1MB R3D` (`2,331,534` calls) |
|---|---:|---:|
| `s.delta` min / max | `-3.2278` / `3.3857` | `-3.2989` / `3.2820` |
| `s.delta` mean +- std | `-0.02721` +- `0.52090` | `-0.01748` +- `0.45390` |
| `|s.delta|` mean +- std | `0.35539` +- `0.38180` | `0.31624` +- `0.32607` |
| `s.delta == 0` / `|s.delta| < 1e-4` | `0` / `74` | `0` / `645` |
| `delta` clamped (`>8` / `<-8`) / nonfinite | `0/0` / `0` | `0/0` / `0` |
| `pnew` min / max | `1.41044e-05` / `0.999988` | `1.14118e-05` / `0.999987` |
| `q` saturated at `1` / `65535` | `4` / `0` | `6` / `0` |
| `q - base_p` mean +- std (16-bit units) | `-93.38` +- `1868.86` | `-45.54` +- `1882.80` |
| `|q - base_p|` mean (16-bit units) | `1059.27` | `1091.02` |
| `(q - base_p) / 65536` mean +- std | `-0.001425` +- `0.028517` | `-0.000695` +- `0.028729` |

**`delta` Histogram & Bit-Position Breakdown (`1MB R3D`):** Most `delta` magnitudes fall in `[0.01, 1.0]` (`89.0%` within `[-1, +1]`, peak bin `[-0.5,-0.1)` = `642,303` and `(0.1,0.5]` = `637,209`). By intra-byte bit position `bp=0..7`, `delta` exhibits consistent asymmetric bit-position sign patterns on both fixtures: positive mean `q - base_p` on `bp=1` (`+116` / `+143`) and `bp=2` (`+156` / `+185`), and negative mean `q - base_p` on `bp=0` (`-83` / `-159`), `bp=4` (`-385` / `-222`), `bp=5` (`-272` / `-193`), and `bp=6` (`-201` / `-151`).

---

## 10. Final Coder-Facing Probability Trace

Recorded at the exact `floor_stage::Mid(x1_, x2_, p32_final)` boundary inside `Encoder::Encode()` and `Decoder::Decode()` (`diag_trace_p32.bin`, little-endian `uint32_t`, probability `p = p32_final / 2^32`):
- **`100KB` (`433,110` decisions = `1,732,440` B/trace):** `R2D` trace SHA-256 `7dc9917f69547b0678d1e6b4f40cd9c870ba83f71f823f11d405566034e64c90`; `R3D` trace SHA-256 `d3814e0409de7ad48dee08cccd9ae1df6fa272336b554c6eef82e7a607967ddf`.
- **`1MB` (`4,619,573` decisions = `18,478,292` B/trace):** `R2D` trace SHA-256 `6fa03c403b29b1f6188317be7f26cdd540c296eda811e94d0a286a47f70ef69f`; `R3D` trace SHA-256 `f58f459e314526cdbe0ce2c45a56f180f0a2c7f101fb677581c9ab3f4d94684b`.
- **Pipeline Stage Separation (`base_p -> bit_head -> floor_ -> SemCorrect`):**
  1. `r2d_vs_r3d_base_p16_equal == true` on both `100KB` and `1MB`: `Predictor::Predict()` returns the identical 16-bit prediction before `bit_head::Adjust()`.
  2. `sem_changed_p32 == 0` on all runs (`SEMCACHE=OFF`).
  3. `floor_changed_p32` equals `164,397` (`100KB`) and `2,287,476` (`1MB`) in **both** `R2D` and `R3D`, strictly within the `adepth_skipped` subset where `BITLSTM` never executes (`kFMax = 0`). Thus BITLSTM's `p32` changes (`bitl_changed_p16 = 267,621` at `100KB`, `2,327,683` at `1MB`) pass cleanly verbatim (`q << 16`) into `floor_stage::Mid`.

---

## 11. Encoder/Decoder Trace Parity

All four within-configuration encoder vs decoder comparisons achieved **zero mismatches (`0` differing decisions out of `433,110` and `4,619,573`)**, identical `diag_trace_p32.bin` SHA-256, identical `diag_summary.json` lifecycle/output stats, and identical `diag_features.csv`:
- `100KB R2D`: `0` / `433,110` (`cmp -s == 0`)
- `100KB R3D`: `0` / `433,110` (`cmp -s == 0`)
- `1MB R2D`: `0` / `4,619,573` (`cmp -s == 0`)
- `1MB R3D`: `0` / `4,619,573` (`cmp -s == 0`)

---

## 12. R2/R3 Probability Divergence Analysis (`R2D comp` vs `R3D comp`)

| Metric (`p = p32_final / 2^32`) | `100KB` | `1MB` |
|---|---:|---:|
| Total Decisions | `433,110` | `4,619,573` |
| Differing Decisions (`p32_R2 != p32_R3`) | `267,621` (`61.7905%`) | `2,327,683` (`50.3874%`) |
| First Differing Decision / Source Byte | `dec 0` / `byte 0` | `dec 0` / `byte 0` |
| Mean `|dp|` (all / differing only) | `0.010011` / `0.016201` | `0.008402` / `0.016675` |
| Max `|dp|` | `0.449814` | `0.530258` |
| Signed Mean `dp` (`R3 - R2`) (all / differing) | `-0.000883` / `-0.001428` | `-0.000351` / `-0.000696` |
| Helpful Decisions (`dbits < 0`) / Bits Saved | `146,332` (`-6210.28` bits) | `1,076,083` (`-55867.47` bits) |
| Harmful Decisions (`dbits > 0`) / Bits Lost | `121,289` (`+6506.86` bits) | `1,251,600` (`+57152.86` bits) |
| Net Ideal Shannon Delta (`dbits` / `B`) | `+296.58` bits (`+37.07` B) | `+1285.39` bits (`+160.67` B) |
| Actual Clean Archive Delta (`R3 - R2`) | **`+37` B** (`13,317 - 13,280`) | **`+161` B** (`119,826 - 119,665`) |
| Pushed Toward Extreme vs Toward `0.5` | `148,890` vs `118,729` | `1,068,308` vs `1,259,366` |

**Magnitude Distribution of `|dp|` (`100KB` / `1MB`):**
- `==0`: `165,489` (`100KB`), `2,291,890` (`1MB`)
- `(0,1e-4]`: `7,315` (`100KB`), `48,605` (`1MB`)
- `(1e-4,1e-3]`: `45,472` (`100KB`), `361,327` (`1MB`)
- `(1e-3,1e-2]`: `101,881` (`100KB`), `894,216` (`1MB`)
- `(1e-2,5e-2]`: `91,381` (`100KB`), `834,534` (`1MB`)
- `(5e-2,0.1]`: `18,127` (`100KB`), `160,142` (`1MB`)
- `(0.1,1]`: `3,445` (`100KB`), `28,859` (`1MB`)

---

## 13. Localization of Archive Penalty

### 13.1 Spatial Distribution Across `4,096`-Byte Source Blocks
- **Not confined to initialization:** On `100KB`, the first `1,024` decisions contribute `+2.77` bits (`+0.35` B out of `+37.07` B); on `1MB`, the first `1,024` decisions actually *saved* `-7.29` bits (`-0.91` B).
- **Broadly distributed with localized clusters:**
  - **`100KB` (`14` blocks):** `12` losing vs `2` winning (`blk 11: -1.92 B`, `blk 12: -0.65 B`), ranging from `-1.92 B` to `+5.95 B` (`blk 8`).
  - **`1MB` (`147` blocks):** `105` losing vs `42` winning; every quartile loses (`Q1 blks 0..35: +69.24 B`, `Q2 blks 36..71: +20.01 B`, `Q3 blks 72..107: +34.96 B`, `Q4 blks 108..146: +36.46 B`). Notable localized losses include blocks `20..23` (`+24.32` B combined despite only `16.2%–26.4%` divergence), while top winning blocks reached `-4.33` B (`blk 17`) and `-3.18` B (`blk 95`).

### 13.2 Confidence-Regime Localization (`base_p` Bins — Primary Finding)

| `base_p` Bin | `100KB` Decisions | `100KB` `sum_delta_bytes` | `1MB` Decisions | `1MB` `sum_delta_bytes` | `1MB` Emp `P(1)` / Mean `R2` / Mean `R3` |
|---|---:|---:|---:|---:|---|
| `<0.01` | `155,414` | `-4.98` B | `1,816,678` | **`-20.92` B** | `0.00087` / `0.00079` / `0.00088` |
| `[0.01,0.1)` | `41,908` | `+4.53` B | `376,433` | **`-37.88` B** | `0.04239` / `0.04099` / `0.04227` |
| `[0.1,0.3)` | `30,480` | `+8.46` B | `276,228` | **`+48.68` B** | `0.19428` / `0.19070` / `0.19127` |
| `[0.3,0.7)` | `44,356` | `+22.05` B | `398,746` | **`+147.87` B** | `0.49405` / `0.49506` / `0.49305` |
| `[0.7,0.9)` | `27,521` | `+4.58` B | `250,627` | **`+43.96` B** | `0.80819` / `0.81074` / `0.80864` |
| `[0.9,0.99)` | `41,378` | `+2.29` B | `372,037` | **`-7.44` B** | `0.95737` / `0.95900` / `0.95665` |
| `>=0.99` | `92,053` | `+0.14` B | `1,128,824` | **`-13.60` B** | `0.99882` / `0.99892` / `0.99873` |

This table establishes the primary statistical localization: on `1MB`, BITLSTM **improves** compression in the extreme tails (`<0.1`: `-58.80` B; `>=0.9`: `-21.04` B; combined `-79.84` B), yet loses **`+240.51` B** on intermediate uncertain mixer-path bits (`[0.1, 0.9)`), dominated by `[0.3, 0.7)` (`+147.87` B on `1MB` and `+22.05` B on `100KB`). Note: arithmetic coder interval evolution causes small differences (`~0.07` B / `~0.33` B) between ideal Shannon totals and exact compressed byte counts.

---

## 14. Instrumentation Transparency

Every diagnostic compression archive matched its unmodified clean Stage 3 reference byte-for-byte (`cmp -s == 0`):

| Fixture | Cfg | Clean Reference Bytes / SHA-256 | Diagnostic Output Bytes / SHA-256 | `cmp -s` |
|---|---|---|---|---:|
| `100KB` | `R2D` | Identical (`13,280` B) | `13,280` / `6d42c4b8ac3ec02acd24f261a03b642a84190402e7c4d0169c45e3d0c7df7966` | `0` (`PASS`) |
| `100KB` | `R3D` | Identical (`13,317` B) | `13,317` / `25fea763aa72a394d364523c1a40b6025eafacd0163e3a37ffcf4adcd29c7414` | `0` (`PASS`) |
| `1MB` | `R2D` | Identical (`119,665` B) | `119,665` / `614931dea2ad3baf7d62c4c293e6a9ddfec04663f42343f36f03744104b35556` | `0` (`PASS`) |
| `1MB` | `R3D` | Identical (`119,826` B) | `119,826` / `28c72fc5c60e09841145b8fbf71adf0c919f84cdb8b81ede10d87ec39e8f8ac9` | `0` (`PASS`) |

Additionally, all diagnostic decoders restored their exact original fixtures (`cmp -s == 0`).

---

## 15. Resource and Runtime Observations

All 8 runs satisfied all safety gates (`0` swaps, `0` major faults, Peak RSS well under `7.00 GiB`, `PPMd` shrunk to `65,544 KiB` steady with `12,288` B disk spill):
- `100KB`: Peak RSS `4,383,640–4,388,380 KiB` (`4.181–4.185 GiB`), wall `39.03–41.31 s`. Trace artifacts totaled `~4.8 MiB` per run.
- `1MB`: Peak RSS `5,532,976–5,535,708 KiB` (`5.277–5.279 GiB`), wall `305.72–399.49 s`. Trace artifacts totaled `~50.8 MiB` per run (`18,478,292` B `diag_trace_p32.bin`).

---

## 16. Calibration Assessment

- **Verified Structural & Input Health:** Slot 1 (`32` cells, `11,009` weights) loaded completely; all `82` active columns (`x[0..81]`) matched expected source semantics with `0` non-finite entries; `x[33..36]` were 100% zero; output `s.delta` never hit the `+-8.0` clamp (`max |delta| = 3.39`) and never produced non-finite probabilities.
- **Calibration Deficit Measured Directly:** Although mean `p_R3` closely tracks empirical `P(1)` in aggregate (`[0.3, 0.7)`: `0.49305` vs `emp_p1 0.49405`), individual per-bit adjustments (`|delta| mean = 0.316`) are helpful only `46.23%` of the time vs harmful `53.77%` of the time on `1MB`, producing net excess cross-entropy concentrated in `[0.1, 0.9)`.
- **Expected Training Calibration Metadata:** `UNKNOWN` (exact `enwik9` training feature means/variances are absent from the source repository and `.h` weight blob).
- **Distinguishing Facts from Causal Hypotheses:**
  - *Measured Fact:* `x[33..36]` (`SemAppend`) are `0.0f` on 100% of calls, `s.i >> 3` refreshes `hidC` every 8 BITLSTM-active bits (while `adepth` skips `~38–50%` of bits), and frozen Slot-1 weights degrade `[0.1, 0.9)` cross-entropy by `+240.51` B (`+160.67` B net) at `1MB`.
  - *Unverified Causal Hypothesis:* Missing `SEMCACHE` inputs (`x[33..36] == 0.0f`) and/or `enwik9`-vs-`100KB/1MB` domain/predictor mismatch reduce frozen Slot-1 prediction accuracy slightly below the quadratic variance break-even threshold in `[0.1, 0.9)`. Testing SEMCACHE-enabled counterfactuals or Stage-3-matched calibration requires a separate authorized experiment.

---

## 17. Risks and Unresolved Questions

1. **SEMCACHE Counterfactual Still Untested:** Whether enabling `SEMCACHE` turns Slot 1's `[0.1, 0.9)` prediction net-positive (or whether Slot 1 still requires retraining/recalibration without `enwik9` Gate/Prompt/Z3) remains `UNKNOWN` without an authorized ablation.
2. **`hidC` Refresh Alignment (`s.i >> 3` vs Stream Byte):** Whether refreshing `hidC` per actual stream byte vs every `8` BITLSTM-active bits materially affects accuracy is unmeasured (`0` vs `s.i >> 3` is upstream behavior in `bit_head.cpp:1043`).
3. **Larger-Scale Generalization (`4MB+`):** Behavior on `4MB`, `10MB`, or `enwik9` (where `Slot 2` was compiled out in `R3`) cannot be inferred directly without solving/deciding Stage 3 calibration first.

---

## 18. Final Engineering Verdict

**Verdict:** **`PASS — DIAGNOSTIC ATTRIBUTION ESTABLISHED`**

Diagnostic builds `R2D` and `R3D` are 100% behavior-preserving (`cmp -s == 0` against clean `R2`/`R3` archives), encoder/decoder probability traces match identically (`0` mismatches across `433,110` and `4,619,573` decisions), all `82` inputs and Slot 1 weights are verified (`0` NaNs, `x[33..36] == 0.0f`), and the `+37` B (`100KB`) / `+161` B (`1MB`) archive penalty is localized down to `~0.4` B via exact coder-boundary cross-entropy: frozen Slot-1 `delta` saves `-79.84` B in extreme tails on `1MB` but introduces net-harmful variance (`46.2%` win vs `53.8%` loss, `+240.51` B lost) in uncertain `[0.1, 0.9)` mixer-path bits. Stage 3 should **remain paused before `4MB` (`012E4`)** pending an engineering decision on Stage 3 calibration / SEMCACHE sequencing.
