#!/usr/bin/env python3
"""
TASK013D — Isolated Raw-XML Title Extraction Prototype & Tests A-E (ASan + UBSan).
Runs strictly in /tmp/task013d_work without modifying /root/cmix-neif-2.0-src or the repo.
"""
import hashlib
import os
import subprocess
import sys

SRC_ROOT = "/root/cmix-neif-2.0-src"
DICT_PATH = "/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64/dictionary/english.dic"
WORK = "/tmp/task013d_work"
os.makedirs(WORK, exist_ok=True)

# 1. Build isolated tf1_z3_rawxml_overlay.h / .cpp from upstream tf1_z3.{h,cpp}
with open(f"{SRC_ROOT}/src/tf1/tf1_z3.h", "r") as f:
    orig_h = f.read()

mod_h = orig_h.replace(
    "  std::vector<uint32_t> s_zi_;",
    "  std::vector<uint32_t> s_zi_;\n"
    "  std::vector<uint32_t> s_titel_ab_;    // start offset of extracted title per page\n"
    "  long long s_lauf_titel_ab_ = 0;\n"
    "  int xml_state_ = 0;                   // 0=Outside, 1=AwaitTitleOpen, 2=InTitle, 3=TitleDone\n"
    "  int xml_wait_ = 0;"
)
with open(f"{WORK}/tf1_z3_rawxml_overlay.h", "w") as f:
    f.write(mod_h)

with open(f"{SRC_ROOT}/src/tf1/tf1_z3.cpp", "r") as f:
    orig_cpp = f.read()

mod_cpp = orig_cpp.replace('#include "tf1_z3.h"', '#include "tf1_z3_rawxml_overlay.h"')

# Replace Observe() with bounded causal raw-XML title-extraction state machine
old_observe = """void CoderZ3::Observe(unsigned char token, bool piece_end) {
  Append(token);
  for (int i = 0; i + 1 < (int)sizeof(tail_); ++i) tail_[i] = tail_[i + 1];
  tail_[sizeof(tail_) - 1] = token;
  if (s_lauf_tl_ < 0) {
    const int kq = TitleEndLen();
    const long long lq = pos_ - s_lauf_ab_;
    if (lq >= kq && memcmp(tail_ + sizeof(tail_) - kq, TitleEnd(), (size_t)kq) == 0) {
      s_lauf_tl_ = (lq - kq <= kMaxTitleTokens) ? (int)(lq - kq) : 0;
    } else if (lq > kMaxTitleTokens + kq) {
      s_lauf_tl_ = 0;
    }
    // the census suffix of this page (set by the census automaton at the page
    // anchor, as for the title of the link context itself)
    if (s_lauf_tl_ > 0) s_lauf_zi_ = census_title::zusatz_i;
  }

  // Index the anchor as soon as the five tokens behind it are there (the key
  // and the fifth token), one token later than the key alone needs.  This
  // hides nothing from a lookup: the anchor it could hide stands four tokens
  // before the title end, i.e. in the title or in the separator in front of
  // it, and neither holds '['.
  // Anchors no title can follow stay out (OhneTitel above).
  const int back = kIndexKeyTokens + 2;                 // anchor + 5 tokens
  if (pos_ >= back) {
    const unsigned char* t = tail_ + sizeof(tail_) - back;
    if (t[0] == kLinkOpen) {
      const int ohne = OhneTitel(t + 1);
      if (!ohne) {
        index_.Add(KeyHash(t + 1, kIndexKeyTokens), pos_ - back, t[kIndexKeyTokens + 1]);
      } else {
      }
    }
  }

  if (piece_end) {                     // the next position is the title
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
  if (len_here > kMaxTitleTokens + k) in_title_ = false;   // no title
}"""

new_observe = """static const unsigned char kXmlPageOpen[5]  = { 0x28, 0xaf, 0x68, 0x2a, 0x08 }; // <page>\\n
static const unsigned char kXmlTitleOpen[4] = { 0x28, 0xaf, 0x6b, 0x2a };       // <title>
static const unsigned char kXmlTitleClose[5]= { 0x28, 0x1a, 0xaf, 0x6b, 0x2a }; // </title>

void CoderZ3::Observe(unsigned char token, bool piece_end) {
  Append(token);
  for (int i = 0; i + 1 < (int)sizeof(tail_); ++i) tail_[i] = tail_[i + 1];
  tail_[sizeof(tail_) - 1] = token;

  // Index the anchor as soon as the five tokens behind it are there.
  const int back = kIndexKeyTokens + 2;                 // anchor + 5 tokens
  if (pos_ >= back) {
    const unsigned char* t = tail_ + sizeof(tail_) - back;
    if (t[0] == kLinkOpen) {
      const int ohne = OhneTitel(t + 1);
      if (!ohne) {
        index_.Add(KeyHash(t + 1, kIndexKeyTokens), pos_ - back, t[kIndexKeyTokens + 1]);
      }
    }
  }

  if (piece_end) {
    xml_state_ = 1; // kAwaitTitleOpen
    xml_wait_ = 0;
    in_title_ = false;
    return;
  }

  if (xml_state_ == 0) { // kOutside: detect first <page>\\n in stream (no preceding </page>\\n)
    if (pos_ >= 5 && memcmp(tail_ + sizeof(tail_) - 5, kXmlPageOpen, 5) == 0) {
      xml_state_ = 1; // kAwaitTitleOpen
      xml_wait_ = 0;
    }
    return;
  }

  if (xml_state_ == 1) { // kAwaitTitleOpen
    ++xml_wait_;
    if (pos_ >= 4 && memcmp(tail_ + sizeof(tail_) - 4, kXmlTitleOpen, 4) == 0) {
      xml_state_ = 2; // kInTitle
      in_title_ = true;
      article_start_ = pos_;
      s_lauf_titel_ab_ = pos_;
      return;
    }
    if (xml_wait_ > 64) { // malformed page without <title>
      xml_state_ = 0;
      s_lauf_tl_ = 0;
    }
    return;
  }

  if (xml_state_ == 2) { // kInTitle
    const long long len_here = pos_ - article_start_;
    if (len_here >= 5 && memcmp(tail_ + sizeof(tail_) - 5, kXmlTitleClose, 5) == 0) {
      const int title_len = (int)(len_here - 5);
      xml_state_ = 3; // kTitleDone
      in_title_ = false;
      s_lauf_tl_ = (title_len > 0 && title_len <= kMaxTitleTokens) ? title_len : 0;
      if (s_lauf_tl_ > 0) s_lauf_zi_ = census_title::zusatz_i;
      const int voll = title_len + (int)census_title::zusatz.size();
      if (voll >= kMinTitleTokens && voll <= kMaxTitleTokens) {
        BuildPrefixNow(title_len);
      }
      return;
    }
    // Fail safely on malformed/unclosed title or > kMaxTitleTokens
    if (len_here > kMaxTitleTokens + 5 || token == 0x08) {
      xml_state_ = 3; // kTitleDone
      in_title_ = false;
      s_lauf_tl_ = 0;
    }
    return;
  }
}"""

assert old_observe in mod_cpp, "old_observe not found!"
mod_cpp = mod_cpp.replace(old_observe, new_observe)

# Update PageEnd to store s_titel_ab_ and reset s_lauf_titel_ab_
mod_cpp = mod_cpp.replace(
    "  s_zi_.push_back((uint32_t)(int32_t)(tl ? s_lauf_zi_ : -1));\n  s_lauf_zi_ = -1;",
    "  s_zi_.push_back((uint32_t)(int32_t)(tl ? s_lauf_zi_ : -1));\n"
    "  s_titel_ab_.push_back((uint32_t)s_lauf_titel_ab_);\n"
    "  s_lauf_zi_ = -1;\n"
    "  s_lauf_titel_ab_ = pos_;"
)

# Update QuelleTitel to read from s_titel_ab_[s]
mod_cpp = mod_cpp.replace(
    "  ReadRange((long long)s_ab_[(size_t)s], (long long)s_ab_[(size_t)s] + tl,\n            prefix_.data() + at);",
    "  ReadRange((long long)s_titel_ab_[(size_t)s], (long long)s_titel_ab_[(size_t)s] + tl,\n            prefix_.data() + at);"
)

# Retain TASK013C safe Quelle() == -1 + caller guards
mod_cpp = mod_cpp.replace(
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
mod_cpp = mod_cpp.replace(
    "for (int k = 0; k < n_taken; ++k) q_seite_[(size_t)k] = Quelle(taken_a[k]);",
    "for (int k = 0; k < n_taken; ++k) { q_seite_[(size_t)k] = Quelle(taken_a[k]); if (q_seite_[(size_t)k] < 0) return; }"
)
mod_cpp = mod_cpp.replace(
    "const long long s = Quelle(a[k]);\n    *chunk_tok += (unsigned long long)(b[k] - a[k]);",
    "const long long s = Quelle(a[k]);\n    if (s < 0) continue;\n    *chunk_tok += (unsigned long long)(b[k] - a[k]);"
)
mod_cpp = mod_cpp.replace(
    "if (s == 0) {                                  // the head of the stream, no page\n      continue;\n    }",
    "if (s <= 0) {\n      continue;\n    }"
)

with open(f"{WORK}/tf1_z3_rawxml_overlay.cpp", "w") as f:
    f.write(mod_cpp)

print("OVERLAY_H_SHA256:", hashlib.sha256(mod_h.encode()).hexdigest())
print("OVERLAY_CPP_SHA256:", hashlib.sha256(mod_cpp.encode()).hexdigest())

# 2. Write comprehensive C++ test suite (Tests A, B, C, D, E)
test_cpp = r'''
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>
#include <string>
#include <vector>

#include "meld.h"
#include "preprocess/preprocessor.h"
#include "metablock_form.h"
#include "ip_pack.h"
#include "text_start_pack.h"
#include "census_title.h"

#define private public
#include "tf1_z3_rawxml_overlay.h"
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
        if (InSet(i)) { g_i2b[k] = i; g_b2i[i] = k++; }
        else g_b2i[i] = k;
      }
    }
  } g_init;
}

static std::vector<unsigned char> PreprocessToTokens(const std::string& xml, const char* dict_path) {
  std::string inp = "/tmp/task013d_work/tmp_in.xml";
  std::string tmp = "/tmp/task013d_work/tmp_pre.dat";
  FILE* fin = fopen(inp.c_str(), "wb");
  fwrite(xml.data(), 1, xml.size(), fin);
  fclose(fin);

  FILE* dict = fopen(dict_path, "rb");
  FILE* in = fopen(inp.c_str(), "rb");
  FILE* out = fopen(tmp.c_str(), "wb");
  assert(dict && in && out);
  preprocessor::Encode(in, out, xml.size(), dict);
  fclose(in); fclose(out); fclose(dict);
  assert(metablock_form::Pack(tmp));
  assert(ip_pack::Pack(tmp));
  assert(text_start::Pack(tmp, false, false));

  FILE* f = fopen(tmp.c_str(), "rb");
  fseek(f, 0, SEEK_END);
  long long len = ftell(f);
  fseek(f, 0, SEEK_SET);
  std::vector<unsigned char> raw(len);
  assert(fread(raw.data(), 1, len, f) == (size_t)len);
  fclose(f);

  std::vector<unsigned char> toks(len);
  for (long long i = 0; i < len; ++i) toks[i] = (unsigned char)transformer::g_b2i[raw[i]];
  return toks;
}

static std::string DecodeTokens(const unsigned char* toks, int n) {
  std::string out;
  for (int i = 0; i < n; ++i) {
    unsigned char t = toks[i];
    if (t < 208) {
      int b = transformer::g_i2b[t];
      if (b == 0x08) out += "\\n";
      else if (b == 0x4A) out += ":";
      else if (b >= 32 && b < 127) out += (char)b;
      else { char buf[8]; snprintf(buf, sizeof(buf), "<%02x>", b); out += buf; }
    } else {
      char buf[16]; snprintf(buf, sizeof(buf), "<SENT_%d>", (int)t); out += buf;
    }
  }
  return out;
}

struct RunSummary {
  int seps = 0;
  int hits = 0;
  std::vector<long long> hit_pos;
  std::vector<int> hit_len;
  std::vector<std::string> hit_dec;
  std::vector<uint32_t> page_starts;
  std::vector<uint32_t> title_starts;
  std::vector<int> title_lens;
};

static RunSummary RunXml(const std::string& xml, const char* dict_path, const char* label) {
  auto toks = PreprocessToTokens(xml, dict_path);
  tf_z3::Params zp;
  tf_z3::CoderZ3 z3(zp);
  unsigned char win[8];
  memset(win, 0xFF, sizeof(win));

  RunSummary rs;
  for (size_t i = 0; i < toks.size(); ++i) {
    unsigned char tok = toks[i];
    memmove(win, win + 1, 7);
    win[7] = tok;
    bool at_sep = (memcmp(win, kSep, 8) == 0);
    z3.Observe(tok, at_sep);
    if (at_sep) {
      z3.PageEnd(false);
      ++rs.seps;
    }
    const unsigned char* ptoks = nullptr;
    int pn = 0;
    if (z3.TakePrefix(&ptoks, &pn)) {
      ++rs.hits;
      rs.hit_pos.push_back((long long)i);
      rs.hit_len.push_back(pn);
      rs.hit_dec.push_back(DecodeTokens(ptoks, pn));
      assert(ptoks[pn - 1] == (unsigned char)(208 + tf_z3::kEndeKlasse));
    }
  }
  for (size_t p = 0; p < z3.s_ab_.size(); ++p) {
    rs.page_starts.push_back(z3.s_ab_[p]);
    rs.title_starts.push_back(z3.s_titel_ab_[p]);
    rs.title_lens.push_back((int)(z3.s_tl_[p] & 0x7f));
  }
  printf("[%s] tokens=%zu seps=%d hits=%d pages=%zu\n", label, toks.size(), rs.seps, rs.hits, rs.page_starts.size());
  for (size_t p = 0; p < rs.page_starts.size(); ++p) {
    printf("  page[%zu]: start=%u title_start=%u tl=%d\n", p, rs.page_starts[p], rs.title_starts[p], rs.title_lens[p]);
  }
  for (int h = 0; h < rs.hits; ++h) {
    printf("  hit[%d] at pos=%lld len=%d dec=%s\n", h, rs.hit_pos[h], rs.hit_len[h], rs.hit_dec[h].c_str());
  }
  return rs;
}

int main(int argc, char** argv) {
  setvbuf(stdout, NULL, _IONBF, 0);
  assert(argc >= 2);
  const char* dict_path = argv[1];

  // === TEST A: Exact TASK013C synthetic_3page.xml ===
  const std::string synth3 =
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
    "</mediawiki>\n";
  auto rA = RunXml(synth3, dict_path, "TEST_A_SYNTH3");
  assert(rA.seps == 3 && rA.hits == 1);
  assert(rA.hit_dec[0].find("<SENT_213>") != std::string::npos);

  // === TEST B: 5-article multi-page transitions ===
  const std::string synth5 =
    "<mediawiki>\n  <siteinfo><sitename>Wikipedia</sitename></siteinfo>\n"
    "  <page>\n    <title>FillerPageZero</title>\n    <id>1</id>\n    <revision><text>Filler zero [[TargetFour]].</text></revision>\n  </page>\n"
    "  <page>\n    <title>ArticleOne</title>\n    <id>2</id>\n    <revision><text>Article one mentions [[TargetTwo]] and [[TargetFour]].</text></revision>\n  </page>\n"
    "  <page>\n    <title>TargetTwo</title>\n    <id>3</id>\n    <revision><text>Target two body mentions [[TargetThree]].</text></revision>\n  </page>\n"
    "  <page>\n    <title>TargetThree</title>\n    <id>4</id>\n    <revision><text>Target three body.</text></revision>\n  </page>\n"
    "  <page>\n    <title>TargetFour</title>\n    <id>5</id>\n    <revision><text>Target four body.</text></revision>\n  </page>\n"
    "</mediawiki>\n";
  auto rB = RunXml(synth5, dict_path, "TEST_B_5PAGES");
  assert(rB.seps == 5 && rB.hits == 3); // TargetTwo, TargetThree, TargetFour

  // === TEST C: Title edge cases (empty, 1, 2, 3, 64, 65, spaces/underscores, &amp;, non-ASCII, malformed </title>) ===
  // Use dictionary-friendly multi-word 64-token and 65-token titles (avoiding 64x 'z' run that trips WRT binary detector)
  std::string t64 = "long title word alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi omicron pi rho sigma tau";
  // Ensure t64 is 64+ chars -> let's check exact token length! Actually let's use "a b c d ..." with known token count:
  // With spaces, single letters/digits are 1 token each! "a1 b1 c1 ..."
  t64.clear();
  for (int i = 0; i < 32; ++i) { t64 += (i ? " " : ""); t64 += (char)('a' + (i % 26)); } // 32 letters + 31 spaces = 63 chars; add " x" = 65? Wait: 63 tokens -> add "1" = 64 tokens? Wait: 32*2 - 1 = 63! Add " a" -> 65? Add "a" to end -> 64!
  t64 += "z"; // 64 single-token chars (no WRT word merging if separated by spaces, wait: 'z' at end is " az" -> 1 word! Use digits/letters: "a 1 b 2 ...")
  t64.clear();
  for (int i = 0; i < 64; ++i) t64 += (i % 2 == 0) ? (char)('a' + (i / 2) % 26) : (char)('0' + (i / 2) % 10); // 64 alternating letter/digit -> wait, WRT treats alphanumeric as word!
  // Simplest 64-token title in WRT: 64 punctuation/space-separated digits "1,2,3,..." -> 1 digit + 1 comma = 2 tokens each! 32 * 2 = 64 tokens!
  t64.clear();
  for (int i = 0; i < 32; ++i) { t64 += (char)('0' + (i % 10)); t64 += (i + 1 < 32 ? ',' : '!'); } // 63 chars -> wait: 32*2 - 1 + 1 = 64 chars, each 1 token!
  std::string t65 = t64 + ","; // 65 tokens!
  std::string synthC =
    "<mediawiki>\n  <siteinfo><sitename>Wikipedia</sitename></siteinfo>\n"
    "  <page>\n    <title>SeedZero</title>\n    <id>1</id>\n    <revision><text>Zero.</text></revision>\n  </page>\n"
    "  <page>\n    <title>SeedOne</title>\n    <id>2</id>\n    <revision><text>Links [[a]] [[ab]] [[x,y]] [[" + t64 + "]] [[" + t65 + "]] [[AT&amp;T]] [[Space_Under]].</text></revision>\n  </page>\n"
    "  <page>\n    <title></title>\n    <id>3</id>\n    <revision><text>Empty title.</text></revision>\n  </page>\n"
    "  <page>\n    <title>a</title>\n    <id>4</id>\n    <revision><text>1-char.</text></revision>\n  </page>\n"
    "  <page>\n    <title>ab</title>\n    <id>5</id>\n    <revision><text>2-char.</text></revision>\n  </page>\n"
    "  <page>\n    <title>x,y</title>\n    <id>6</id>\n    <revision><text>3-token hit.</text></revision>\n  </page>\n"
    "  <page>\n    <title>" + t64 + "</title>\n    <id>7</id>\n    <revision><text>64-char hit.</text></revision>\n  </page>\n"
    "  <page>\n    <title>" + t65 + "</title>\n    <id>8</id>\n    <revision><text>65-char skip.</text></revision>\n  </page>\n"
    "  <page>\n    <title>AT&amp;T</title>\n    <id>9</id>\n    <revision><text>XML escaped.</text></revision>\n  </page>\n"
    "  <page>\n    <title>Space Under</title>\n    <id>11</id>\n    <revision><text>Space vs underscore.</text></revision>\n  </page>\n"
    "  <page>\n    <title>MalformedNoClose\n    <id>12</id>\n    <revision><text>Malformed.</text></revision>\n  </page>\n"
    "</mediawiki>\n";
  auto rC = RunXml(synthC, dict_path, "TEST_C_EDGE_CASES");
  assert(rC.seps == 11);
  // Expect hits for: abc, t64, AT&amp;T (3 hits; Space_Under vs Space Under does NOT false-match)
  assert(rC.hits == 3);

  // === TEST D: Retrieval correctness (preamble exclusion, self-link exclusion, identical source/target) ===
  const std::string synthD =
    "<mediawiki>\n  <siteinfo><sitename>Wikipedia</sitename></siteinfo>\n"
    "  <!-- [[PreambleOnly]] -->\n"
    "  <page>\n    <title>PageZeroSame</title>\n    <id>1</id>\n    <revision><text>In page zero [[PageZeroOnly]].</text></revision>\n  </page>\n"
    "  <page>\n    <title>SameName</title>\n    <id>2</id>\n    <revision><text>Earlier SameName links [[SameName]] and [[CurrOnly]].</text></revision>\n  </page>\n"
    "  <page>\n    <title>SameName</title>\n    <id>3</id>\n    <revision><text>Second SameName.</text></revision>\n  </page>\n"
    "  <page>\n    <title>PreambleOnly</title>\n    <id>4</id>\n    <revision><text>Should not hit preamble.</text></revision>\n  </page>\n"
    "  <page>\n    <title>PageZeroOnly</title>\n    <id>5</id>\n    <revision><text>Should not hit s==0.</text></revision>\n  </page>\n"
    "  <page>\n    <title>CurrOnly</title>\n    <id>6</id>\n    <revision><text>Hits Page 2.</text></revision>\n  </page>\n"
    "</mediawiki>\n";
  auto rD = RunXml(synthD, dict_path, "TEST_D_RETRIEVAL");
  assert(rD.seps == 6 && rD.hits == 2); // Second SameName (from first SameName), CurrOnly (from first SameName)

  // === TEST E: Boundary & Quelle() == -1 tests ===
  tf_z3::Params zp;
  tf_z3::CoderZ3 u(zp);
  assert(u.Quelle(0) == -1);
  assert(u.Quelle(-1) == -1);
  assert(u.Quelle(100) == -1);

  struct rusage ru;
  getrusage(RUSAGE_SELF, &ru);
  printf("ALL_TASK013D_TESTS_PASSED maxrss_kib=%ld\n", ru.ru_maxrss);
  return 0;
}
'''

with open(f"{WORK}/task013d_test.cpp", "w") as f:
    f.write(test_cpp)

bin_path = f"{WORK}/task013d_test_asan"
cr = subprocess.run([
    "clang++-18", "-O1", "-g", "-std=c++17", "-march=x86-64-v3",
    "-fsanitize=address,undefined", "-fno-omit-frame-pointer",
    f"-I{WORK}", f"-I{SRC_ROOT}/src", f"-I{SRC_ROOT}/src/tf1",
    f"{WORK}/task013d_test.cpp",
    f"{SRC_ROOT}/src/preprocess/preprocessor.cpp",
    f"{SRC_ROOT}/src/preprocess/dictionary.cpp",
    f"{WORK}/tf1_z3_rawxml_overlay.cpp",
    "-o", bin_path
], capture_output=True, text=True)
print("COMPILE_RC:", cr.returncode)
if cr.returncode != 0:
    print(cr.stderr)
    sys.exit(1)

rr = subprocess.run(["/usr/bin/time", "-v", bin_path, DICT_PATH], capture_output=True, text=True)
print("RUN_RC:", rr.returncode)
print(rr.stdout)
for line in rr.stderr.splitlines():
    if any(k in line for k in ["Elapsed", "Maximum resident", "Swaps", "Assertion", "Sanitizer", "runtime error"]):
        print("STDERR:", line)
sys.exit(rr.returncode)
