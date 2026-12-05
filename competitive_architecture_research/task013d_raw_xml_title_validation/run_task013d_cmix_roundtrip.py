#!/usr/bin/env python3
"""
TASK013D Section 8 — Isolated temporary CMIX R5a (NEURAL_Z3=1 + raw-XML title extractor)
end-to-end validation on synthetic_3page.xml with english.dic.
Builds strictly in /tmp/task013d_cmix without modifying /root/cmix-neif-2.0-src or the repo.
"""
import hashlib
import os
import shutil
import subprocess
import sys

SRC = "/root/cmix-neif-2.0-src"
CAR = "/mnt/e/compress-neif2-task012-history/competitive_architecture_research"
WORK = "/tmp/task013d_cmix"
RUN_DIR = "/tmp/task013d_cmix_run"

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

# 1. transformer.h: add NEURAL_Z3 guard
with open(f"{WORK}/src/transformer.h", "r") as f:
    th = f.read()
th = th.replace(
    "#if NEURAL_BITLSTM_ALPHA_HALF && !NEURAL_BITLSTM\n#error \"NEURAL_BITLSTM_ALPHA_HALF=1 requires NEURAL_BITLSTM=1\"\n#endif",
    "#if NEURAL_BITLSTM_ALPHA_HALF && !NEURAL_BITLSTM\n#error \"NEURAL_BITLSTM_ALPHA_HALF=1 requires NEURAL_BITLSTM=1\"\n#endif\n#ifndef NEURAL_Z3\n#define NEURAL_Z3 0\n#endif\n#if NEURAL_Z3 && (!NEURAL_HARNESS || !NEURAL_TF1_ONLY || !NEURAL_FASTWEIGHTS || !NEURAL_BITLSTM || !NEURAL_BITLSTM_ALPHA_HALF)\n#error \"NEURAL_Z3=1 requires full R4 stack\"\n#endif"
)
with open(f"{WORK}/src/transformer.h", "w") as f:
    f.write(th)

# 2. tf1_z3.h: add s_titel_ab_, s_lauf_titel_ab_, xml_state_, xml_wait_
with open(f"{WORK}/src/tf1/tf1_z3.h", "r") as f:
    zh = f.read()
zh = zh.replace(
    "  std::vector<uint32_t> s_zi_;",
    "  std::vector<uint32_t> s_zi_;\n"
    "  std::vector<uint32_t> s_titel_ab_;\n"
    "  long long s_lauf_titel_ab_ = 0;\n"
    "  int xml_state_ = 0;\n"
    "  int xml_wait_ = 0;"
)
with open(f"{WORK}/src/tf1/tf1_z3.h", "w") as f:
    f.write(zh)

# 3. tf1_z3.cpp: enable under NEURAL_Z3, raw-XML Observe(), s_titel_ab_, safe Quelle() == -1
with open(f"{WORK}/src/tf1/tf1_z3.cpp", "r") as f:
    zc = f.read()
zc = zc.replace("#if defined(NEURAL_TF1_ONLY) && NEURAL_TF1_ONLY", "#if defined(NEURAL_TF1_ONLY) && NEURAL_TF1_ONLY && !(defined(NEURAL_Z3) && NEURAL_Z3)")

old_obs_tail = """void CoderZ3::Observe(unsigned char token, bool piece_end) {
#if defined(NEURAL_TF1_ONLY) && NEURAL_TF1_ONLY && !(defined(NEURAL_Z3) && NEURAL_Z3)
  (void)token; (void)piece_end;
  return;
#endif"""
# Note: we want raw-XML Observe() ONLY when NEURAL_Z3 is active
zc = zc.replace(
    """  if (piece_end) {                     // the next position is the title
    article_start_ = pos_;
    in_title_ = true;
    return;
  }
  if (!in_title_) return;

  const int k = TitleEndLen();
  const long long len_here = pos_ - article_start_;     // tokens since start
  if (len_here >= k) {
    const unsigned char* t = tail_ + sizeof(tail_) - k;
    if (memcmp(t, TitleEnd(), (size_t)k) == 0) {
      const int title_len = (int)(len_here - k);
      in_title_ = false;
      const int voll = title_len + (int)census_title::zusatz.size();   // the restored title
      if (voll >= kMinTitleTokens && voll <= kMaxTitleTokens) {
        BuildPrefixNow(title_len);
      }
      return;
    }
  }
  if (len_here > kMaxTitleTokens + k) in_title_ = false;   // no title""",
    """#if defined(NEURAL_Z3) && NEURAL_Z3
  static const unsigned char kXmlPageOpen[5]  = { 0x28, 0xaf, 0x68, 0x2a, 0x08 };
  static const unsigned char kXmlTitleOpen[4] = { 0x28, 0xaf, 0x6b, 0x2a };
  static const unsigned char kXmlTitleClose[5]= { 0x28, 0x1a, 0xaf, 0x6b, 0x2a };
  if (piece_end) {
    xml_state_ = 1;
    xml_wait_ = 0;
    in_title_ = false;
    return;
  }
  if (xml_state_ == 0) {
    if (pos_ >= 5 && memcmp(tail_ + sizeof(tail_) - 5, kXmlPageOpen, 5) == 0) {
      xml_state_ = 1;
      xml_wait_ = 0;
    }
    return;
  }
  if (xml_state_ == 1) {
    ++xml_wait_;
    if (pos_ >= 4 && memcmp(tail_ + sizeof(tail_) - 4, kXmlTitleOpen, 4) == 0) {
      xml_state_ = 2;
      in_title_ = true;
      article_start_ = pos_;
      s_lauf_titel_ab_ = pos_;
      return;
    }
    if (xml_wait_ > 64) { xml_state_ = 0; s_lauf_tl_ = 0; }
    return;
  }
  if (xml_state_ == 2) {
    const long long len_here = pos_ - article_start_;
    if (len_here >= 5 && memcmp(tail_ + sizeof(tail_) - 5, kXmlTitleClose, 5) == 0) {
      const int title_len = (int)(len_here - 5);
      xml_state_ = 3;
      in_title_ = false;
      s_lauf_tl_ = (title_len > 0 && title_len <= kMaxTitleTokens) ? title_len : 0;
      if (s_lauf_tl_ > 0) s_lauf_zi_ = census_title::zusatz_i;
      const int voll = title_len + (int)census_title::zusatz.size();
      if (voll >= kMinTitleTokens && voll <= kMaxTitleTokens) {
        BuildPrefixNow(title_len);
      }
      return;
    }
    if (len_here > kMaxTitleTokens + 5 || token == 0x08) {
      xml_state_ = 3;
      in_title_ = false;
      s_lauf_tl_ = 0;
    }
    return;
  }
#else
  if (piece_end) {
    article_start_ = pos_;
    in_title_ = true;
    return;
  }
  if (!in_title_) return;

  const int k = TitleEndLen();
  const long long len_here = pos_ - article_start_;
  if (len_here >= k) {
    const unsigned char* t = tail_ + sizeof(tail_) - k;
    if (memcmp(t, TitleEnd(), (size_t)k) == 0) {
      const int title_len = (int)(len_here - k);
      in_title_ = false;
      const int voll = title_len + (int)census_title::zusatz.size();
      if (voll >= kMinTitleTokens && voll <= kMaxTitleTokens) {
        BuildPrefixNow(title_len);
      }
      return;
    }
  }
  if (len_here > kMaxTitleTokens + k) in_title_ = false;
#endif"""
)
zc = zc.replace(
    "  s_zi_.push_back((uint32_t)(int32_t)(tl ? s_lauf_zi_ : -1));\n  s_lauf_zi_ = -1;",
    "  s_zi_.push_back((uint32_t)(int32_t)(tl ? s_lauf_zi_ : -1));\n"
    "  s_titel_ab_.push_back((uint32_t)s_lauf_titel_ab_);\n"
    "  s_lauf_zi_ = -1;\n"
    "  s_lauf_titel_ab_ = pos_;"
)
zc = zc.replace(
    "  ReadRange((long long)s_ab_[(size_t)s], (long long)s_ab_[(size_t)s] + tl,\n            prefix_.data() + at);",
    "  ReadRange((long long)s_titel_ab_[(size_t)s], (long long)s_titel_ab_[(size_t)s] + tl,\n            prefix_.data() + at);"
)
zc = zc.replace(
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
zc = zc.replace(
    "for (int k = 0; k < n_taken; ++k) q_seite_[(size_t)k] = Quelle(taken_a[k]);",
    "for (int k = 0; k < n_taken; ++k) { q_seite_[(size_t)k] = Quelle(taken_a[k]); if (q_seite_[(size_t)k] < 0) return; }"
)
zc = zc.replace(
    "const long long s = Quelle(a[k]);\n    *chunk_tok += (unsigned long long)(b[k] - a[k]);",
    "const long long s = Quelle(a[k]);\n    if (s < 0) continue;\n    *chunk_tok += (unsigned long long)(b[k] - a[k]);"
)
zc = zc.replace(
    "if (s == 0) {                                  // the head of the stream, no page",
    "if (s <= 0) {"
)
with open(f"{WORK}/src/tf1/tf1_z3.cpp", "w") as f:
    f.write(zc)

# 4. tf1_engine.cpp: call z3->Observe(token, doc_break) and PageEnd(false), and trace TakePrefix fed to TF1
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
    fprintf(stderr, "[Z3_TRACE] PageEnd(false) article_tokens=%llu\\n", s.article_tokens);
  }
#endif"""
)
eng = eng.replace(
    "      s.z3->AddFed((unsigned long long)pn);",
    "      s.z3->AddFed((unsigned long long)pn);\n"
    "#if defined(NEURAL_Z3) && NEURAL_Z3\n"
    "      fprintf(stderr, \"[Z3_TRACE] TF1_PREFIX_FED pn=%d article_tokens=%llu\\n\", pn, s.article_tokens);\n"
    "#endif"
)
with open(f"{WORK}/src/tf1/tf1_engine.cpp", "w") as f:
    f.write(eng)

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

if os.path.exists(RUN_DIR):
    shutil.rmtree(RUN_DIR)
os.makedirs(RUN_DIR)
fixture = f"{RUN_DIR}/synthetic_3page.xml"
with open(fixture, "wb") as f:
    f.write(SYNTH_XML.encode("utf-8"))
os.symlink(f"{WORK}/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5", f"{RUN_DIR}/weights-poc8m_w2048_tf2t3_pruned_v5k_np2.c5")

env = os.environ.copy()
env["CMIX_NEURAL_VOCAB"] = "208"

def run_cmix(args, label):
    r = subprocess.run(["/usr/bin/time", "-v", f"{WORK}/cmix_neural_r5a"] + args, cwd=RUN_DIR, env=env, capture_output=True, text=True)
    print(f"--- {label} rc={r.returncode} ---")
    for line in r.stderr.splitlines():
        if "[Z3_TRACE]" in line or "Maximum resident" in line or "Elapsed" in line or "Swaps" in line:
            print(" ", line)
    if r.returncode != 0:
        print(r.stderr[-1000:])
        sys.exit(1)

dict_p = f"{WORK}/dictionary/english.dic"
run_cmix(["-c", dict_p, fixture, "out1.cmix"], "COMP_1")
if os.path.exists(f"{RUN_DIR}/ppm.page"): os.remove(f"{RUN_DIR}/ppm.page")
run_cmix(["-c", dict_p, fixture, "out2.cmix"], "COMP_2")
if os.path.exists(f"{RUN_DIR}/ppm.page"): os.remove(f"{RUN_DIR}/ppm.page")
run_cmix(["-d", dict_p, "out1.cmix", "restored.xml"], "DEC_1")

b1 = open(f"{RUN_DIR}/out1.cmix", "rb").read()
b2 = open(f"{RUN_DIR}/out2.cmix", "rb").read()
dec = open(f"{RUN_DIR}/restored.xml", "rb").read()
orig = open(fixture, "rb").read()
s1 = hashlib.sha256(b1).hexdigest()
s2 = hashlib.sha256(b2).hexdigest()
sd = hashlib.sha256(dec).hexdigest()
so = hashlib.sha256(orig).hexdigest()
print(f"COMP1 bytes={len(b1)} sha256={s1}")
print(f"COMP2 bytes={len(b2)} sha256={s2} deterministic={s1 == s2}")
print(f"DEC   bytes={len(dec)} sha256={sd} lossless={dec == orig} orig_sha256={so}")
