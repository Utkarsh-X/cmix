#!/usr/bin/env python3
"""
TASK013D Step 2 — Inspect exact WRT+IP+g_b2i token sequences for raw XML tags
(<page>, </page>, <title>, </title>) and normalization cases on synthetic_3page.xml and enwik8_100kb.dat.
"""
import os
import subprocess

SRC_ROOT = "/root/cmix-neif-2.0-src"
DICT_PATH = "/root/cmix-neif-2.0-neural-stage3-alpha05-ppmd64/dictionary/english.dic"
WORK = "/tmp/task013d_work"
os.makedirs(WORK, exist_ok=True)

cpp_code = r'''
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <string>
#include <vector>

#include "meld.h"
#include "preprocess/preprocessor.h"
#include "metablock_form.h"
#include "ip_pack.h"
#include "text_start_pack.h"
#include "tf1/tf1_z3.h"

void Predictor::Pretrain(int) {}

namespace transformer {
  int g_b2i[256];
  int g_i2b[208];
  const unsigned char* SeparatorIndices() {
    static const unsigned char kSep[8] = { 0x0b, 0x0b, 0x28, 0x1a, 0xaf, 0x68, 0x2a, 0x08 };
    return kSep;
  }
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

int main(int argc, char** argv) {
  if (argc < 4) return 1;
  const char* inp = argv[1];
  const char* dictp = argv[2];
  const char* out_tok_dump = argv[3];

  std::string tmp = "/tmp/task013d_work/tmp_pre.dat";
  FILE* dict = fopen(dictp, "rb");
  FILE* in = fopen(inp, "rb");
  FILE* out = fopen(tmp.c_str(), "wb");
  assert(dict && in && out);
  fseek(in, 0, SEEK_END);
  unsigned long long n = ftell(in);
  fseek(in, 0, SEEK_SET);
  preprocessor::Encode(in, out, n, dict);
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

  FILE* df = fopen(out_tok_dump, "wb");
  for (long long i = 0; i < len; ++i) {
    unsigned char tok = (unsigned char)transformer::g_b2i[raw[i]];
    fwrite(&tok, 1, 1, df);
  }
  fclose(df);

  // Print token sequences around first 4 occurrences of 0x28 ('<')
  // Wait: print exact tokens for first 250 tokens, and around every kSep match
  printf("FILE=%s raw_bytes=%llu stream_tokens=%lld\n", inp, n, len);
  const unsigned char* kSep = transformer::SeparatorIndices();
  int seps = 0;
  for (long long i = 0; i < len && seps < 4; ++i) {
    if (i >= 7) {
      bool m = true;
      for (int k = 0; k < 8; ++k) {
        if ((unsigned char)transformer::g_b2i[raw[i - 7 + k]] != kSep[k]) { m = false; break; }
      }
      if (m) {
        printf("SEP #%d at pos=%lld (start=%lld):\n  pre8 :", seps, i, i - 7);
        for (int k = 0; k < 8; ++k) printf(" %02x(%02x)", (unsigned)transformer::g_b2i[raw[i - 7 + k]], (unsigned)raw[i - 7 + k]);
        printf("\n  post36:");
        for (long long j = i + 1; j < len && j <= i + 36; ++j) {
          printf(" %02x", (unsigned)transformer::g_b2i[raw[j]]);
        }
        printf("\n");
        ++seps;
      }
    }
  }
  printf("PREAMBLE_FIRST_120_TOKS:\n");
  for (long long i = 0; i < len && i < 120; ++i) {
    printf("%02x%s", (unsigned)transformer::g_b2i[raw[i]], ((i + 1) % 24 == 0) ? "\n" : " ");
  }
  printf("\n");
  return 0;
}
'''

with open(f"{WORK}/inspect_tokens.cpp", "w") as f:
    f.write(cpp_code)

r = subprocess.run([
    "clang++-18", "-O2", "-std=c++17", "-march=x86-64-v3",
    f"-I{SRC_ROOT}/src", f"-I{SRC_ROOT}/src/tf1",
    f"{WORK}/inspect_tokens.cpp",
    f"{SRC_ROOT}/src/preprocess/preprocessor.cpp",
    f"{SRC_ROOT}/src/preprocess/dictionary.cpp",
    "-o", f"{WORK}/inspect_tokens"
], capture_output=True, text=True)
if r.returncode != 0:
    print("COMPILE ERR:", r.stderr)
    raise SystemExit(1)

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
with open(f"{WORK}/synthetic_3page.xml", "wb") as f:
    f.write(SYNTH_XML.encode("utf-8"))

for label, path in [("SYNTH", f"{WORK}/synthetic_3page.xml"), ("ENWIK8_100KB", "/root/benchmark/enwik8_100kb.dat")]:
    rr = subprocess.run([f"{WORK}/inspect_tokens", path, DICT_PATH, f"{WORK}/{label}.toks"], capture_output=True, text=True)
    print("===", label, "===")
    print(rr.stdout)
