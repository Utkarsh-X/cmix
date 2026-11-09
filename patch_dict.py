with open('research/cmix/src/preprocess/dictionary.cpp', 'r', encoding='utf-8') as f:
    text = f.read()

target1 = """const unsigned char kQuote = 0x08;
const char* kQuoteStr = "&quot;";

void EncodeByte(unsigned char c, FILE* output) {
  if (c == kEndUpper || c == kEscape || c == kUppercase ||
      c == kCapitalized || c == kQuote || c >= 0x80) {
    putc(kEscape, output);
  }
  putc(c, output);
}"""

repl1 = """const unsigned char kQuote = 0x08;
const char* kQuoteStr = "&quot;";
const unsigned char kAmp = 0x01;
const char* kAmpStr = "&amp;";
const unsigned char kLt = 0x02;
const char* kLtStr = "&lt;";
const unsigned char kGt = 0x03;
const char* kGtStr = "&gt;";

void EncodeByte(unsigned char c, FILE* output) {
  if (c == kEndUpper || c == kEscape || c == kUppercase ||
      c == kCapitalized || c == kQuote || c == kAmp || c == kLt || c == kGt || c >= 0x80) {
    putc(kEscape, output);
  }
  putc(c, output);
}"""

assert target1 in text, 'target1 not found'
text = text.replace(target1, repl1)

target2 = """void Dictionary::Encode(FILE* input, int len, FILE* output) {
  std::string word;
  int num_upper = 0, num_lower = 0, quote_state = 0;
  for (int pos = 0; pos < len; ++pos) {
    unsigned char c = getc(input);
    if (c == kQuoteStr[quote_state]) {
      ++quote_state;
      if (quote_state == 6) {
        putc(kQuote, output);
        num_upper = 0;
        num_lower = 0;
        word.clear();
        continue;
      }
    } else {
      quote_state = 0;
    }
    bool advance = false;
    if (word.size() > longest_word_) {
      advance = true;
    } else if (c >= 'a' && c <= 'z') {
      if (num_upper > 1) {
        advance = true;
      } else {
        ++num_lower;
        word += c;
      }
    } else if (c >= 'A' && c <= 'Z') {
      if (num_lower > 0) {
        advance = true;
      } else {
        ++num_upper;
        word += (c - 'A' + 'a');
      }
    } else {
      advance = true;
    }
    if (pos == len - 1 && !advance) {
      EncodeWord(word, num_upper, false, output);
    }
    if (advance) {
      if (word.empty()) {
        EncodeByte(c, output);
      } else {
        bool next_lower = (c >= 'a' && c <= 'z');
        EncodeWord(word, num_upper, next_lower, output);
        num_lower = 0;
        num_upper = 0;
        word.clear();
        if (next_lower) {
          ++num_lower;
          word += c;
        } else if (c >= 'A' && c <= 'Z') {
          ++num_upper;
          word += (c - 'A' + 'a');
        } else {
          EncodeByte(c, output);
        }
        if (pos == len - 1 && !word.empty()) {
          EncodeWord(word, num_upper, false, output);
        }
      }
    }
  }
}"""

repl2 = """void Dictionary::Encode(FILE* input, int len, FILE* output) {
  std::string word;
  int num_upper = 0, num_lower = 0;
  bool after_amp = false;
  for (int pos = 0; pos < len; ++pos) {
    unsigned char c = getc(input);
    if (c == ';' && after_amp && num_upper == 0) {
      if (word == "quot") {
        putc(kQuote, output);
        num_lower = 0;
        word.clear();
        after_amp = false;
        continue;
      } else if (word == "amp") {
        putc(kAmp, output);
        num_lower = 0;
        word.clear();
        after_amp = false;
        continue;
      } else if (word == "lt") {
        putc(kLt, output);
        num_lower = 0;
        word.clear();
        after_amp = false;
        continue;
      } else if (word == "gt") {
        putc(kGt, output);
        num_lower = 0;
        word.clear();
        after_amp = false;
        continue;
      }
    }
    bool advance = false;
    if (word.size() > longest_word_) {
      advance = true;
    } else if (c >= 'a' && c <= 'z') {
      if (num_upper > 1) {
        advance = true;
      } else {
        ++num_lower;
        word += c;
      }
    } else if (c >= 'A' && c <= 'Z') {
      if (num_lower > 0) {
        advance = true;
      } else {
        ++num_upper;
        word += (c - 'A' + 'a');
      }
    } else {
      advance = true;
    }
    if (pos == len - 1 && !advance) {
      EncodeWord(word, num_upper, false, output);
    }
    if (advance) {
      if (word.empty()) {
        EncodeByte(c, output);
        after_amp = (c == '&');
      } else {
        bool next_lower = (c >= 'a' && c <= 'z');
        EncodeWord(word, num_upper, next_lower, output);
        num_lower = 0;
        num_upper = 0;
        word.clear();
        if (next_lower) {
          ++num_lower;
          word += c;
          after_amp = false;
        } else if (c >= 'A' && c <= 'Z') {
          ++num_upper;
          word += (c - 'A' + 'a');
          after_amp = false;
        } else {
          EncodeByte(c, output);
          after_amp = (c == '&');
        }
        if (pos == len - 1 && !word.empty()) {
          EncodeWord(word, num_upper, false, output);
        }
      }
    }
  }
}"""

assert target2 in text, 'target2 not found'
text = text.replace(target2, repl2)

target3 = """  } else if (c == kQuote) {
    for (int i = 1; i < 6; ++i) {
      output_buffer_.push_back(kQuoteStr[i]);
    }
  } else if (c == kUppercase) {"""

repl3 = """  } else if (c == kQuote) {
    for (int i = 1; i < 6; ++i) {
      output_buffer_.push_back(kQuoteStr[i]);
    }
  } else if (c == kAmp) {
    for (int i = 1; i < 5; ++i) {
      output_buffer_.push_back(kAmpStr[i]);
    }
  } else if (c == kLt) {
    for (int i = 1; i < 4; ++i) {
      output_buffer_.push_back(kLtStr[i]);
    }
  } else if (c == kGt) {
    for (int i = 1; i < 4; ++i) {
      output_buffer_.push_back(kGtStr[i]);
    }
  } else if (c == kUppercase) {"""

assert target3 in text, 'target3 not found'
text = text.replace(target3, repl3)

with open('research/cmix/src/preprocess/dictionary.cpp', 'w', encoding='utf-8') as f:
    f.write(text)

print('SUCCESS')
