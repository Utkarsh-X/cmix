#!/usr/bin/env python3
"""
TASK013C — Isolated temporary CMIX R5a (-DNEURAL_Z3=1) end-to-end synthetic roundtrip.
Builds strictly in /tmp/task013c_cmix without modifying /root/cmix-neif-2.0-src or the repo.
"""
import hashlib
import os
import shutil
import subprocess
import sys

SRC = "/root/cmix-neif-2.0-src"
CAR = "/mnt/e/compress-neif2-task012-history/competitive_architecture_research"
WORK = "/tmp/task013c_cmix"
FIXTURE = "/tmp/task013c_cmix_run/synthetic_3page.xml"
SYNTH_XML = (
    "<mediawiki>\n"
    "  <siteinfo><sitename>Wikipedia</sitename></siteinfo>\n"
    "  <!-- Preamble s=0 anchor: [[ZeroPageOnly]] -->\n"
    "  <page>\n"
    "    <title>FillerZero</title>\n"
    "    <id>1</id>\n"
    "    <revision>\n"
    "      <text>This is the filler article establishing nonzero stream offsets for subsequent pages.</text>\n"
    "    </revision>\n"
    "  </page>\n"
    "  <page>\n"
    "    <title>SourceArticleOne</title>\n"
    "    <id>2</id>\n"
    "    <revision>\n"
    "      <text>In historical cryptography, [[AlphaBeta]] was documented as a deterministic protocol, "
    "with [[AlphaBeta]] repeated and [[UnmatchedTarget]] ignored.</text>\n"
    "    </revision>\n"
    "  </page>\n"
    "  <page>\n"
    "    <title>AlphaBeta</title>\n"
    "    <id>3</id>\n"
    "    <revision>\n"
    "      <text>Target article body that must never appear in its own causal prefix. Also [[AlphaBeta]] self-ref.</text>\n"
    "    </revision>\n"
    "  </page>\n"
    "</mediawiki>\n"
)

if os.path.exists(WORK):
    shutil.rmtree(WORK)
shutil.copytree(SRC, WORK, ignore=shutil.ignore_patterns(".git"))

# Apply committed R4 + Option 3 patches
patches = [
    ("neural_harness.patch", "-p1"),
    ("neural_tf1_only.patch", "-p1"),
    ("neural_fastweights.patch", "-p1"),
    ("neural_bitlstm.patch", "-p1"),
    ("neural_bitlstm_alpha05.patch", "-p3"),
    ("ppmd_option3.patch", "-p3"),
]
for pname, plevel in patches:
    r = subprocess.run(["patch", plevel, "-i", f"{CAR}/{pname}"], cwd=WORK, capture_output=True, text=True)
    if r.returncode != 0:
        print("PATCH FAILED:", pname, r.stdout, r.stderr)
        sys.exit(1)

# Apply isolated R5a NEURAL_Z3=1 overlay to transformer.h, tf1_z3.cpp, tf1_engine.cpp, makefile
with open(f"{WORK}/src/transformer.h", "r") as f:
    th = f.read()
th = th.replace(
    "#if NEURAL_BITLSTM_ALPHA_HALF && !NEURAL_BITLSTM\n#error \"NEURAL_BITLSTM_ALPHA_HALF=1 requires NEURAL_BITLSTM=1\"\n#endif",
    "#if NEURAL_BITLSTM_ALPHA_HALF && !NEURAL_BITLSTM\n#error \"NEURAL_BITLSTM_ALPHA_HALF=1 requires NEURAL_BITLSTM=1\"\n#endif\n#ifndef NEURAL_Z3\n#define NEURAL_Z3 0\n#endif\n#if NEURAL_Z3 && (!NEURAL_HARNESS || !NEURAL_TF1_ONLY || !NEURAL_FASTWEIGHTS || !NEURAL_BITLSTM || !NEURAL_BITLSTM_ALPHA_HALF)\n#error \"NEURAL_Z3=1 requires full R4 stack\"\n#endif"
)
with open(f"{WORK}/src/transformer.h", "w") as f:
    f.write(th)

with open(f"{WORK}/src/tf1/tf1_z3.cpp", "r") as f:
    z3 = f.read()
z3 = z3.replace("#if defined(NEURAL_TF1_ONLY) && NEURAL_TF1_ONLY", "#if defined(NEURAL_TF1_ONLY) && NEURAL_TF1_ONLY && !(defined(NEURAL_Z3) && NEURAL_Z3)")
z3 = z3.replace(
    """long long CoderZ3::Quelle(long long a) const {
  if (a >= s_lauf_ab_) {
    __builtin_unreachable()
;
  }
  size_t lo = 0, hi = s_ab_.size();
  while (lo < hi) {                                // first start > a
    const size_t m = (lo + hi) / 2;
    if ((long long)s_ab_[m] <= a) lo = m + 1; else hi = m;
  }
  if (lo == 0) __builtin_unreachable();
  return (long long)lo - 1;
}""",
    """long long CoderZ3::Quelle(long long a) const {
  if (a < 0 || a >= s_lauf_ab_ || s_ab_.empty()) return -1;
  size_t lo = 0, hi = s_ab_.size();
  while (lo < hi) {
    const size_t m = (lo + hi) / 2;
    if ((long long)s_ab_[m] <= a) lo = m + 1; else hi = m;
  }
  if (lo == 0) return -1;
  return (long long)lo - 1;
}"""
)
z3 = z3.replace(
    "for (int k = 0; k < n_taken; ++k) q_seite_[(size_t)k] = Quelle(taken_a[k]);",
    "for (int k = 0; k < n_taken; ++k) { q_seite_[(size_t)k] = Quelle(taken_a[k]); if (q_seite_[(size_t)k] < 0) return; }"
)
z3 = z3.replace(
    "if (s == 0) {                                  // the head of the stream, no page",
    "if (s <= 0) {                                  // s <= 0 invalid or head of stream"
)
with open(f"{WORK}/src/tf1/tf1_z3.cpp", "w") as f:
    f.write(z3)

with open(f"{WORK}/src/tf1/tf1_engine.cpp", "r") as f:
    eng = f.read()
eng = eng.replace(
    """#if !defined(NEURAL_TF1_ONLY) || !NEURAL_TF1_ONLY
  if (!ta_tok)
  if (rule_view::z3_orig) {
    const unsigned char* fr = nullptr;
    const int n = rule_view::Frei(&fr);
    for (int k = 0; k < n; ++k)
      s.z3->Observe((unsigned char)s.byte_to_index[fr[k]], k + 1 == n && doc_break);
  } else
  {
    const unsigned char* alt = nullptr;
    const int n = redirect_table::tab.Alt(&alt);
    for (int k = 0; k < n; ++k)
      s.z3->Observe((unsigned char)s.byte_to_index[alt[k]],
                    k + 1 == n && doc_break);
    if (redirect_table::tab.FromBytes() && byte == 0x0a) rule_view::z3_orig = true;
  }
  if (at_separator) s.z3->PageEnd(s.prompt->InRedirect());
#endif""",
    """#if !defined(NEURAL_TF1_ONLY) || !NEURAL_TF1_ONLY
  if (!ta_tok)
  if (rule_view::z3_orig) {
    const unsigned char* fr = nullptr;
    const int n = rule_view::Frei(&fr);
    for (int k = 0; k < n; ++k)
      s.z3->Observe((unsigned char)s.byte_to_index[fr[k]], k + 1 == n && doc_break);
  } else
  {
    const unsigned char* alt = nullptr;
    const int n = redirect_table::tab.Alt(&alt);
    for (int k = 0; k < n; ++k)
      s.z3->Observe((unsigned char)s.byte_to_index[alt[k]],
                    k + 1 == n && doc_break);
    if (redirect_table::tab.FromBytes() && byte == 0x0a) rule_view::z3_orig = true;
  }
  if (at_separator) s.z3->PageEnd(s.prompt->InRedirect());
#elif defined(NEURAL_Z3) && NEURAL_Z3
  if (!ta_tok) {
    s.z3->Observe((unsigned char)token, doc_break);
  }
  if (at_separator) {
    s.z3->PageEnd(false);
    fprintf(stderr, "[Z3_TRACE] PageEnd(false) token_pos=%llu\\n", s.article_tokens);
  }
#endif"""
)
with open(f"{WORK}/src/tf1/tf1_engine.cpp", "w") as f:
    f.write(eng)

# Build cmix_neural_r4 with -DNEURAL_Z3=1 passed via make override or append r5a target
with open(f"{WORK}/makefile", "r") as f:
    mk = f.read()
mk += """
cmix_neural_r5a: CPPFLAGS_PART-THAT-CAN-BE-SLOW    += -DAUX_BUILD=1 -DNEURAL_HARNESS=1 -DNEURAL_TF1_ONLY=1 -DNEURAL_FASTWEIGHTS=1 -DNEURAL_BITLSTM=1 -DNEURAL_BITLSTM_ALPHA_HALF=1 -DNEURAL_Z3=1
cmix_neural_r5a: CPPFLAGS_PART-THAT-SHOULD-BE-FAST += -flto -DAUX_BUILD=1 -DNEURAL_HARNESS=1 -DNEURAL_TF1_ONLY=1 -DNEURAL_FASTWEIGHTS=1 -DNEURAL_BITLSTM=1 -DNEURAL_BITLSTM_ALPHA_HALF=1 -DNEURAL_Z3=1
cmix_neural_r5a: CPPFLAGS_PART-THAT-IS-COLD        += -DAUX_BUILD=1 -DNEURAL_HARNESS=1 -DNEURAL_TF1_ONLY=1 -DNEURAL_FASTWEIGHTS=1 -DNEURAL_BITLSTM=1 -DNEURAL_BITLSTM_ALPHA_HALF=1 -DNEURAL_Z3=1
cmix_neural_r5a: TF1_CXXFLAGS                      += -DNEURAL_HARNESS=1 -DNEURAL_TF1_ONLY=1 -DNEURAL_FASTWEIGHTS=1 -DNEURAL_BITLSTM=1 -DNEURAL_BITLSTM_ALPHA_HALF=1 -DNEURAL_Z3=1
cmix_neural_r5a: BITL_CXXFLAGS                     += -DNEURAL_HARNESS=1 -DNEURAL_TF1_ONLY=1 -DNEURAL_FASTWEIGHTS=1 -DNEURAL_BITLSTM=1 -DNEURAL_BITLSTM_ALPHA_HALF=1 -DNEURAL_Z3=1
cmix_neural_r5a: LFLAGS                            += -flto
cmix_neural_r5a: cmix
\tmv cmix cmix_neural_r5a
"""
with open(f"{WORK}/makefile", "w") as f:
    f.write(mk)

br = subprocess.run(["make", "CC=clang++-18", "cmix_neural_r5a", "-j4"], cwd=WORK, capture_output=True, text=True)
print("BUILD_RC:", br.returncode)
if br.returncode != 0:
    print(br.stderr[-2000:])
    sys.exit(1)

run_dir = "/tmp/task013c_cmix_run"
if os.path.exists(run_dir):
    shutil.rmtree(run_dir)
os.makedirs(run_dir)
with open(FIXTURE, "wb") as f:
    f.write(SYNTH_XML.encode("utf-8"))
os.symlink(f"{WORK}/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5", f"{run_dir}/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5")

env = os.environ.copy()
env["CMIX_NEURAL_VOCAB"] = "208"

def run_cmix(args, label):
    r = subprocess.run(
        ["/usr/bin/time", "-v", f"{WORK}/cmix_neural_r5a"] + args,
        cwd=run_dir, env=env, capture_output=True, text=True
    )
    print(f"--- {label} rc={r.returncode} ---")
    for line in r.stderr.splitlines():
        if "[Z3_TRACE]" in line or "Maximum resident" in line or "Elapsed" in line or "Swaps" in line:
            print(" ", line)
    if r.returncode != 0:
        print(r.stderr[-1000:])
        sys.exit(1)

dict_p = f"{WORK}/dictionary/english.dic"
run_cmix(["-c", dict_p, FIXTURE, "out1.cmix"], "COMP_1")
if os.path.exists(f"{run_dir}/ppm.page"):
    os.remove(f"{run_dir}/ppm.page")
run_cmix(["-c", dict_p, FIXTURE, "out2.cmix"], "COMP_2")
if os.path.exists(f"{run_dir}/ppm.page"):
    os.remove(f"{run_dir}/ppm.page")
run_cmix(["-d", dict_p, "out1.cmix", "restored.xml"], "DEC_1")

with open(f"{run_dir}/out1.cmix", "rb") as f:
    b1 = f.read()
with open(f"{run_dir}/out2.cmix", "rb") as f:
    b2 = f.read()
with open(f"{run_dir}/restored.xml", "rb") as f:
    dec = f.read()
with open(FIXTURE, "rb") as f:
    orig = f.read()

s1 = hashlib.sha256(b1).hexdigest()
s2 = hashlib.sha256(b2).hexdigest()
sd = hashlib.sha256(dec).hexdigest()
so = hashlib.sha256(orig).hexdigest()
print(f"COMP1 bytes={len(b1)} sha256={s1}")
print(f"COMP2 bytes={len(b2)} sha256={s2} deterministic={s1 == s2}")
print(f"DEC   bytes={len(dec)} sha256={sd} lossless={dec == orig} orig_sha256={so}")
