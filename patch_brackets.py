with open('research/cmix/src/preprocess/dictionary.cpp', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Update constants and EncodeByte
target1 = """const unsigned char kGt = 0x03;
const char* kGtStr = "&gt;";

void EncodeByte(unsigned char c, FILE* output) {
  if (c == kEndUpper || c == kEscape || c == kUppercase ||
      c == kCapitalized || c == kQuote || c == kAmp || c == kLt || c == kGt || c >= 0x80) {
    putc(kEscape, output);
  }
  putc(c, output);
}"""

repl1 = """const unsigned char kGt = 0x03;
const char* kGtStr = "&gt;";
const unsigned char kOpenLink = 0x04;
const unsigned char kCloseLink = 0x05;

void EncodeByte(unsigned char c, FILE* output) {
  if (c == kEndUpper || c == kEscape || c == kUppercase ||
      c == kCapitalized || c == kQuote || c == kAmp || c == kLt || c == kGt ||
      c == kOpenLink || c == kCloseLink || c >= 0x80) {
    putc(kEscape, output);
  }
  putc(c, output);
}"""

assert target1 in text, 'target1 not found'
text = text.replace(target1, repl1)

# 2. Update Encode method
target2 = """void Dictionary::Encode(FILE* input, int len, FILE* output) {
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

repl2 = """void Dictionary::Encode(FILE* input, int len, FILE* output) {
  std::string word;
  int num_upper = 0, num_lower = 0;
  bool after_amp = false;
  unsigned char pending_bracket = 0;
  for (int pos = 0; pos < len; ++pos) {
    unsigned char c = getc(input);
    if (pending_bracket != 0) {
      if (c == pending_bracket) {
        if (pending_bracket == '[') {
          putc(kOpenLink, output);
        } else if (pending_bracket == ']') {
          putc(kCloseLink, output);
        }
        pending_bracket = 0;
        after_amp = false;
        continue;
      } else {
        EncodeByte(pending_bracket, output);
        after_amp = (pending_bracket == '&');
        pending_bracket = 0;
      }
    }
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
        if (c == '[' || c == ']') {
          pending_bracket = c;
        } else {
          EncodeByte(c, output);
          after_amp = (c == '&');
        }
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
          if (c == '[' || c == ']') {
            pending_bracket = c;
          } else {
            EncodeByte(c, output);
            after_amp = (c == '&');
          }
        }
        if (pos == len - 1 && !word.empty()) {
          EncodeWord(word, num_upper, false, output);
        }
      }
    }
  }
  if (pending_bracket != 0) {
    EncodeByte(pending_bracket, output);
    pending_bracket = 0;
  }
}"""

assert target2 in text, 'target2 not found'
text = text.replace(target2, repl2)

# 3. Update AddToBuffer (decoding)
target3 = """void Dictionary::AddToBuffer(FILE* input) {
  unsigned char c = getc(input);
  if (c == kEscape) {
    decode_upper_ = false;
    output_buffer_.push_back(getc(input));
  } else if (c == kQuote) {"""

repl3 = """void Dictionary::AddToBuffer(FILE* input) {
  unsigned char c = getc(input);
  if (c == kEscape) {
    decode_upper_ = false;
    output_buffer_.push_back(getc(input));
  } else if (c == kOpenLink) {
    output_buffer_.push_back('[');
    output_buffer_.push_back('[');
  } else if (c == kCloseLink) {
    output_buffer_.push_back(']');
    output_buffer_.push_back(']');
  } else if (c == kQuote) {"""

assert target3 in text, 'target3 not found'
text = text.replace(target3, repl3)

with open('research/cmix/src/preprocess/dictionary.cpp', 'w', encoding='utf-8') as f:
    f.write(text)

print('SUCCESS')
