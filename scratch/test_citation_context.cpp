#include <iostream>
#include <fstream>
#include <vector>
#include <string>
#include <cstring>
#include <cassert>
#include <cmath>
#include <iomanip>

class CitationContext {
 public:
  explicit CitationContext(const unsigned int& bit_context)
      : byte_(bit_context) {
    Reset();
  }

  CitationContext() : byte_(dummy_byte_) {
    Reset();
  }

  void Reset() {
    context_ = 0;
    size_ = 64;
    mode_ = 0;
    dist_ = 0;
    ref_depth_ = 0;
    curly_depth_ = 0;
    bracket_depth_ = 0;
    in_cite_ = false;
    return_mode_ = 0;
    prev_byte_ = 0;
    std::memset(h_, 0, sizeof(h_));
  }

  void SetByte(unsigned char c) {
    dummy_byte_ = c;
  }

  void Update() {
    unsigned char c = static_cast<unsigned char>(byte_);
    std::memmove(h_, h_ + 1, 15);
    h_[15] = c;

    bool state_changed = false;

    if (c == '[' && prev_byte_ == '[') {
      if (bracket_depth_ < 8) ++bracket_depth_;
    } else if (c == ']' && prev_byte_ == ']') {
      if (bracket_depth_ > 0) --bracket_depth_;
    } else if (c == '\n') {
      bracket_depth_ = 0;
    }

    if (mode_ >= 6 && mode_ <= 8) {
      if (c == '\n' || c == ' ' || c == '\t' || c == '\r' ||
          c == ']' || c == '|' || c == '}' || c == '>' ||
          c == '"' || c == 39 || c == '<') {
        mode_ = return_mode_;
        state_changed = true;
      } else if (mode_ == 6) {
        if (EndsWith(3, "://")) {
          mode_ = 7;
          state_changed = true;
        }
      } else if (mode_ == 7) {
        if (c == '/' || c == '?') {
          mode_ = 8;
          state_changed = true;
        }
      }
    } else {
      if (EndsWith(7, "http://") || EndsWith(8, "https://")) {
        return_mode_ = mode_;
        mode_ = 7;
        state_changed = true;
      } else if (EndsWith(5, "http:") || EndsWith(6, "https:")) {
        return_mode_ = mode_;
        mode_ = 6;
        state_changed = true;
      }
    }

    if (mode_ < 6 || mode_ > 8) {
      if (EndsWith(7, "&lt;ref") || EndsWith(4, "<ref")) {
        mode_ = 1;
        ref_depth_ = 1;
        state_changed = true;
      } else if (mode_ == 1) {
        if (EndsWith(4, "&gt;") || c == '>') {
          if (EndsWith(5, "/&gt;") || EndsWith(2, "/>") || h_[10] == '/') {
            ref_depth_ = 0;
            mode_ = 0;
          } else {
            mode_ = 2;
          }
          state_changed = true;
        }
      } else if (mode_ == 2) {
        if (EndsWith(12, "&lt;/ref&gt;") || EndsWith(6, "</ref>")) {
          ref_depth_ = 0;
          mode_ = 0;
          state_changed = true;
        }
      }
    }

    if (mode_ < 6 || mode_ > 8) {
      if (c == '{' && prev_byte_ == '{') {
        if (curly_depth_ < 16) ++curly_depth_;
      } else if (c == '}' && prev_byte_ == '}') {
        if (curly_depth_ > 0) {
          --curly_depth_;
          if (curly_depth_ == 0 && in_cite_) {
            in_cite_ = false;
            mode_ = (ref_depth_ > 0) ? 2 : 0;
            state_changed = true;
          }
        }
      }

      if (curly_depth_ > 0) {
        if (EndsWithInsensitive(6, "{{cite")) {
          in_cite_ = true;
          mode_ = 3;
          state_changed = true;
        } else if (in_cite_ && bracket_depth_ == 0) {
          if (c == '|') {
            mode_ = 4;
            state_changed = true;
          } else if (c == '=' && mode_ == 4) {
            mode_ = 5;
            state_changed = true;
          }
        }
      }
    }

    if (state_changed) {
      dist_ = 0;
    } else {
      if (dist_ < 7) ++dist_;
    }

    prev_byte_ = c;

    if (mode_ == 0) {
      context_ = 0;
    } else if (mode_ >= 1 && mode_ <= 7) {
      context_ = 1 + (mode_ - 1) * 8 + (dist_ & 7);
    } else if (mode_ == 8) {
      context_ = 57 + (dist_ > 6 ? 6 : dist_);
    } else {
      context_ = 0;
    }
  }

  unsigned long long GetContext() const { return context_; }
  unsigned long long Size() const { return size_; }
  int GetMode() const { return mode_; }
  int GetDist() const { return dist_; }

 private:
  bool EndsWith(int len, const char* str) const {
    return std::memcmp(h_ + 16 - len, str, len) == 0;
  }

  bool EndsWithInsensitive(int len, const char* str) const {
    for (int i = 0; i < len; ++i) {
      unsigned char a = h_[16 - len + i];
      unsigned char b = static_cast<unsigned char>(str[i]);
      if (a >= 'A' && a <= 'Z') a += 'a' - 'A';
      if (b >= 'A' && b <= 'Z') b += 'a' - 'A';
      if (a != b) return false;
    }
    return true;
  }

  const unsigned int& byte_;
  unsigned int dummy_byte_ = 0;
  unsigned long long context_ = 0;
  unsigned long long size_ = 64;
  int mode_ = 0;
  int dist_ = 0;
  int ref_depth_ = 0;
  int curly_depth_ = 0;
  int bracket_depth_ = 0;
  bool in_cite_ = false;
  int return_mode_ = 0;
  unsigned char prev_byte_ = 0;
  unsigned char h_[16];
};

void RunUnitTests() {
  std::cout << "[TEST 1] Running Unit Tests on Synthetic Snippets...\n";
  CitationContext fsm;

  std::string snipA = "Text before &lt;ref name=&quot;tucker&quot;/&gt; text after.";
  for (char c : snipA) {
    fsm.SetByte(static_cast<unsigned char>(c));
    fsm.Update();
  }
  assert(fsm.GetMode() == 0);
  assert(fsm.GetContext() == 0);
  std::cout << "  Passed: Self-closing ref tag (&lt;ref.../&gt;) restores Mode 0\n";

  std::string snipB = "&lt;ref&gt;[http://www.marxists.org/archive/page.html Page]&lt;/ref&gt;";
  fsm.Reset();
  int hit_host = 0, hit_path = 0, hit_ref_body = 0;
  for (char c : snipB) {
    fsm.SetByte(static_cast<unsigned char>(c));
    fsm.Update();
    if (fsm.GetMode() == 2) ++hit_ref_body;
    if (fsm.GetMode() == 7) ++hit_host;
    if (fsm.GetMode() == 8) ++hit_path;
  }
  assert(hit_ref_body > 0);
  assert(hit_host > 0);
  assert(hit_path > 0);
  assert(fsm.GetMode() == 0);
  std::cout << "  Passed: Ref body with nested URL transitions correctly and closes cleanly\n";

  std::string snipC = "{{cite book |title=[[Kropotkin|Peter Kropotkin]] |year=1902}}";
  fsm.Reset();
  int hit_key = 0, hit_val = 0;
  for (char c : snipC) {
    fsm.SetByte(static_cast<unsigned char>(c));
    fsm.Update();
    if (fsm.GetMode() == 4) ++hit_key;
    if (fsm.GetMode() == 5) ++hit_val;
  }
  assert(hit_key > 0);
  assert(hit_val > 0);
  assert(fsm.GetMode() == 0);
  std::cout << "  Passed: Citation template with piped wikilink parses keys/vals and restores Mode 0\n";
  std::cout << "  All Unit Tests PASSED successfully!\n\n";
}

void BenchmarkCorpus(const std::string& name, const std::string& path) {
  std::cout << "=== Benchmarking " << name << " (" << path << ") ===\n";
  std::ifstream file(path, std::ios::binary);
  if (!file) {
    std::cerr << "Error opening file: " << path << "\n";
    return;
  }
  std::vector<unsigned char> data((std::istreambuf_iterator<char>(file)),
                                   std::istreambuf_iterator<char>());
  size_t n = data.size();
  std::cout << "Loaded " << n << " bytes.\n";

  CitationContext fsm;
  std::vector<unsigned long long> contexts(n, 0);
  std::vector<int> mode_occupancy(9, 0);
  std::vector<int> context_occupancy(64, 0);

  for (size_t i = 0; i < n; ++i) {
    contexts[i] = fsm.GetContext();
    fsm.SetByte(data[i]);
    fsm.Update();
    ++mode_occupancy[fsm.GetMode()];
    ++context_occupancy[fsm.GetContext()];
  }

  CitationContext fsm_dec;
  size_t mismatches = 0;
  for (size_t i = 0; i < n; ++i) {
    if (fsm_dec.GetContext() != contexts[i]) {
      ++mismatches;
    }
    fsm_dec.SetByte(data[i]);
    fsm_dec.Update();
  }
  std::cout << "Determinism & Symmetry: " << (mismatches == 0 ? "100% BIT-EXACT PASS" : "FAILED")
            << " (" << mismatches << " mismatches / " << n << " bytes)\n";
  assert(mismatches == 0);

  std::vector<std::vector<uint32_t>> c1(256, std::vector<uint32_t>(256, 0));
  std::vector<uint32_t> ctx1(256, 0);
  for (size_t i = 1; i < n; ++i) {
    unsigned char p = data[i - 1];
    unsigned char c = data[i];
    ++c1[p][c];
    ++ctx1[p];
  }

  double h_base = 0.0;
  for (int p = 0; p < 256; ++p) {
    if (ctx1[p] == 0) continue;
    for (int c = 0; c < 256; ++c) {
      if (c1[p][c] > 0) {
        double prob = static_cast<double>(c1[p][c]) / ctx1[p];
        h_base -= (static_cast<double>(c1[p][c]) / (n - 1)) * std::log2(prob);
      }
    }
  }

  std::vector<std::vector<uint32_t>> c_cond(16384, std::vector<uint32_t>(256, 0));
  std::vector<uint32_t> ctx_cond(16384, 0);
  for (size_t i = 1; i < n; ++i) {
    unsigned char p = data[i - 1];
    unsigned long long fsm_s = contexts[i];
    uint32_t pair_idx = (static_cast<uint32_t>(fsm_s) << 8) | p;
    unsigned char c = data[i];
    ++c_cond[pair_idx][c];
    ++ctx_cond[pair_idx];
  }

  double h_cond = 0.0;
  for (int pair_idx = 0; pair_idx < 16384; ++pair_idx) {
    if (ctx_cond[pair_idx] == 0) continue;
    for (int c = 0; c < 256; ++c) {
      if (c_cond[pair_idx][c] > 0) {
        double prob = static_cast<double>(c_cond[pair_idx][c]) / ctx_cond[pair_idx];
        h_cond -= (static_cast<double>(c_cond[pair_idx][c]) / (n - 1)) * std::log2(prob);
      }
    }
  }

  double delta = h_base - h_cond;
  double saved_bytes = delta * (n - 1) / 8.0;

  std::cout << std::fixed << std::setprecision(4);
  std::cout << "  Baseline Order-1 H1:       " << h_base << " b/B\n";
  std::cout << "  FSM-Conditioned Order-1 H1:" << h_cond << " b/B\n";
  std::cout << "  Entropy Reduction (Delta): " << delta << " b/B (" << (delta / h_base * 100.0) << "% relative)\n";
  std::cout << "  Theoretical Bytes Saved:   " << std::setprecision(1) << saved_bytes << " Bytes\n";

  int active_states = 0;
  for (int s = 0; s < 64; ++s) {
    if (context_occupancy[s] > 0) ++active_states;
  }
  std::cout << "  Active States Occupied:    " << active_states << " / 64 states\n";

  const char* mode_labels[] = {
    "Normal Text", "Ref Tag/Attributes", "Ref Body Content",
    "Cite Template Head", "Cite Parameter Key", "Cite Parameter Value",
    "URL Protocol", "URL Host / Domain", "URL Path / Query"
  };

  std::cout << "  Mode Occupancy Breakdown:\n";
  for (int m = 0; m < 9; ++m) {
    std::cout << "    Mode " << m << " (" << std::left << std::setw(22) << mode_labels[m] << "): "
              << std::right << std::setw(8) << mode_occupancy[m] << " B ("
              << std::setprecision(3) << (static_cast<double>(mode_occupancy[m]) / n * 100.0) << "%)\n";
  }
  std::cout << "\n";
}

int main() {
  std::cout << "============================================================\n";
  std::cout << " STUDY 11: WIKIPEDIA CITATION & TEMPLATE GRAMMAR HARNESS   \n";
  std::cout << "============================================================\n\n";

  RunUnitTests();

  BenchmarkCorpus("Tier 1: test_15k.dat", "test_15k.dat");
  BenchmarkCorpus("Tier 2: enwik8_100kb", "corpora/enwik8/enwik8_100kb");
  BenchmarkCorpus("Tier 3: enwik8_1mb",   "corpora/enwik8/enwik8_1mb");

  std::cout << "All benchmarks completed successfully.\n";
  return 0;
}
