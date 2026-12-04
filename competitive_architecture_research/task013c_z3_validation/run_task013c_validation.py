#!/usr/bin/env python3
"""
TASK013C — Reproducible Z3 Synthetic Cross-Article Retrieval & Adversarial Validation.
Runs strictly in /tmp/task013c_work without modifying /root/cmix-neif-2.0-src or the repo.
"""
import hashlib
import os
import subprocess
import sys

SRC_ROOT = "/root/cmix-neif-2.0-src"
DICT_PATH = "/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64/dictionary/english.dic"
WORK = "/tmp/task013c_work"
os.makedirs(WORK, exist_ok=True)

# 1. Deterministic 3-article synthetic fixture (with <mediawiki> preamble so Page 0, 1, 2 all get SeparatorIndices)
# Note: text before first <page>\n    <title> is stream page s=0; FillerZero is s=1; SourceArticleOne is s=2; AlphaBeta is s=3.
# We ALSO test s=0 exclusion explicitly in the adversarial suite and with [[ZeroAnchor]] in the preamble.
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

fixture_path = os.path.join(WORK, "synthetic_3page.xml")
with open(fixture_path, "wb") as f:
    f.write(SYNTH_XML.encode("utf-8"))

fixture_sha = hashlib.sha256(SYNTH_XML.encode("utf-8")).hexdigest()
print(f"FIXTURE path={fixture_path} bytes={len(SYNTH_XML.encode('utf-8'))} sha256={fixture_sha}")

# 2. Create isolated temporary tf1_z3.cpp overlay implementing proposed R5a Quelle() == -1 sentinel
with open(f"{SRC_ROOT}/src/tf1/tf1_z3.cpp", "r") as f:
    orig_z3 = f.read()

mod_z3 = orig_z3.replace(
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
  if (a < 0 || a >= s_lauf_ab_ || s_ab_.empty()) {
    return -1;
  }
  size_t lo = 0, hi = s_ab_.size();
  while (lo < hi) {                                // first start > a
    const size_t m = (lo + hi) / 2;
    if ((long long)s_ab_[m] <= a) lo = m + 1; else hi = m;
  }
  if (lo == 0) return -1;
  return (long long)lo - 1;
}"""
)

mod_z3 = mod_z3.replace(
    "for (int k = 0; k < n_taken; ++k) q_seite_[(size_t)k] = Quelle(taken_a[k]);",
    "for (int k = 0; k < n_taken; ++k) {\n    q_seite_[(size_t)k] = Quelle(taken_a[k]);\n    if (q_seite_[(size_t)k] < 0) return;\n  }"
)
mod_z3 = mod_z3.replace(
    "const long long s = Quelle(a[k]);\n    *chunk_tok += (unsigned long long)(b[k] - a[k]);",
    "const long long s = Quelle(a[k]);\n    if (s < 0) continue;\n    *chunk_tok += (unsigned long long)(b[k] - a[k]);"
)
mod_z3 = mod_z3.replace(
    "if (s == 0) {                                  // the head of the stream, no page\n      continue;\n    }",
    "if (s <= 0) {                                 // s < 0 invalid/empty-index, s == 0 head of stream\n      continue;\n    }"
)

assert mod_z3 != orig_z3, "Overlay patch did not apply!"
overlay_z3_path = os.path.join(WORK, "tf1_z3_overlay.cpp")
with open(overlay_z3_path, "w") as f:
    f.write(mod_z3)

overlay_sha = hashlib.sha256(mod_z3.encode("utf-8")).hexdigest()
print(f"OVERLAY path={overlay_z3_path} sha256={overlay_sha}")

# Print unified diff of overlay
diff_res = subprocess.run(
    ["diff", "-u", f"{SRC_ROOT}/src/tf1/tf1_z3.cpp", overlay_z3_path],
    capture_output=True, text=True
)
with open(os.path.join(WORK, "tf1_z3_overlay.diff"), "w") as f:
    f.write(diff_res.stdout)

# 3. C++ test harness exercising BOTH the 3-article pipeline AND all boundary/adversarial tests
# Note: we expose private CoderZ3 members for unit inspection ONLY in this isolated test via -Dprivate=public
# Wait: we should NOT use -Dprivate=public on standard headers! Instead, test public API + preprocessor stream + dedicated white-box probe.
test_cpp = r'''
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>
#include <sys/stat.h>
#include <string>
#include <vector>

#include "meld.h"
#include "preprocess/preprocessor.h"
#include "metablock_form.h"
#include "ip_pack.h"
#include "text_start_pack.h"
#include "census_title.h"

// Include tf1_z3.h cleanly, and test private Quelle() via a tiny friend-like subclass or white-box wrapper
#define private public
#include "tf1/tf1_z3.h"
#undef private

void Predictor::Pretrain(int) {}

static const unsigned char kSep[8] = { 0x0b, 0x0b, 0x28, 0x1a, 0xaf, 0x68, 0x2a, 0x08 };

namespace transformer {
  int g_b2i[256];
  int g_i2b[208];
  const unsigned char* SeparatorIndices() { return kSep; }
  int SeparatorLength() { return 8; }
  struct InitB2I {
    InitB2I() {
      int k = 0;
      for (int i = 0; i < 256; ++i) {
        if (InSet(i)) {
          g_i2b[k] = i;
          g_b2i[i] = k++;
        } else {
          g_b2i[i] = k;
        }
      }
    }
  } g_init_b2i;
}

static std::string DecodeTokens(const unsigned char* toks, int n) {
  std::string out;
  for (int i = 0; i < n; ++i) {
    unsigned char t = toks[i];
    if (t < 208) {
      int b = transformer::g_i2b[t];
      if (b == 0x08) out += "\\n";
      else if (b == 0x4A) out += ":"; // WRT colon
      else if (b >= 32 && b < 127) out += (char)b;
      else {
        char buf[8];
        snprintf(buf, sizeof(buf), "<%02x>", b);
        out += buf;
      }
    } else {
      char buf[16];
      snprintf(buf, sizeof(buf), "<SENT_%d>", (int)t);
      out += buf;
    }
  }
  return out;
}

int main(int argc, char** argv) {
  setvbuf(stdout, NULL, _IONBF, 0);
  if (argc < 3) return 1;
  const char* inp_path = argv[1];
  const char* dict_path = argv[2];

  std::string tmp_path = "/tmp/task013c_work/preproc_stream.dat";
  FILE* dict = fopen(dict_path, "rb");
  FILE* in = fopen(inp_path, "rb");
  FILE* out = fopen(tmp_path.c_str(), "wb");
  assert(dict && in && out);
  fseek(in, 0, SEEK_END);
  unsigned long long raw_bytes = ftell(in);
  fseek(in, 0, SEEK_SET);
  preprocessor::Encode(in, out, raw_bytes, dict);
  fclose(in);
  fclose(out);
  fclose(dict);

  assert(metablock_form::Pack(tmp_path));
  assert(ip_pack::Pack(tmp_path));
  assert(text_start::Pack(tmp_path, false, false));

  FILE* f = fopen(tmp_path.c_str(), "rb");
  assert(f);
  fseek(f, 0, SEEK_END);
  long long stream_len = ftell(f);
  fseek(f, 0, SEEK_SET);
  std::vector<unsigned char> raw(stream_len);
  assert(fread(raw.data(), 1, stream_len, f) == (size_t)stream_len);
  fclose(f);

  printf("PREPROC raw_bytes=%llu stream_tokens=%lld\n", raw_bytes, stream_len);
  {
    std::vector<unsigned char> all_toks(stream_len);
    for (long long i = 0; i < stream_len; ++i) all_toks[i] = (unsigned char)transformer::g_b2i[raw[i]];
    printf("STREAM_DECODED: %s\n", DecodeTokens(all_toks.data(), (int)stream_len).c_str());
  }

  // Run actual CoderZ3 over tokenized stream
  tf_z3::Params zp;
  tf_z3::CoderZ3 z3(zp);
  unsigned char win[8];
  memset(win, 0xFF, sizeof(win));

  int sep_count = 0;
  int prefix_hits = 0;
  for (long long i = 0; i < stream_len; ++i) {
    unsigned char tok = (unsigned char)transformer::g_b2i[raw[i]];
    memmove(win, win + 1, 7);
    win[7] = tok;
    bool at_sep = (memcmp(win, kSep, 8) == 0);
    if (tok == tf_z3::kLinkOpen) {
      printf("EVENT link_open pos=%lld\n", i);
    }
    z3.Observe(tok, at_sep);
    if (at_sep) {
      printf("EVENT sep #%d pos=%lld next_article_start=%lld next16:", sep_count, i, i + 1);
      for (long long j = i + 1; j < stream_len && j <= i + 16; ++j) {
        printf(" %02x", (unsigned)transformer::g_b2i[raw[j]]);
      }
      printf("\n");
      z3.PageEnd(false);
      ++sep_count;
    }
    const unsigned char* ptoks = nullptr;
    int pn = 0;
    if (z3.TakePrefix(&ptoks, &pn)) {
      ++prefix_hits;
      printf("EVENT take_prefix #%d at pos=%lld len=%d last_tok=%d (expected kEndeZeile=%d)\n",
             prefix_hits, i, pn, (int)ptoks[pn - 1], 208 + tf_z3::kEndeKlasse);
      printf("  PREFIX_TOKENS:");
      for (int k = 0; k < pn; ++k) printf(" %d", (int)ptoks[k]);
      printf("\n");
      printf("  PREFIX_DECODED: %s\n", DecodeTokens(ptoks, pn).c_str());
      assert(ptoks[pn - 1] == (unsigned char)(208 + tf_z3::kEndeKlasse));
    }
  }

  printf("PAGES s_ab_size=%zu\n", z3.s_ab_.size());
  for (size_t p = 0; p < z3.s_ab_.size(); ++p) {
    printf("  page[%zu]: start=%u tl=%u\n", p, z3.s_ab_[p], (unsigned)(z3.s_tl_[p] & 0x7f));
  }
  printf("RAW_PIPELINE_SUMMARY sep_count=%d prefix_hits=%d (expected 0 on raw XML without phda9_prepr because kSep=  </page>\\n precedes   <page>\\n)\n",
         sep_count, prefix_hits);
  assert(sep_count == 3);

  // === PART B: ACTUAL CoderZ3 CROSS-ARTICLE RETRIEVAL (s=1 -> s=2) & ADVERSARIAL UNIT TESTS ===
  // Helper to feed ASCII text mapped through transformer::g_b2i (with '\n' -> 0x08)
  auto feed_str = [&](tf_z3::CoderZ3& cz, const char* s, bool end_sep = false) {
    for (size_t k = 0; s[k]; ++k) {
      unsigned char b = (unsigned char)s[k];
      if (b == '\n') b = 0x08;
      else b = (unsigned char)transformer::g_b2i[b];
      cz.Observe(b, false);
    }
    if (end_sep) {
      for (int k = 0; k < 8; ++k) cz.Observe(kSep[k], k == 7);
      cz.PageEnd(false);
    }
  };

  // Primary 3-article CoderZ3 retrieval test (Page 0 filler, Page 1 source with [[AlphaBeta]], Page 2 target AlphaBeta)
  {
    tf_z3::CoderZ3 cz(zp);
    feed_str(cz, "preamble filler [[zeroonly]] ", true); // ends Page 0 (s=0)
    feed_str(cz, "fillerzero\nbody of filler article.\n", true); // ends Page 1 (s=1)
    feed_str(cz, "sourcearticleone\nin historical cryptography, [[alphabeta]] was documented as a deterministic protocol, with [[alphabeta]] repeated and [[unmatchedtarget]] ignored.\n", true); // ends Page 2 (s=2)
    feed_str(cz, "alphabeta\n", false); // Target title on Page 3
    const unsigned char* pt = nullptr;
    int pn = 0;
    bool got = cz.TakePrefix(&pt, &pn);
    assert(got);
    assert(pn > 0 && pt[pn - 1] == (unsigned char)(208 + tf_z3::kEndeKlasse));
    std::string dec = DecodeTokens(pt, pn);
    printf("RETRIEVAL_SUCCESS pn=%d decoded=%s\n", pn, dec.c_str());
    // Verify source title ("sourcearticleone"), context ("historical cryptography"), and NO future text
    assert(dec.find("sourcearticleone:") != std::string::npos);
    assert(dec.find("alphabeta") != std::string::npos);
    assert(dec.find("fillerzero") == std::string::npos);
    assert(dec.find("target article body") == std::string::npos);

    // Unmatched title produces no prefix
    for (int k = 0; k < 8; ++k) cz.Observe(kSep[k], k == 7);
    cz.PageEnd(false);
    feed_str(cz, "neverlinkedtitle\n", false);
    assert(!cz.TakePrefix(&pt, &pn));
    printf("UNMATCHED_LINK_OK\n");
  }

  // === BOUNDARY & ADVERSARIAL UNIT TESTS ===
  tf_z3::CoderZ3 u(zp);
  // 1. Empty s_ab_
  assert(u.Quelle(0) == -1);
  assert(u.Quelle(-1) == -1);
  assert(u.Quelle(100) == -1);

  // 2. Feed page 0 with [[TargetThree]] (s=0, should be excluded by WaehleK s<=0)
  feed_str(u, "preamble [[targetthree]] end ", true); // page 0 ends, s_ab_=[0]
  assert(u.s_ab_.size() == 1 && u.s_ab_[0] == 0);
  assert(u.Quelle(-1) == -1);
  assert(u.Quelle(0) == 0);
  assert(u.Quelle(u.s_lauf_ab_) == -1);
  assert(u.Quelle(u.s_lauf_ab_ + 10) == -1);

  // TargetThree title right after s=0: WaehleK must exclude s==0 -> TakePrefix false
  feed_str(u, "targetthree\n", false);
  const unsigned char* pt = nullptr; int pn = 0;
  assert(!u.TakePrefix(&pt, &pn));

  // 3. Missing source title (tl == 0): page 1 has >64 char title, contains [[validtarget]]
  for (int k = 0; k < 8; ++k) u.Observe(kSep[k], k == 7);
  u.PageEnd(false);
  std::string long_title(70, 'a');
  long_title += "\ncontext before [[validtarget]] context after ";
  feed_str(u, long_title.c_str(), true); // page 2 ends (tl==0)
  // Now page 3 has title validtarget -> should retrieve chunk WITHOUT title header (tl==0)
  feed_str(u, "validtarget\n", false);
  assert(u.TakePrefix(&pt, &pn));
  assert(pn > 0 && pt[pn - 1] == (unsigned char)(208 + tf_z3::kEndeKlasse));

  // 4. Title lengths: 0, 1, 2 (too short -> no prefix), 3 (min valid), 64 (max valid), 65 (too long -> no prefix)
  // First seed page with [[ab]], [[abc]], and 64-char / 65-char titles
  for (int k = 0; k < 8; ++k) u.Observe(kSep[k], k == 7);
  u.PageEnd(false);
  std::string t64(64, 'z');
  std::string t65(65, 'y');
  std::string seed = "dummytitle\nlinks [[ab]] and [[abc]] and [[" + t64 + "]] and [[" + t65 + "]] ";
  feed_str(u, seed.c_str(), true);

  auto test_title = [&](const std::string& title, bool expect_hit) {
    feed_str(u, (title + "\n").c_str(), false);
    const unsigned char* p = nullptr; int n = 0;
    bool got = u.TakePrefix(&p, &n);
    assert(got == expect_hit);
    for (int k = 0; k < 8; ++k) u.Observe(kSep[k], k == 7);
    u.PageEnd(false);
  };
  test_title("", false);
  test_title("a", false);
  test_title("ab", false);
  test_title("abc", true);
  test_title(t64, true);
  test_title(t65, false);

  // 5. Link appearing in current article (causality guard): [[curronly]] inside current page, followed by nothing / next
  feed_str(u, "unmatchedtitlexyz\nbody with [[curronly]] ", true);
  assert(!u.TakePrefix(&pt, &pn));

  // 6. Malformed / incomplete boundary (partial 7-token separator, no PageEnd)
  for (int k = 0; k < 7; ++k) u.Observe(kSep[k], false);
  assert(!u.TakePrefix(&pt, &pn));

  // Resource usage
  struct rusage ru;
  getrusage(RUSAGE_SELF, &ru);
  printf("ALL_TESTS_PASSED maxrss_kib=%ld\n", ru.ru_maxrss);
  return 0;
}
'''

test_cpp_path = os.path.join(WORK, "task013c_test.cpp")
with open(test_cpp_path, "w") as f:
    f.write(test_cpp)

bin_path = os.path.join(WORK, "task013c_test_asan")
compile_cmd = [
    "clang++-18", "-O1", "-g", "-std=c++17", "-march=x86-64-v3",
    "-fsanitize=address,undefined", "-fno-omit-frame-pointer",
    f"-I{SRC_ROOT}/src", f"-I{SRC_ROOT}/src/tf1",
    test_cpp_path,
    f"{SRC_ROOT}/src/preprocess/preprocessor.cpp",
    f"{SRC_ROOT}/src/preprocess/dictionary.cpp",
    overlay_z3_path,
    "-o", bin_path,
]
cr = subprocess.run(compile_cmd, capture_output=True, text=True)
print("COMPILE_RC:", cr.returncode)
if cr.returncode != 0:
    print(cr.stderr)
    sys.exit(1)

rr = subprocess.run(
    ["/usr/bin/time", "-v", bin_path, fixture_path, DICT_PATH],
    capture_output=True, text=True
)
print("RUN_RC:", rr.returncode)
print(rr.stdout)
print("FULL_STDERR:\n", rr.stderr)
sys.exit(rr.returncode)
