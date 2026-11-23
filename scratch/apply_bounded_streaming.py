import re

with open('zenith/src/context_mixer.rs.bak', 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Imports at top
import_header = """use std::io::{self, Read, Write};

/// Pure Rust High-Ratio Context Mixing & Neural Logistic Regression Engine."""
code = code.replace("/// Pure Rust High-Ratio Context Mixing & Neural Logistic Regression Engine.", import_header, 1)

# 2. Add BitRangeCoderStream and BitRangeDecoderStream after BitRangeDecoder
stream_range_coders = """pub struct BitRangeCoderStream<W: Write> {
    pub x1: u32,
    pub x2: u32,
    writer: W,
    buf: Vec<u8>,
    bytes_written: u64,
}

impl<W: Write> BitRangeCoderStream<W> {
    pub fn new(writer: W) -> Self {
        Self {
            x1: 0,
            x2: 0xFFFFFFFF,
            writer,
            buf: Vec::with_capacity(64 * 1024),
            bytes_written: 0,
        }
    }

    #[inline(always)]
    pub fn encode_bit(&mut self, bit: u8, p0: u32) -> io::Result<()> {
        debug_assert!(p0 >= 1 && p0 < SCALE);
        let xmid = self.x1 + (((self.x2 - self.x1) as u64 * p0 as u64) >> SCALE_BITS) as u32;

        if bit == 0 {
            self.x2 = xmid;
        } else {
            self.x1 = xmid + 1;
        }

        while ((self.x1 ^ self.x2) & 0xFF000000) == 0 {
            self.buf.push((self.x2 >> 24) as u8);
            if self.buf.len() >= 64 * 1024 {
                self.writer.write_all(&self.buf)?;
                self.bytes_written += self.buf.len() as u64;
                self.buf.clear();
            }
            self.x1 <<= 8;
            self.x2 = (self.x2 << 8) | 0xFF;
        }
        Ok(())
    }

    pub fn flush(&mut self) -> io::Result<u64> {
        while ((self.x1 ^ self.x2) & 0xFF000000) == 0 {
            self.buf.push((self.x2 >> 24) as u8);
            self.x1 <<= 8;
            self.x2 = (self.x2 << 8) | 0xFF;
        }
        self.buf.push((self.x2 >> 24) as u8);
        if !self.buf.is_empty() {
            self.writer.write_all(&self.buf)?;
            self.bytes_written += self.buf.len() as u64;
            self.buf.clear();
        }
        self.writer.flush()?;
        Ok(self.bytes_written)
    }
}

pub struct BitRangeDecoderStream<R: Read> {
    pub x1: u32,
    pub x2: u32,
    pub x: u32,
    reader: R,
    buf: Vec<u8>,
    buf_pos: usize,
    buf_len: usize,
    eof: bool,
}

impl<R: Read> BitRangeDecoderStream<R> {
    pub fn new(mut reader: R) -> io::Result<Self> {
        let mut buf = vec![0u8; 64 * 1024];
        let n = reader.read(&mut buf)?;
        let eof = n == 0;
        let mut s = Self {
            x1: 0,
            x2: 0xFFFFFFFF,
            x: 0,
            reader,
            buf,
            buf_pos: 0,
            buf_len: n,
            eof,
        };
        let mut x = 0u32;
        for _ in 0..4 {
            let b = s.read_byte()? as u32;
            x = (x << 8) | b;
        }
        s.x = x;
        Ok(s)
    }

    #[inline(always)]
    fn read_byte(&mut self) -> io::Result<u8> {
        if self.buf_pos < self.buf_len {
            let b = self.buf[self.buf_pos];
            self.buf_pos += 1;
            Ok(b)
        } else if !self.eof {
            self.buf_len = self.reader.read(&mut self.buf)?;
            self.buf_pos = 0;
            if self.buf_len == 0 {
                self.eof = true;
                Ok(0)
            } else {
                let b = self.buf[0];
                self.buf_pos = 1;
                Ok(b)
            }
        } else {
            Ok(0)
        }
    }

    #[inline(always)]
    pub fn decode_bit(&mut self, p0: u32) -> io::Result<u8> {
        debug_assert!(p0 >= 1 && p0 < SCALE);
        let xmid = self.x1 + (((self.x2 - self.x1) as u64 * p0 as u64) >> SCALE_BITS) as u32;

        let bit = if self.x <= xmid {
            self.x2 = xmid;
            0
        } else {
            self.x1 = xmid + 1;
            1
        };

        while ((self.x1 ^ self.x2) & 0xFF000000) == 0 {
            let next_byte = self.read_byte()? as u32;
            self.x1 <<= 8;
            self.x2 = (self.x2 << 8) | 0xFF;
            self.x = (self.x << 8) | next_byte;
        }

        Ok(bit)
    }
}
"""

marker_decoder_end = """        bit
    }
}"""
code = code.replace(marker_decoder_end, marker_decoder_end + "\n\n" + stream_range_coders, 1)

# 3. Add CircularHistory and replace MatchModel
circular_hist_and_match = """/// Bounded rolling circular history buffer supporting both bounded power-of-two windows and unbounded mode.
#[derive(Clone)]
pub struct CircularHistory {
    pub buf: Vec<u8>,
    pub mask: usize,
    pub window_size: usize,
    pub pos: usize,
    pub is_bounded: bool,
}

impl CircularHistory {
    pub fn new(window_size: usize) -> Self {
        if window_size == 0 {
            Self {
                buf: Vec::with_capacity(1024 * 1024 * 4),
                mask: 0,
                window_size: 0,
                pos: 0,
                is_bounded: false,
            }
        } else {
            let w = window_size.next_power_of_two();
            Self {
                buf: vec![0u8; w],
                mask: w - 1,
                window_size: w,
                pos: 0,
                is_bounded: true,
            }
        }
    }

    #[inline(always)]
    pub fn get(&self, p: usize) -> u8 {
        if !self.is_bounded {
            self.buf[p]
        } else {
            self.buf[p & self.mask]
        }
    }

    #[inline(always)]
    pub fn push_byte(&mut self, byte: u8) {
        if !self.is_bounded {
            self.buf.push(byte);
        } else {
            self.buf[self.pos & self.mask] = byte;
        }
        self.pos += 1;
    }

    #[inline(always)]
    pub fn is_within_window(&self, p: usize) -> bool {
        if !self.is_bounded {
            p < self.pos
        } else {
            p < self.pos && (self.pos - p) <= self.window_size
        }
    }

    #[inline(always)]
    pub fn is_range_valid(&self, start: usize, len: usize) -> bool {
        if start + len > self.pos {
            return false;
        }
        if !self.is_bounded {
            true
        } else {
            (self.pos - start) <= self.window_size
        }
    }
}

/// High-Precision Match Model tracking long repetitive phrases in text history.
pub struct MatchModel {
    pub head: Vec<u32>,
    pub match_pos: usize,
    pub match_len: usize,
    pub expected_byte: u8,
    pub conf_factor: u32,
}

impl MatchModel {
    pub fn new(conf_factor: u32) -> Self {
        Self {
            head: vec![0u32; 1 << 18], // 262,144 entries (1 MB)
            match_pos: 0,
            match_len: 0,
            expected_byte: 0,
            conf_factor,
        }
    }

    #[inline(always)]
    pub fn on_byte_start(&mut self, hist: &CircularHistory, b4: u8, b3: u8, b2: u8, b1: u8) {
        let pos = hist.pos;
        if self.match_len >= 4 {
            self.match_pos += 1;
            let within_window = hist.is_within_window(self.match_pos);
            if within_window && self.match_pos < pos {
                self.expected_byte = hist.get(self.match_pos);
                self.match_len += 1;
            } else {
                self.match_len = 0;
            }
        }

        if self.match_len < 4 && pos >= 4 {
            let h = ((b4 as u32) << 24 | (b3 as u32) << 16 | (b2 as u32) << 8 | (b1 as u32))
                .wrapping_mul(0x9E3779B9) as usize & (self.head.len() - 1);
            let prev = self.head[h] as usize;
            if prev >= 4 && hist.is_range_valid(prev - 4, 5) {
                if hist.get(prev - 4) == b4
                    && hist.get(prev - 3) == b3
                    && hist.get(prev - 2) == b2
                    && hist.get(prev - 1) == b1
                {
                    self.match_pos = prev;
                    self.expected_byte = hist.get(prev);
                    self.match_len = 4;
                }
            }
            self.head[h] = pos as u32;
        } else if pos >= 4 {
            let h = ((b4 as u32) << 24 | (b3 as u32) << 16 | (b2 as u32) << 8 | (b1 as u32))
                .wrapping_mul(0x9E3779B9) as usize & (self.head.len() - 1);
            self.head[h] = pos as u32;
        }
    }

    #[inline(always)]
    pub fn predict_bit(&self, bit_pos: usize) -> u32 {
        if self.match_len < 4 {
            return 2048;
        }
        let expected_bit = (self.expected_byte >> bit_pos) & 1;
        let conf = (2048 + (self.match_len.min(32) as u32 * self.conf_factor)).clamp(2048, 4040);
        if expected_bit == 0 {
            conf
        } else {
            SCALE - conf
        }
    }

    #[inline(always)]
    pub fn update_bit(&mut self, bit: u8, bit_pos: usize) {
        if self.match_len >= 4 {
            let expected_bit = (self.expected_byte >> bit_pos) & 1;
            if bit != expected_bit {
                self.match_len = 0;
            }
        }
    }
}"""

# Target to replace MatchModel in code:
target_match = """/// High-Precision Match Model tracking long repetitive phrases in text history.
pub struct MatchModel {
    pub history: Vec<u8>,
    pub head: Vec<u32>,
    pub match_pos: usize,
    pub match_len: usize,
    pub expected_byte: u8,
    pub conf_factor: u32,
}

impl MatchModel {
    pub fn new(conf_factor: u32) -> Self {
        Self {
            history: Vec::with_capacity(1024 * 1024 * 2),
            head: vec![0u32; 1 << 18], // 262,144 entries (1 MB)
            match_pos: 0,
            match_len: 0,
            expected_byte: 0,
            conf_factor,
        }
    }

    #[inline(always)]
    pub fn on_byte_start(&mut self, b4: u8, b3: u8, b2: u8, b1: u8) {
        let pos = self.history.len();
        if self.match_len >= 4 {
            self.match_pos += 1;
            if self.match_pos < pos {
                self.expected_byte = self.history[self.match_pos];
                self.match_len += 1;
            } else {
                self.match_len = 0;
            }
        }

        if self.match_len < 4 && pos >= 4 {
            let h = ((b4 as u32) << 24 | (b3 as u32) << 16 | (b2 as u32) << 8 | (b1 as u32))
                .wrapping_mul(0x9E3779B9) as usize & (self.head.len() - 1);
            let prev = self.head[h] as usize;
            if prev >= 4 && prev < pos {
                if self.history[prev - 4] == b4
                    && self.history[prev - 3] == b3
                    && self.history[prev - 2] == b2
                    && self.history[prev - 1] == b1
                {
                    self.match_pos = prev;
                    self.expected_byte = self.history[prev];
                    self.match_len = 4;
                }
            }
            self.head[h] = pos as u32;
        } else if pos >= 4 {
            let h = ((b4 as u32) << 24 | (b3 as u32) << 16 | (b2 as u32) << 8 | (b1 as u32))
                .wrapping_mul(0x9E3779B9) as usize & (self.head.len() - 1);
            self.head[h] = pos as u32;
        }
    }

    #[inline(always)]
    pub fn predict_bit(&self, bit_pos: usize) -> u32 {
        if self.match_len < 4 {
            return 2048;
        }
        let expected_bit = (self.expected_byte >> bit_pos) & 1;
        let conf = (2048 + (self.match_len.min(32) as u32 * self.conf_factor)).clamp(2048, 4040);
        if expected_bit == 0 {
            conf
        } else {
            SCALE - conf
        }
    }

    #[inline(always)]
    pub fn update_bit(&mut self, bit: u8, bit_pos: usize) {
        if self.match_len >= 4 {
            let expected_bit = (self.expected_byte >> bit_pos) & 1;
            if bit != expected_bit {
                self.match_len = 0;
            }
        }
    }

    #[inline(always)]
    pub fn push_byte(&mut self, byte: u8) {
        self.history.push(byte);
    }
}"""
assert target_match in code, "Failed to match target_match"
code = code.replace(target_match, circular_hist_and_match, 1)

# 4. Replace RcppModel definition and implementation
rcpp_new_def = """pub struct RcppModel {
    pub head: Vec<[u32; 2]>,      // Short/single head mapping K-mer hash -> [previous_prior, last_seen] (1-based offsets)
    pub head_long: Vec<[u32; 2]>, // Long head mapping K_long hash -> [previous_prior, last_seen] for H-RCPP
    pub match_pos: usize,         // Current historical position
    pub match_len: usize,         // Current exact match length
    pub expected_byte: u8,        // Continuation byte predicted at match_pos + match_len
    pub conf_factor: u32,         // Scaling factor for confidence (or short head confidence)
    pub conf_factor_long: u32,    // Scaling factor for long matches (match_len >= 12)
    pub min_match_len: usize,     // Minimum length K for retrieval (default 16, or 8, 10, 12)
    pub hrccp_enabled: bool,      // Hierarchical dual-head mode (equal total memory)
    pub urcpp_enabled: bool,      // Unified stratified retrieval mode (slot 0 = Long K=12, slot 1 = Short K=6)
    pub vr_enabled: bool,         // Value-Ranked Utility Eviction mode (4-bit packed utility hysteresis)
}

impl RcppModel {
    pub fn new(table_size: usize, conf_factor: u32, conf_factor_long: u32, min_match_len: usize, hrccp_enabled: bool, urcpp_enabled: bool, vr_enabled: bool) -> Self {
        let k = if min_match_len < 4 { 16 } else { min_match_len };
        let (s_size, l_size) = if hrccp_enabled && !urcpp_enabled {
            (table_size / 2, table_size / 2)
        } else {
            (table_size, 0)
        };
        let c_long = if conf_factor_long == 0 { conf_factor } else { conf_factor_long };
        Self {
            head: vec![[0u32; 2]; s_size],
            head_long: if l_size > 0 { vec![[0u32; 2]; l_size] } else { Vec::new() },
            match_pos: 0,
            match_len: 0,
            expected_byte: 0,
            conf_factor,
            conf_factor_long: c_long,
            min_match_len: k,
            hrccp_enabled: hrccp_enabled && !urcpp_enabled,
            urcpp_enabled,
            vr_enabled,
        }
    }

    #[inline(always)]
    pub fn on_byte_start(&mut self, hist: &CircularHistory) {
        let pos = hist.pos;
        let k = self.min_match_len;
        // 1. Advance existing active match
        if self.match_len >= k {
            self.match_pos += 1;
            let within_window = hist.is_within_window(self.match_pos);
            if within_window && self.match_pos < pos {
                self.expected_byte = hist.get(self.match_pos);
                self.match_len += 1;
            } else {
                self.match_len = 0;
            }
        }

        // 2. If no active match and history has >= k bytes, query hash table
        if self.match_len < k {
            if self.urcpp_enabled {
                let mut found = false;
                // Priority 1: Check long-range head (K=12) via slot [0] in 524k table
                if pos >= 12 {
                    let mut h: u64 = 0xCBF29CE484222325;
                    for i in 0..12 {
                        h ^= hist.get(pos - 12 + i) as u64;
                        h = h.wrapping_mul(0x100000001B3);
                    }
                    let idx = (h as usize) & (self.head.len() - 1);
                    let c = self.head[idx][0];
                    if c != 0 {
                        let c_start = if self.vr_enabled {
                            ((c & 0x0FFFFFFF) as usize) - 1
                        } else {
                            (c as usize) - 1
                        };
                        if hist.is_range_valid(c_start, 13) {
                            let mut matched = true;
                            for i in 0..12 {
                                if hist.get(c_start + i) != hist.get(pos - 12 + i) {
                                    matched = false;
                                    break;
                                }
                            }
                            if matched {
                                self.match_pos = c_start + 12;
                                self.expected_byte = hist.get(self.match_pos);
                                self.match_len = 12;
                                found = true;
                                if self.vr_enabled {
                                    let cand_util = (c >> 28) & 0x0F;
                                    let new_util = cand_util.saturating_add(2).min(15);
                                    self.head[idx][0] = (new_util << 28) | (c & 0x0FFFFFFF);
                                }
                            }
                        }
                    }
                }

                // Priority 2: Check short-range head (K=k, e.g. 6) via slot [1] in 524k table
                if !found && pos >= k {
                    let mut h: u64 = 0xCBF29CE484222325;
                    for i in 0..k {
                        h ^= hist.get(pos - k + i) as u64;
                        h = h.wrapping_mul(0x100000001B3);
                    }
                    let idx = (h as usize) & (self.head.len() - 1);
                    let c = self.head[idx][1];
                    if c != 0 {
                        let c_start = if self.vr_enabled {
                            ((c & 0x0FFFFFFF) as usize) - 1
                        } else {
                            (c as usize) - 1
                        };
                        if hist.is_range_valid(c_start, k + 1) {
                            let mut matched = true;
                            for i in 0..k {
                                if hist.get(c_start + i) != hist.get(pos - k + i) {
                                    matched = false;
                                    break;
                                }
                            }
                            if matched {
                                self.match_pos = c_start + k;
                                self.expected_byte = hist.get(self.match_pos);
                                self.match_len = k;
                                if self.vr_enabled {
                                    let cand_util = (c >> 28) & 0x0F;
                                    let new_util = cand_util.saturating_add(2).min(15);
                                    self.head[idx][1] = (new_util << 28) | (c & 0x0FFFFFFF);
                                }
                            }
                        }
                    }
                }
            } else if self.hrccp_enabled {
                let mut found = false;
                // Check long-range head (K=12) first
                if pos >= 12 && !self.head_long.is_empty() {
                    let mut h: u64 = 0xCBF29CE484222325;
                    for i in 0..12 {
                        h ^= hist.get(pos - 12 + i) as u64;
                        h = h.wrapping_mul(0x100000001B3);
                    }
                    let idx = (h as usize) & (self.head_long.len() - 1);
                    let entry = self.head_long[idx];
                    let mut cand = 0;
                    for &c in &[entry[1], entry[0]] {
                        if c != 0 {
                            let c_start = (c as usize) - 1;
                            if hist.is_range_valid(c_start, 13) {
                                cand = c;
                                break;
                            }
                        }
                    }
                    if cand != 0 {
                        let prev = (cand as usize) - 1;
                        let mut matched = true;
                        for i in 0..12 {
                            if hist.get(prev + i) != hist.get(pos - 12 + i) {
                                matched = false;
                                break;
                            }
                        }
                        if matched {
                            self.match_pos = prev + 12;
                            self.expected_byte = hist.get(self.match_pos);
                            self.match_len = 12;
                            found = true;
                        }
                    }
                }

                // Check short-range head (K=k, e.g. 6)
                if !found && pos >= k {
                    let mut h: u64 = 0xCBF29CE484222325;
                    for i in 0..k {
                        h ^= hist.get(pos - k + i) as u64;
                        h = h.wrapping_mul(0x100000001B3);
                    }
                    let idx = (h as usize) & (self.head.len() - 1);
                    let entry = self.head[idx];
                    let mut cand = 0;
                    for &c in &[entry[1], entry[0]] {
                        if c != 0 {
                            let c_start = (c as usize) - 1;
                            if hist.is_range_valid(c_start, k + 1) {
                                cand = c;
                                break;
                            }
                        }
                    }
                    if cand != 0 {
                        let prev = (cand as usize) - 1;
                        let mut matched = true;
                        for i in 0..k {
                            if hist.get(prev + i) != hist.get(pos - k + i) {
                                matched = false;
                                break;
                            }
                        }
                        if matched {
                            self.match_pos = prev + k;
                            self.expected_byte = hist.get(self.match_pos);
                            self.match_len = k;
                        }
                    }
                }
            } else if pos >= k {
                let mut h: u64 = 0xCBF29CE484222325;
                for i in 0..k {
                    h ^= hist.get(pos - k + i) as u64;
                    h = h.wrapping_mul(0x100000001B3);
                }
                let idx = (h as usize) & (self.head.len() - 1);
                let entry = self.head[idx];

                let mut cand = 0;
                for &c in &[entry[1], entry[0]] {
                    if c != 0 {
                        let c_start = (c as usize) - 1;
                        if hist.is_range_valid(c_start, k + 1) {
                            cand = c;
                            break;
                        }
                    }
                }

                if cand != 0 {
                    let prev = (cand as usize) - 1;
                    let mut matched = true;
                    for i in 0..k {
                        if hist.get(prev + i) != hist.get(pos - k + i) {
                            matched = false;
                            break;
                        }
                    }
                    if matched {
                        self.match_pos = prev + k;
                        self.expected_byte = hist.get(self.match_pos);
                        self.match_len = k;
                    }
                }
            }
        }

        if self.urcpp_enabled {
            if pos >= 12 {
                let mut h: u64 = 0xCBF29CE484222325;
                for i in 0..12 {
                    h ^= hist.get(pos - 12 + i) as u64;
                    h = h.wrapping_mul(0x100000001B3);
                }
                let idx = (h as usize) & (self.head.len() - 1);
                if self.vr_enabled {
                    let old = self.head[idx][0];
                    let new_val = ((pos - 12 + 1) as u32) & 0x0FFFFFFF;
                    if old == 0 {
                        self.head[idx][0] = (1 << 28) | new_val;
                    } else {
                        let old_util = (old >> 28) & 0x0F;
                        let old_start = ((old & 0x0FFFFFFF) as usize) - 1;
                        if !hist.is_range_valid(old_start, 12) {
                            self.head[idx][0] = (1 << 28) | new_val;
                        } else {
                            let mut same = true;
                            for i in 0..12 {
                                if hist.get(old_start + i) != hist.get(pos - 12 + i) {
                                    same = false;
                                    break;
                                }
                            }
                            if same {
                                let new_util = old_util.saturating_add(1).min(15);
                                self.head[idx][0] = (new_util << 28) | new_val;
                            } else if old_util <= 1 {
                                self.head[idx][0] = (1 << 28) | new_val;
                            } else {
                                self.head[idx][0] = ((old_util - 1) << 28) | (old & 0x0FFFFFFF);
                            }
                        }
                    }
                } else {
                    self.head[idx][0] = (pos - 12 + 1) as u32;
                }
            }
            if pos >= k {
                let mut h: u64 = 0xCBF29CE484222325;
                for i in 0..k {
                    h ^= hist.get(pos - k + i) as u64;
                    h = h.wrapping_mul(0x100000001B3);
                }
                let idx = (h as usize) & (self.head.len() - 1);
                if self.vr_enabled {
                    let old = self.head[idx][1];
                    let new_val = ((pos - k + 1) as u32) & 0x0FFFFFFF;
                    if old == 0 {
                        self.head[idx][1] = (1 << 28) | new_val;
                    } else {
                        let old_util = (old >> 28) & 0x0F;
                        let old_start = ((old & 0x0FFFFFFF) as usize) - 1;
                        if !hist.is_range_valid(old_start, k) {
                            self.head[idx][1] = (1 << 28) | new_val;
                        } else {
                            let mut same = true;
                            for i in 0..k {
                                if hist.get(old_start + i) != hist.get(pos - k + i) {
                                    same = false;
                                    break;
                                }
                            }
                            if same {
                                let new_util = old_util.saturating_add(1).min(15);
                                self.head[idx][1] = (new_util << 28) | new_val;
                            } else if old_util <= 1 {
                                self.head[idx][1] = (1 << 28) | new_val;
                            } else {
                                self.head[idx][1] = ((old_util - 1) << 28) | (old & 0x0FFFFFFF);
                            }
                        }
                    }
                } else {
                    self.head[idx][1] = (pos - k + 1) as u32;
                }
            }
        }
    }

    #[inline(always)]
    pub fn predict_bit(&self, bit_pos: usize) -> u32 {
        let k = self.min_match_len;
        if self.match_len < k {
            return 2048; // Neutral: stretch(2048) = 0, zero effect on mixer
        }
        let expected_bit = (self.expected_byte >> bit_pos) & 1;
        let factor = if self.match_len >= 12 {
            self.conf_factor_long
        } else {
            self.conf_factor
        };
        let bonus = (self.match_len.min(64) as u32) * factor;
        let conf = (2048 + bonus).clamp(2048, 4050);
        if expected_bit == 0 {
            conf
        } else {
            SCALE - conf
        }
    }

    #[inline(always)]
    pub fn update_bit(&mut self, bit: u8, bit_pos: usize) {
        let k = self.min_match_len;
        if self.match_len >= k {
            let expected_bit = (self.expected_byte >> bit_pos) & 1;
            if bit != expected_bit {
                self.match_len = 0;
            }
        }
    }

    #[inline(always)]
    pub fn on_byte_end(&mut self, hist: &CircularHistory) {
        if self.urcpp_enabled {
            return;
        }

        let new_pos = hist.pos;
        let k = self.min_match_len;

        if self.hrccp_enabled {
            if new_pos >= 12 && !self.head_long.is_empty() {
                let start = new_pos - 12;
                let mut h: u64 = 0xCBF29CE484222325;
                for i in 0..12 {
                    h ^= hist.get(start + i) as u64;
                    h = h.wrapping_mul(0x100000001B3);
                }
                let idx = (h as usize) & (self.head_long.len() - 1);
                let old = self.head_long[idx];
                self.head_long[idx] = [old[1], (start + 1) as u32];
            }
        }

        if new_pos >= k {
            let start = new_pos - k;
            let mut h: u64 = 0xCBF29CE484222325;
            for i in 0..k {
                h ^= hist.get(start + i) as u64;
                h = h.wrapping_mul(0x100000001B3);
            }
            let idx = (h as usize) & (self.head.len() - 1);
            let old = self.head[idx];
            self.head[idx] = [old[1], (start + 1) as u32];
        }
    }
}"""

# Find original RcppModel up to `use serde::{Deserialize, Serialize};`
rcpp_start = code.find("pub struct RcppModel {")
rcpp_end = code.find("use serde::{Deserialize, Serialize};", rcpp_start)
assert rcpp_start != -1 and rcpp_end != -1, "Could not find RcppModel block"
code = code[:rcpp_start] + rcpp_new_def + "\n\n" + code[rcpp_end:]

# 5. Default window size and ModelEnsemble
# Replace default_zero with default_window_size for rcpp_window_size
code = code.replace(
    '#[serde(default = "default_zero")]\n    pub rcpp_window_size: usize,',
    '#[serde(default = "default_window_size", alias = "window_size")]\n    pub rcpp_window_size: usize,'
)
code = code.replace(
    'rcpp_window_size: 0,',
    'rcpp_window_size: 4 * 1024 * 1024,'
)

# Add default_window_size helper function before MixerConfig
default_win_helper = """fn default_window_size() -> usize {
    4 * 1024 * 1024
}
"""
code = code.replace("fn default_arm_bins() -> usize {", default_win_helper + "\nfn default_arm_bins() -> usize {", 1)

# Replace ModelEnsemble definition and new
orig_ensemble = """pub struct ModelEnsemble {
    pub order0: [u32; 2],
    pub order1: Vec<[u16; 2]>,
    pub order2: Vec<[u16; 2]>,
    pub order3: Vec<[u16; 2]>,
    pub order4: Vec<[u16; 2]>,
    pub order6: Vec<[u16; 2]>,
    pub word_model: Vec<[u16; 2]>,
    pub match_model: MatchModel,
    pub bracket_model: BracketModel,
    pub rcpp_model: RcppModel,
}

impl ModelEnsemble {
    pub fn new(conf_factor: u32, rcpp_conf_factor: u32, rcpp_conf_factor_long: u32, rcpp_min_len: usize, rcpp_window_size: usize, hrccp_enabled: bool, urcpp_enabled: bool, vr_enabled: bool) -> Self {
        Self {
            order0: [1, 1],
            order1: vec![[1, 1]; 256 * 256],
            order2: vec![[1, 1]; 262144],
            order3: vec![[1, 1]; 262144],
            order4: vec![[1, 1]; 262144],
            order6: vec![[1, 1]; 262144],
            word_model: vec![[1, 1]; 65536],
            match_model: MatchModel::new(conf_factor),
            bracket_model: BracketModel::new(),
            rcpp_model: RcppModel::new(524288, rcpp_conf_factor, rcpp_conf_factor_long, rcpp_min_len, rcpp_window_size, hrccp_enabled, urcpp_enabled, vr_enabled),
        }
    }"""

new_ensemble = """pub struct ModelEnsemble {
    pub order0: [u32; 2],
    pub order1: Vec<[u16; 2]>,
    pub order2: Vec<[u16; 2]>,
    pub order3: Vec<[u16; 2]>,
    pub order4: Vec<[u16; 2]>,
    pub order6: Vec<[u16; 2]>,
    pub word_model: Vec<[u16; 2]>,
    pub match_model: MatchModel,
    pub bracket_model: BracketModel,
    pub rcpp_model: RcppModel,
    pub history: CircularHistory,
}

impl ModelEnsemble {
    pub fn new(conf_factor: u32, rcpp_conf_factor: u32, rcpp_conf_factor_long: u32, rcpp_min_len: usize, rcpp_window_size: usize, hrccp_enabled: bool, urcpp_enabled: bool, vr_enabled: bool) -> Self {
        Self {
            order0: [1, 1],
            order1: vec![[1, 1]; 256 * 256],
            order2: vec![[1, 1]; 262144],
            order3: vec![[1, 1]; 262144],
            order4: vec![[1, 1]; 262144],
            order6: vec![[1, 1]; 262144],
            word_model: vec![[1, 1]; 65536],
            match_model: MatchModel::new(conf_factor),
            bracket_model: BracketModel::new(),
            rcpp_model: RcppModel::new(524288, rcpp_conf_factor, rcpp_conf_factor_long, rcpp_min_len, hrccp_enabled, urcpp_enabled, vr_enabled),
            history: CircularHistory::new(rcpp_window_size),
        }
    }

    #[inline(always)]
    pub fn on_byte_start(&mut self, b4: u8, b3: u8, b2: u8, b1: u8) {
        self.match_model.on_byte_start(&self.history, b4, b3, b2, b1);
        self.rcpp_model.on_byte_start(&self.history);
    }

    #[inline(always)]
    pub fn on_byte_end(&mut self, byte: u8) {
        self.history.push_byte(byte);
        self.bracket_model.on_byte(byte);
        self.rcpp_model.on_byte_end(&self.history);
    }"""
assert orig_ensemble in code, "Failed to match orig_ensemble"
code = code.replace(orig_ensemble, new_ensemble, 1)

# 6. Replace ContextMixingEngine
new_engine = """pub struct ContextMixingEngine;

impl ContextMixingEngine {
    pub fn compress_slice(data: &[u8]) -> Vec<u8> {
        Self::compress_with_config(data, &MixerConfig::default())
    }

    pub fn decompress_slice(stream: &[u8]) -> Result<Vec<u8>, &'static str> {
        Self::decompress_with_config(stream, &MixerConfig::default())
    }

    pub fn compress(data: &[u8]) -> Vec<u8> {
        Self::compress_with_config(data, &MixerConfig::default())
    }

    pub fn decompress(stream: &[u8]) -> Result<Vec<u8>, &'static str> {
        Self::decompress_with_config(stream, &MixerConfig::default())
    }

    pub fn compress_with_config(data: &[u8], config: &MixerConfig) -> Vec<u8> {
        let mut cursor = std::io::Cursor::new(data);
        let mut out = Vec::new();
        Self::compress_stream(&mut cursor, &mut out, Some(data.len() as u64), config)
            .expect("In-memory compression failed");
        out
    }

    pub fn decompress_with_config(stream: &[u8], config: &MixerConfig) -> Result<Vec<u8>, &'static str> {
        let mut cursor = std::io::Cursor::new(stream);
        let mut out = Vec::new();
        Self::decompress_stream(&mut cursor, &mut out, config)
            .map_err(|_| "Decompression failed")?;
        Ok(out)
    }

    pub fn compress_stream<R: Read, W: Write>(
        reader: &mut R,
        writer: &mut W,
        total_len: Option<u64>,
        config: &MixerConfig,
    ) -> io::Result<u64> {
        let total = total_len.unwrap_or(0);

        // Write 6-byte ZX header
        writer.write_all(b"ZX")?;
        writer.write_all(&(total as u32).to_le_bytes())?;

        if total == 0 {
            return Ok(6);
        }

        let mut rc = BitRangeCoderStream::new(writer);
        let mut ensemble = ModelEnsemble::new(
            config.match_confidence_factor,
            config.rcpp_confidence_factor,
            config.rcpp_conf_factor_long,
            config.rcpp_min_len,
            config.rcpp_window_size,
            config.hrccp_enabled,
            config.urcpp_enabled,
            config.rcpp_vr_enabled,
        );
        let mut mixer = NeuralMixer::new(config.learning_rates, config.initial_weights);
        let num_apm_ctx = if config.moe_apm_per_regime { 256 * config.moe_regimes.clamp(1, MAX_REGIMES) } else { 256 };
        let mut apm = Apm::new(num_apm_ctx);
        let mut arm = ArmModel::new(config.arm_bins, config.arm_threshold);

        let mut b1 = 0u8;
        let mut b2 = 0u8;
        let mut b3 = 0u8;
        let mut b4 = 0u8;
        let mut b6_ctx = 0u64;
        let mut word_hash = 0usize;

        let mut chunk_buf = vec![0u8; 64 * 1024];

        loop {
            let n = reader.read(&mut chunk_buf)?;
            if n == 0 {
                break;
            }

            for &byte in &chunk_buf[..n] {
                ensemble.on_byte_start(b4, b3, b2, b1);

                let regime = if config.moe_regimes >= 8 {
                    let max_match = ensemble.match_model.match_len.max(ensemble.rcpp_model.match_len);
                    if ensemble.bracket_model.in_tag {
                        0
                    } else if max_match >= 12 {
                        1
                    } else if max_match >= 4 {
                        2
                    } else if b1.is_ascii_alphabetic() && b2.is_ascii_whitespace() {
                        3
                    } else if b1.is_ascii_alphabetic() {
                        4
                    } else if b1.is_ascii_whitespace() {
                        5
                    } else if b1.is_ascii_digit() {
                        6
                    } else {
                        7
                    }
                } else if config.moe_regimes == 7 {
                    let max_match = ensemble.match_model.match_len.max(ensemble.rcpp_model.match_len);
                    if ensemble.bracket_model.in_tag {
                        0
                    } else if max_match >= 12 {
                        1
                    } else if max_match >= 4 {
                        2
                    } else if b1.is_ascii_alphabetic() && b2.is_ascii_whitespace() {
                        3
                    } else if b1.is_ascii_alphabetic() {
                        4
                    } else if b1.is_ascii_whitespace() {
                        5
                    } else {
                        6
                    }
                } else if config.moe_regimes == 6 {
                    let max_match = ensemble.match_model.match_len.max(ensemble.rcpp_model.match_len);
                    if ensemble.bracket_model.in_tag {
                        0
                    } else if max_match >= 12 {
                        1
                    } else if max_match >= 4 {
                        2
                    } else if b1.is_ascii_alphabetic() {
                        3
                    } else if b1.is_ascii_whitespace() {
                        4
                    } else {
                        5
                    }
                } else if config.moe_regimes == 4 {
                    let max_match = ensemble.match_model.match_len.max(ensemble.rcpp_model.match_len);
                    if ensemble.bracket_model.in_tag {
                        0
                    } else if max_match >= 12 {
                        1
                    } else if max_match >= 4 {
                        2
                    } else {
                        3
                    }
                } else {
                    if ensemble.bracket_model.in_tag {
                        REGIME_TAG
                    } else if ensemble.match_model.match_len >= 8 || ensemble.rcpp_model.match_len >= 8 {
                        REGIME_MATCH
                    } else {
                        REGIME_PROSE
                    }
                };

                let mut curr_byte = 1usize;

                for bit_pos in (0..8).rev() {
                    let bit = (byte >> bit_pos) & 1;

                    let c1 = (b1 as usize) << 8 | curr_byte;
                    let c2 = ((((b2 as usize) << 8 | (b1 as usize)).wrapping_mul(0x9E3779B9) ^ curr_byte))
                        & (ensemble.order2.len() - 1);
                    let c3 = ((((b3 as usize) << 16 | (b2 as usize) << 8 | (b1 as usize))
                        .wrapping_mul(0x85EBCA6B)
                        ^ curr_byte))
                        & (ensemble.order3.len() - 1);
                    let c4 = ((((b4 as usize) << 24
                        | (b3 as usize) << 16
                        | (b2 as usize) << 8
                        | (b1 as usize))
                        .wrapping_mul(0xC2B2AE35)
                        ^ curr_byte))
                        & (ensemble.order4.len() - 1);
                    let c6 = ((b6_ctx.wrapping_mul(0x27D4EB2F165667C5) ^ (curr_byte as u64)) as usize)
                        & (ensemble.order6.len() - 1);
                    let cw = (word_hash ^ curr_byte) & (ensemble.word_model.len() - 1);

                    let preds = ensemble.predict_all(curr_byte, c1 % 65536, c2, c3, c4, c6, cw, bit_pos);

                    let dot = if config.moe_enabled {
                        mixer.dot_moe(curr_byte, regime, &preds)
                    } else {
                        mixer.dot(curr_byte, &preds)
                    };
                    let raw_mixed = mixer.math.get_squish(dot);

                    let p_for_apm = if config.arm_enabled && !config.arm_post_apm {
                        let delta = arm.predict_delta(curr_byte, regime);
                        mixer.math.get_squish(dot + delta)
                    } else {
                        raw_mixed
                    };

                    let apm_ctx = if config.moe_apm_per_regime {
                        (regime * 256) | (curr_byte % 256)
                    } else {
                        curr_byte
                    };
                    let apm_p0 = apm.predict(apm_ctx, p_for_apm);

                    let final_p0 = if config.arm_enabled && config.arm_post_apm {
                        let delta = arm.predict_delta(curr_byte, regime);
                        let apm_logit = mixer.math.get_stretch(apm_p0);
                        mixer.math.get_squish(apm_logit + delta)
                    } else {
                        apm_p0
                    };

                    rc.encode_bit(bit, final_p0)?;

                    let target = if bit == 0 { SCALE as i32 } else { 0 };
                    let raw_err = target - (raw_mixed as i32);
                    let arm_err = target - (final_p0 as i32);

                    if config.moe_enabled {
                        mixer.update_moe(curr_byte, regime, &preds, raw_mixed, bit, config.moe_base_lr, config.moe_delta_lr);
                    } else {
                        mixer.update(curr_byte, &preds, raw_mixed, bit);
                    }
                    if config.arm_enabled {
                        arm.update(curr_byte, regime, arm_err, raw_err, config.arm_rate);
                    }
                    apm.update(apm_ctx, p_for_apm, bit, config.apm_rate);
                    ensemble.update_all(bit, curr_byte, c1 % 65536, c2, c3, c4, c6, cw, bit_pos);

                    curr_byte = (curr_byte << 1) | (bit as usize);
                }

                ensemble.on_byte_end(byte);

                b4 = b3;
                b3 = b2;
                b2 = b1;
                b1 = byte;
                b6_ctx = (b6_ctx << 8) | (byte as u64);
                if byte.is_ascii_alphanumeric() {
                    word_hash = (word_hash * 37 + byte as usize) & 0xFFFF;
                } else {
                    word_hash = 0;
                }
            }
        }

        let payload_len = rc.flush()?;
        Ok(6 + payload_len)
    }

    pub fn decompress_stream<R: Read, W: Write>(
        reader: &mut R,
        writer: &mut W,
        config: &MixerConfig,
    ) -> io::Result<u64> {
        let mut hdr = [0u8; 6];
        reader.read_exact(&mut hdr)?;

        if &hdr[0..2] != b"ZX" {
            return Err(io::Error::new(io::ErrorKind::InvalidData, "Invalid ZX magic"));
        }

        let orig_len = u32::from_le_bytes([hdr[2], hdr[3], hdr[4], hdr[5]]) as usize;
        if orig_len == 0 {
            return Ok(0);
        }

        let mut rc = BitRangeDecoderStream::new(reader)?;

        let mut ensemble = ModelEnsemble::new(
            config.match_confidence_factor,
            config.rcpp_confidence_factor,
            config.rcpp_conf_factor_long,
            config.rcpp_min_len,
            config.rcpp_window_size,
            config.hrccp_enabled,
            config.urcpp_enabled,
            config.rcpp_vr_enabled,
        );
        let mut mixer = NeuralMixer::new(config.learning_rates, config.initial_weights);
        let num_apm_ctx = if config.moe_apm_per_regime { 256 * config.moe_regimes.clamp(1, MAX_REGIMES) } else { 256 };
        let mut apm = Apm::new(num_apm_ctx);
        let mut arm = ArmModel::new(config.arm_bins, config.arm_threshold);

        let mut b1 = 0u8;
        let mut b2 = 0u8;
        let mut b3 = 0u8;
        let mut b4 = 0u8;
        let mut b6_ctx = 0u64;
        let mut word_hash = 0usize;

        let mut out_chunk = Vec::with_capacity(64 * 1024);
        let mut bytes_decompressed = 0usize;

        for _ in 0..orig_len {
            ensemble.on_byte_start(b4, b3, b2, b1);

            let regime = if config.moe_regimes >= 8 {
                let max_match = ensemble.match_model.match_len.max(ensemble.rcpp_model.match_len);
                if ensemble.bracket_model.in_tag {
                    0
                } else if max_match >= 12 {
                    1
                } else if max_match >= 4 {
                    2
                } else if b1.is_ascii_alphabetic() && b2.is_ascii_whitespace() {
                    3
                } else if b1.is_ascii_alphabetic() {
                    4
                } else if b1.is_ascii_whitespace() {
                    5
                } else if b1.is_ascii_digit() {
                    6
                } else {
                    7
                }
            } else if config.moe_regimes == 7 {
                let max_match = ensemble.match_model.match_len.max(ensemble.rcpp_model.match_len);
                if ensemble.bracket_model.in_tag {
                    0
                } else if max_match >= 12 {
                    1
                } else if max_match >= 4 {
                    2
                } else if b1.is_ascii_alphabetic() && b2.is_ascii_whitespace() {
                    3
                } else if b1.is_ascii_alphabetic() {
                    4
                } else if b1.is_ascii_whitespace() {
                    5
                } else {
                    6
                }
            } else if config.moe_regimes == 6 {
                let max_match = ensemble.match_model.match_len.max(ensemble.rcpp_model.match_len);
                if ensemble.bracket_model.in_tag {
                    0
                } else if max_match >= 12 {
                    1
                } else if max_match >= 4 {
                    2
                } else if b1.is_ascii_alphabetic() {
                    3
                } else if b1.is_ascii_whitespace() {
                    4
                } else {
                    5
                }
            } else if config.moe_regimes == 4 {
                let max_match = ensemble.match_model.match_len.max(ensemble.rcpp_model.match_len);
                if ensemble.bracket_model.in_tag {
                    0
                } else if max_match >= 12 {
                    1
                } else if max_match >= 4 {
                    2
                } else {
                    3
                }
            } else {
                if ensemble.bracket_model.in_tag {
                    REGIME_TAG
                } else if ensemble.match_model.match_len >= 8 || ensemble.rcpp_model.match_len >= 8 {
                    REGIME_MATCH
                } else {
                    REGIME_PROSE
                }
            };

            let mut curr_byte = 1usize;
            let mut byte_val = 0u8;

            for bit_pos in (0..8).rev() {
                let c1 = (b1 as usize) << 8 | curr_byte;
                let c2 = ((((b2 as usize) << 8 | (b1 as usize)).wrapping_mul(0x9E3779B9) ^ curr_byte))
                    & (ensemble.order2.len() - 1);
                let c3 = ((((b3 as usize) << 16 | (b2 as usize) << 8 | (b1 as usize))
                    .wrapping_mul(0x85EBCA6B)
                    ^ curr_byte))
                    & (ensemble.order3.len() - 1);
                let c4 = ((((b4 as usize) << 24
                    | (b3 as usize) << 16
                    | (b2 as usize) << 8
                    | (b1 as usize))
                    .wrapping_mul(0xC2B2AE35)
                    ^ curr_byte))
                    & (ensemble.order4.len() - 1);
                let c6 = ((b6_ctx.wrapping_mul(0x27D4EB2F165667C5) ^ (curr_byte as u64)) as usize)
                    & (ensemble.order6.len() - 1);
                let cw = (word_hash ^ curr_byte) & (ensemble.word_model.len() - 1);

                let preds = ensemble.predict_all(curr_byte, c1 % 65536, c2, c3, c4, c6, cw, bit_pos);
                let dot = if config.moe_enabled {
                    mixer.dot_moe(curr_byte, regime, &preds)
                } else {
                    mixer.dot(curr_byte, &preds)
                };
                let raw_mixed = mixer.math.get_squish(dot);

                let p_for_apm = if config.arm_enabled && !config.arm_post_apm {
                    let delta = arm.predict_delta(curr_byte, regime);
                    mixer.math.get_squish(dot + delta)
                } else {
                    raw_mixed
                };

                let apm_ctx = if config.moe_apm_per_regime {
                    (regime * 256) | (curr_byte % 256)
                } else {
                    curr_byte
                };
                let apm_p0 = apm.predict(apm_ctx, p_for_apm);

                let final_p0 = if config.arm_enabled && config.arm_post_apm {
                    let delta = arm.predict_delta(curr_byte, regime);
                    let apm_logit = mixer.math.get_stretch(apm_p0);
                    mixer.math.get_squish(apm_logit + delta)
                } else {
                    apm_p0
                };

                let bit = rc.decode_bit(final_p0)?;
                byte_val |= bit << bit_pos;

                let target = if bit == 0 { SCALE as i32 } else { 0 };
                let raw_err = target - (raw_mixed as i32);
                let arm_err = target - (final_p0 as i32);

                if config.moe_enabled {
                    mixer.update_moe(curr_byte, regime, &preds, raw_mixed, bit, config.moe_base_lr, config.moe_delta_lr);
                } else {
                    mixer.update(curr_byte, &preds, raw_mixed, bit);
                }
                if config.arm_enabled {
                    arm.update(curr_byte, regime, arm_err, raw_err, config.arm_rate);
                }
                apm.update(apm_ctx, p_for_apm, bit, config.apm_rate);
                ensemble.update_all(bit, curr_byte, c1 % 65536, c2, c3, c4, c6, cw, bit_pos);

                curr_byte = (curr_byte << 1) | (bit as usize);
            }

            out_chunk.push(byte_val);
            if out_chunk.len() >= 64 * 1024 {
                writer.write_all(&out_chunk)?;
                out_chunk.clear();
            }

            ensemble.on_byte_end(byte_val);

            b4 = b3;
            b3 = b2;
            b2 = b1;
            b1 = byte_val;
            b6_ctx = (b6_ctx << 8) | (byte_val as u64);
            if byte_val.is_ascii_alphanumeric() {
                word_hash = (word_hash * 37 + byte_val as usize) & 0xFFFF;
            } else {
                word_hash = 0;
            }

            bytes_decompressed += 1;
        }

        if !out_chunk.is_empty() {
            writer.write_all(&out_chunk)?;
        }
        writer.flush()?;

        Ok(bytes_decompressed as u64)
    }
}"""

engine_start = code.find("pub struct ContextMixingEngine;")
engine_end = code.find("#[cfg(test)]", engine_start)
assert engine_start != -1 and engine_end != -1, "Could not find ContextMixingEngine block"
code = code[:engine_start] + new_engine + "\n\n" + code[engine_end:]

with open('zenith/src/context_mixer.rs', 'w', encoding='utf-8') as f:
    f.write(code)

print("Successfully written updated context_mixer.rs")
