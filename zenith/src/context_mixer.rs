use std::io::{self, Read, Write};

/// Pure Rust High-Ratio Context Mixing & Neural Logistic Regression Engine.
///
/// Implements the core architecture of the Large Text Compression Benchmark (LTCB) champions:
/// 1. Bit-Level Arithmetic Range Coder (carry-safe, 32-bit precision).
/// 2. Fixed-point Stretch & Squish (Sigmoid / Logit) non-linear activation tables.
/// 3. Multi-Model Ensemble with context hashes (Order-1, Order-2, Order-3, Word, and Match).
/// 4. Online Perceptron / Logistic Weight Mixer with Stochastic Gradient Descent (SGD).
/// 5. Adaptive Probability Map (APM) with piecewise linear interpolation.

pub const SCALE_BITS: u32 = 12;
pub const SCALE: u32 = 1 << SCALE_BITS; // 4096
pub const TOP: u32 = 1 << 24;

/// High-Precision Bit-Level Range Encoder and Decoder (Carry-free Mahoney/Knoll Algorithm).
pub struct BitRangeCoder {
    pub x1: u32,
    pub x2: u32,
    pub out: Vec<u8>,
}

impl BitRangeCoder {
    pub fn new_encoder() -> Self {
        Self {
            x1: 0,
            x2: 0xFFFFFFFF,
            out: Vec::with_capacity(1024 * 64),
        }
    }

    /// Encodes a single bit with probability p0 = P(bit == 0) in [1, 4095].
    #[inline(always)]
    pub fn encode_bit(&mut self, bit: u8, p0: u32) {
        debug_assert!(p0 >= 1 && p0 < SCALE);
        let xmid = self.x1 + (((self.x2 - self.x1) as u64 * p0 as u64) >> SCALE_BITS) as u32;

        if bit == 0 {
            self.x2 = xmid;
        } else {
            self.x1 = xmid + 1;
        }

        while ((self.x1 ^ self.x2) & 0xFF000000) == 0 {
            self.out.push((self.x2 >> 24) as u8);
            self.x1 <<= 8;
            self.x2 = (self.x2 << 8) | 0xFF;
        }
    }

    /// Flushes remaining bytes to terminate the bitstream.
    pub fn flush(&mut self) {
        while ((self.x1 ^ self.x2) & 0xFF000000) == 0 {
            self.out.push((self.x2 >> 24) as u8);
            self.x1 <<= 8;
            self.x2 = (self.x2 << 8) | 0xFF;
        }
        self.out.push((self.x2 >> 24) as u8);
    }
}

pub struct BitRangeDecoder<'a> {
    pub x1: u32,
    pub x2: u32,
    pub x: u32,
    pub input: &'a [u8],
    pub offset: usize,
}

impl<'a> BitRangeDecoder<'a> {
    pub fn new(input: &'a [u8]) -> Self {
        let mut x = 0u32;
        let mut offset = 0;
        for _ in 0..4 {
            let b = if offset < input.len() {
                let byte = input[offset] as u32;
                offset += 1;
                byte
            } else {
                0
            };
            x = (x << 8) | b;
        }
        Self {
            x1: 0,
            x2: 0xFFFFFFFF,
            x,
            input,
            offset,
        }
    }

    /// Decodes a single bit given probability p0 = P(bit == 0) in [1, 4095].
    #[inline(always)]
    pub fn decode_bit(&mut self, p0: u32) -> u8 {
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
            let next_byte = if self.offset < self.input.len() {
                let b = self.input[self.offset] as u32;
                self.offset += 1;
                b
            } else {
                0
            };
            self.x1 <<= 8;
            self.x2 = (self.x2 << 8) | 0xFF;
            self.x = (self.x << 8) | next_byte;
        }

        bit
    }
}

pub struct BitRangeCoderStream<W: Write> {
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


/// Fast Lookup Tables for Sigmoid (Squish) and Logit (Stretch).
pub struct MathTables {
    pub stretch: [i16; SCALE as usize],
    pub squish: [u16; 4096],
}

impl MathTables {
    pub fn init() -> Self {
        let mut stretch = [0i16; SCALE as usize];
        let mut squish = [0u16; 4096];

        // stretch(p) = ln(p / (SCALE - p)) * 256
        for p in 1..SCALE as usize {
            let p_f = p as f64 / SCALE as f64;
            let logit = (p_f / (1.0 - p_f)).ln();
            let val = (logit * 256.0).round();
            stretch[p] = val.clamp(-2047.0, 2047.0) as i16;
        }
        stretch[0] = -2048;

        // squish(x) = SCALE / (1 + exp(-x / 256))
        for x in 0..4096 {
            let x_f = (x as f64 - 2048.0) / 256.0;
            let sigmoid = 1.0 / (1.0 + (-x_f).exp());
            let p = (sigmoid * SCALE as f64).round();
            squish[x] = p.clamp(1.0, (SCALE - 1) as f64) as u16;
        }

        Self { stretch, squish }
    }

    #[inline(always)]
    pub fn get_stretch(&self, p: u32) -> i32 {
        let idx = (p as usize).min(SCALE as usize - 1);
        self.stretch[idx] as i32
    }

    #[inline(always)]
    pub fn get_squish(&self, dot: i32) -> u32 {
        let idx = ((dot + 2048).clamp(0, 4095)) as usize;
        self.squish[idx] as u32
    }
}

/// Adaptive Probability Map (APM) for non-linear calibration.
pub struct Apm {
    pub table: Vec<[u16; 33]>,
}

impl Apm {
    pub fn new(num_contexts: usize) -> Self {
        let mut table = vec![[0u16; 33]; num_contexts];
        for ctx in 0..num_contexts {
            for i in 0..33 {
                table[ctx][i] = ((i as u32 * SCALE) / 32).clamp(1, SCALE - 1) as u16;
            }
        }
        Self { table }
    }

    #[inline(always)]
    pub fn predict(&self, ctx: usize, p: u32) -> u32 {
        let p_clamped = p.clamp(1, SCALE - 1);
        let bin = (p_clamped * 32) >> SCALE_BITS;
        let frac = (p_clamped * 32) & (SCALE - 1);

        let c1 = self.table[ctx][bin as usize] as u32;
        let c2 = self.table[ctx][(bin + 1).min(32) as usize] as u32;

        // Linear interpolation
        let interp = ((SCALE - frac) * c1 + frac * c2) >> SCALE_BITS;
        interp.clamp(1, SCALE - 1)
    }

    #[inline(always)]
    pub fn update(&mut self, ctx: usize, p: u32, bit: u8, rate: u32) {
        let p_clamped = p.clamp(1, SCALE - 1);
        let bin = ((p_clamped * 32) >> SCALE_BITS) as usize;
        let target = if bit == 0 { SCALE } else { 0 };

        let curr = self.table[ctx][bin] as u32;
        let diff = (target as i32 - curr as i32) * (rate as i32) / 1024;
        self.table[ctx][bin] = (curr as i32 + diff).clamp(1, (SCALE - 1) as i32) as u16;
    }
}

/// Bounded rolling circular history buffer supporting both bounded power-of-two windows and unbounded mode.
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
            let prev_u32 = self.head[h];
            if prev_u32 != 0 {
                let delta = (pos as u32).wrapping_sub(prev_u32) as usize;
                if delta <= hist.window_size && delta >= 4 && delta <= pos {
                    let prev = pos - delta;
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
}

/// Structural XML / Bracket Matching Context Predictor.
pub struct BracketModel {
    pub in_tag: bool,
    pub tag_depth: u32,
    pub quote_char: u8,
    pub stats: Vec<[u16; 2]>,
}

impl BracketModel {
    pub fn new() -> Self {
        Self {
            in_tag: false,
            tag_depth: 0,
            quote_char: 0,
            stats: vec![[1, 1]; 4096],
        }
    }

    #[inline(always)]
    pub fn get_context(&self, c0: usize) -> usize {
        let tag_flag = if self.in_tag { 1 } else { 0 };
        let quote_flag = if self.quote_char != 0 { 1 } else { 0 };
        let depth_capped = (self.tag_depth.min(3) as usize) & 3;
        let ctx = (tag_flag << 9) | (quote_flag << 8) | (depth_capped << 6) | (c0 & 0x3F);
        ctx % self.stats.len()
    }

    #[inline(always)]
    pub fn predict(&self, c0: usize) -> u32 {
        let ctx = self.get_context(c0);
        let s = &self.stats[ctx];
        ((s[0] as u32 * SCALE) / (s[0] + s[1]) as u32).clamp(1, SCALE - 1)
    }

    #[inline(always)]
    pub fn update(&mut self, c0: usize, bit: u8) {
        let ctx = self.get_context(c0);
        let s = &mut self.stats[ctx];
        let idx = bit as usize;
        s[idx] = (s[idx] + 1).min(4000);
        if s[0] + s[1] > 2048 {
            s[0] = (s[0] >> 1) + 1;
            s[1] = (s[1] >> 1) + 1;
        }
    }

    #[inline(always)]
    pub fn on_byte(&mut self, byte: u8) {
        match byte {
            b'<' => { self.in_tag = true; self.tag_depth += 1; }
            b'>' => { self.in_tag = false; self.tag_depth = self.tag_depth.saturating_sub(1); }
            b'[' => { self.tag_depth += 1; }
            b']' => { self.tag_depth = self.tag_depth.saturating_sub(1); }
            b'{' => { self.tag_depth += 1; }
            b'}' => { self.tag_depth = self.tag_depth.saturating_sub(1); }
            b'"' => {
                if self.quote_char == b'"' {
                    self.quote_char = 0;
                } else if self.quote_char == 0 {
                    self.quote_char = b'"';
                }
            }
            _ => {}
        }
    }
}

/// Non-Local Retrieval-Conditioned Prediction Model (RCPP).
/// Tracks long-range historical occurrences (K >= 16 bytes) across decoded history.
pub struct RcppModel {
    pub head: Vec<[u32; 2]>,      // Short/single head mapping K-mer hash -> [previous_prior, last_seen] (1-based offsets)
    pub head_long: Vec<[u32; 2]>, // Long head mapping K_long hash -> [previous_prior, last_seen] for H-RCPP
    pub head_2way: Vec<[u32; 4]>, // 2-way set-associative table: 262,144 sets x 4 slots (4.00 MiB)
    pub head_4way: Vec<[u32; 8]>, // 4-way set-associative table: 131,072 sets x 8 slots (4.00 MiB)
    pub head_skewed: Vec<[u32; 4]>, // 2-choice skewed associative table: 262,144 sets x 4 slots (4.00 MiB)
    pub match_pos: usize,         // Current historical position
    pub match_len: usize,         // Current exact match length
    pub expected_byte: u8,        // Continuation byte predicted at match_pos + match_len
    pub conf_factor: u32,         // Scaling factor for confidence (or short head confidence)
    pub conf_factor_long: u32,    // Scaling factor for long matches (match_len >= 12)
    pub min_match_len: usize,     // Minimum length K for retrieval (default 16, or 8, 10, 12)
    pub hrccp_enabled: bool,      // Hierarchical dual-head mode (equal total memory)
    pub urcpp_enabled: bool,      // Unified stratified retrieval mode (slot 0 = Long K=12, slot 1 = Short K=6)
    pub vr_enabled: bool,         // Value-Ranked Utility Eviction mode (4-bit packed utility hysteresis)
    pub is_2way: bool,            // 2-way set-associative multi-timescale mode under strict 4.00 MiB memory parity
    pub assoc_mode: u8,           // Associativity mode: 1 = 1-way, 2 = 2-way, 4 = 4-way, 5 = 2-choice skewed
}

#[inline(always)]
fn hash_kmer_skewed_b(hist: &CircularHistory, start: usize, len: usize) -> u64 {
    let mut h: u64 = 0x517CC1B727220A95;
    for i in 0..len {
        h ^= hist.get(start + i) as u64;
        h = h.rotate_left(5).wrapping_mul(0x27D4EB2F165667C5);
    }
    h
}

impl RcppModel {
    pub fn new(table_size: usize, conf_factor: u32, conf_factor_long: u32, min_match_len: usize, hrccp_enabled: bool, urcpp_enabled: bool, vr_enabled: bool, is_2way: bool, assoc_mode: u8) -> Self {
        let k = if min_match_len < 4 { 16 } else { min_match_len };
        let (s_size, l_size) = if hrccp_enabled && !urcpp_enabled {
            (table_size / 2, table_size / 2)
        } else {
            (table_size, 0)
        };
        let c_long = if conf_factor_long == 0 { conf_factor } else { conf_factor_long };
        
        let eff_mode = if assoc_mode == 0 {
            if is_2way { 2 } else { 1 }
        } else {
            assoc_mode
        };

        let (head_1way, head_2way, head_4way, head_skewed) = match eff_mode {
            4 => (Vec::new(), Vec::new(), vec![[0u32; 8]; table_size / 4], Vec::new()),
            5 => (Vec::new(), Vec::new(), Vec::new(), vec![[0u32; 4]; table_size / 2]),
            1 => (vec![[0u32; 2]; s_size], Vec::new(), Vec::new(), Vec::new()),
            _ => (Vec::new(), vec![[0u32; 4]; table_size / 2], Vec::new(), Vec::new()),
        };

        Self {
            head: head_1way,
            head_long: if l_size > 0 { vec![[0u32; 2]; l_size] } else { Vec::new() },
            head_2way,
            head_4way,
            head_skewed,
            match_pos: 0,
            match_len: 0,
            expected_byte: 0,
            conf_factor,
            conf_factor_long: c_long,
            min_match_len: k,
            hrccp_enabled: hrccp_enabled && !urcpp_enabled,
            urcpp_enabled,
            vr_enabled,
            is_2way: eff_mode == 2,
            assoc_mode: eff_mode,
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
            if self.assoc_mode == 4 && self.urcpp_enabled {
                let mut found = false;
                // Priority 1: Check Long head (slots [0..4]) via 131k sets
                if pos >= 12 {
                    let curr_start = pos - 12;
                    let mut h: u64 = 0xCBF29CE484222325;
                    for i in 0..12 {
                        h ^= hist.get(curr_start + i) as u64;
                        h = h.wrapping_mul(0x100000001B3);
                    }
                    let idx = (h as usize) & (self.head_4way.len() - 1);
                    let mut best_cand = 0u32;
                    let mut best_way = 0usize;
                    let mut best_util = 0u32;
                    for way in 0..4 {
                        let c = self.head_4way[idx][way];
                        if c != 0 {
                            let c_pos = (c as usize) & 0x0FFFFFFF;
                            let delta = curr_start.wrapping_sub(c_pos) & 0x0FFFFFFF;
                            if delta > 0 && delta <= hist.window_size && delta <= curr_start {
                                let c_start = curr_start - delta;
                                if hist.is_range_valid(c_start, 13) {
                                    let mut matched = true;
                                    for i in 0..12 {
                                        if hist.get(c_start + i) != hist.get(curr_start + i) {
                                            matched = false;
                                            break;
                                        }
                                    }
                                    if matched {
                                        let util = (c >> 28) & 0x0F;
                                        if !found || util >= best_util {
                                            best_cand = c;
                                            best_way = way;
                                            best_util = util;
                                            self.match_pos = c_start + 12;
                                            self.expected_byte = hist.get(self.match_pos);
                                            self.match_len = 12;
                                            found = true;
                                        }
                                    }
                                }
                            }
                        }
                    }
                    if found && self.vr_enabled {
                        let new_util = best_util.saturating_add(2).min(15);
                        self.head_4way[idx][best_way] = (new_util << 28) | (best_cand & 0x0FFFFFFF);
                    }
                }

                // Priority 2: Check Short head (slots [4..8]) via 131k sets
                if !found && pos >= k {
                    let curr_start = pos - k;
                    let mut h: u64 = 0xCBF29CE484222325;
                    for i in 0..k {
                        h ^= hist.get(curr_start + i) as u64;
                        h = h.wrapping_mul(0x100000001B3);
                    }
                    let idx = (h as usize) & (self.head_4way.len() - 1);
                    let mut best_cand = 0u32;
                    let mut best_way = 4usize;
                    let mut best_util = 0u32;
                    for way in 4..8 {
                        let c = self.head_4way[idx][way];
                        if c != 0 {
                            let c_pos = (c as usize) & 0x0FFFFFFF;
                            let delta = curr_start.wrapping_sub(c_pos) & 0x0FFFFFFF;
                            if delta > 0 && delta <= hist.window_size && delta <= curr_start {
                                let c_start = curr_start - delta;
                                if hist.is_range_valid(c_start, k + 1) {
                                    let mut matched = true;
                                    for i in 0..k {
                                        if hist.get(c_start + i) != hist.get(curr_start + i) {
                                            matched = false;
                                            break;
                                        }
                                    }
                                    if matched {
                                        let util = (c >> 28) & 0x0F;
                                        if !found || util >= best_util {
                                            best_cand = c;
                                            best_way = way;
                                            best_util = util;
                                            self.match_pos = c_start + k;
                                            self.expected_byte = hist.get(self.match_pos);
                                            self.match_len = k;
                                            found = true;
                                        }
                                    }
                                }
                            }
                        }
                    }
                    if found && self.vr_enabled {
                        let new_util = best_util.saturating_add(2).min(15);
                        self.head_4way[idx][best_way] = (new_util << 28) | (best_cand & 0x0FFFFFFF);
                    }
                }
            } else if self.assoc_mode == 5 && self.urcpp_enabled {
                let mut found = false;
                let mask = self.head_skewed.len() - 1;
                // Priority 1: Check Long head (slots [0] and [1] across skewed indices)
                if pos >= 12 {
                    let curr_start = pos - 12;
                    let mut ha: u64 = 0xCBF29CE484222325;
                    for i in 0..12 {
                        ha ^= hist.get(curr_start + i) as u64;
                        ha = ha.wrapping_mul(0x100000001B3);
                    }
                    let hb = hash_kmer_skewed_b(hist, curr_start, 12);
                    let idx_a = (ha as usize) & mask;
                    let idx_b = (hb as usize) & mask;

                    let mut best_cand = 0u32;
                    let mut best_idx = 0usize;
                    let mut best_slot = 0usize;
                    let mut best_util = 0u32;

                    let ways = [(idx_a, 0usize), (idx_b, 1usize)];
                    for &(idx, slot) in &ways {
                        let c = self.head_skewed[idx][slot];
                        if c != 0 {
                            let c_pos = (c as usize) & 0x0FFFFFFF;
                            let delta = curr_start.wrapping_sub(c_pos) & 0x0FFFFFFF;
                            if delta > 0 && delta <= hist.window_size && delta <= curr_start {
                                let c_start = curr_start - delta;
                                if hist.is_range_valid(c_start, 13) {
                                    let mut matched = true;
                                    for i in 0..12 {
                                        if hist.get(c_start + i) != hist.get(curr_start + i) {
                                            matched = false;
                                            break;
                                        }
                                    }
                                    if matched {
                                        let util = (c >> 28) & 0x0F;
                                        if !found || util >= best_util {
                                            best_cand = c;
                                            best_idx = idx;
                                            best_slot = slot;
                                            best_util = util;
                                            self.match_pos = c_start + 12;
                                            self.expected_byte = hist.get(self.match_pos);
                                            self.match_len = 12;
                                            found = true;
                                        }
                                    }
                                }
                            }
                        }
                    }
                    if found && self.vr_enabled {
                        let new_util = best_util.saturating_add(2).min(15);
                        self.head_skewed[best_idx][best_slot] = (new_util << 28) | (best_cand & 0x0FFFFFFF);
                    }
                }

                // Priority 2: Check Short head (slots [2] and [3] across skewed indices)
                if !found && pos >= k {
                    let curr_start = pos - k;
                    let mut ha: u64 = 0xCBF29CE484222325;
                    for i in 0..k {
                        ha ^= hist.get(curr_start + i) as u64;
                        ha = ha.wrapping_mul(0x100000001B3);
                    }
                    let hb = hash_kmer_skewed_b(hist, curr_start, k);
                    let idx_a = (ha as usize) & mask;
                    let idx_b = (hb as usize) & mask;

                    let mut best_cand = 0u32;
                    let mut best_idx = 0usize;
                    let mut best_slot = 2usize;
                    let mut best_util = 0u32;

                    let ways = [(idx_a, 2usize), (idx_b, 3usize)];
                    for &(idx, slot) in &ways {
                        let c = self.head_skewed[idx][slot];
                        if c != 0 {
                            let c_pos = (c as usize) & 0x0FFFFFFF;
                            let delta = curr_start.wrapping_sub(c_pos) & 0x0FFFFFFF;
                            if delta > 0 && delta <= hist.window_size && delta <= curr_start {
                                let c_start = curr_start - delta;
                                if hist.is_range_valid(c_start, k + 1) {
                                    let mut matched = true;
                                    for i in 0..k {
                                        if hist.get(c_start + i) != hist.get(curr_start + i) {
                                            matched = false;
                                            break;
                                        }
                                    }
                                    if matched {
                                        let util = (c >> 28) & 0x0F;
                                        if !found || util >= best_util {
                                            best_cand = c;
                                            best_idx = idx;
                                            best_slot = slot;
                                            best_util = util;
                                            self.match_pos = c_start + k;
                                            self.expected_byte = hist.get(self.match_pos);
                                            self.match_len = k;
                                            found = true;
                                        }
                                    }
                                }
                            }
                        }
                    }
                    if found && self.vr_enabled {
                        let new_util = best_util.saturating_add(2).min(15);
                        self.head_skewed[best_idx][best_slot] = (new_util << 28) | (best_cand & 0x0FFFFFFF);
                    }
                }
            } else if self.is_2way && self.urcpp_enabled {
                let mut found = false;
                // Priority 1: Check Long head (slots [0] and [1]) via 262k sets
                if pos >= 12 {
                    let curr_start = pos - 12;
                    let mut h: u64 = 0xCBF29CE484222325;
                    for i in 0..12 {
                        h ^= hist.get(curr_start + i) as u64;
                        h = h.wrapping_mul(0x100000001B3);
                    }
                    let idx = (h as usize) & (self.head_2way.len() - 1);
                    let mut best_cand = 0u32;
                    let mut best_way = 0usize;
                    let mut best_util = 0u32;
                    for way in 0..2 {
                        let c = self.head_2way[idx][way];
                        if c != 0 {
                            let c_pos = (c as usize) & 0x0FFFFFFF;
                            let delta = curr_start.wrapping_sub(c_pos) & 0x0FFFFFFF;
                            if delta > 0 && delta <= hist.window_size && delta <= curr_start {
                                let c_start = curr_start - delta;
                                if hist.is_range_valid(c_start, 13) {
                                    let mut matched = true;
                                    for i in 0..12 {
                                        if hist.get(c_start + i) != hist.get(curr_start + i) {
                                            matched = false;
                                            break;
                                        }
                                    }
                                    if matched {
                                        let util = (c >> 28) & 0x0F;
                                        if !found || util >= best_util {
                                            best_cand = c;
                                            best_way = way;
                                            best_util = util;
                                            self.match_pos = c_start + 12;
                                            self.expected_byte = hist.get(self.match_pos);
                                            self.match_len = 12;
                                            found = true;
                                        }
                                    }
                                }
                            }
                        }
                    }
                    if found && self.vr_enabled {
                        let new_util = best_util.saturating_add(2).min(15);
                        self.head_2way[idx][best_way] = (new_util << 28) | (best_cand & 0x0FFFFFFF);
                    }
                }

                // Priority 2: Check Short head (slots [2] and [3]) via 262k sets
                if !found && pos >= k {
                    let curr_start = pos - k;
                    let mut h: u64 = 0xCBF29CE484222325;
                    for i in 0..k {
                        h ^= hist.get(curr_start + i) as u64;
                        h = h.wrapping_mul(0x100000001B3);
                    }
                    let idx = (h as usize) & (self.head_2way.len() - 1);
                    let mut best_cand = 0u32;
                    let mut best_way = 2usize;
                    let mut best_util = 0u32;
                    for way in 2..4 {
                        let c = self.head_2way[idx][way];
                        if c != 0 {
                            let c_pos = (c as usize) & 0x0FFFFFFF;
                            let delta = curr_start.wrapping_sub(c_pos) & 0x0FFFFFFF;
                            if delta > 0 && delta <= hist.window_size && delta <= curr_start {
                                let c_start = curr_start - delta;
                                if hist.is_range_valid(c_start, k + 1) {
                                    let mut matched = true;
                                    for i in 0..k {
                                        if hist.get(c_start + i) != hist.get(curr_start + i) {
                                            matched = false;
                                            break;
                                        }
                                    }
                                    if matched {
                                        let util = (c >> 28) & 0x0F;
                                        if !found || util >= best_util {
                                            best_cand = c;
                                            best_way = way;
                                            best_util = util;
                                            self.match_pos = c_start + k;
                                            self.expected_byte = hist.get(self.match_pos);
                                            self.match_len = k;
                                            found = true;
                                        }
                                    }
                                }
                            }
                        }
                    }
                    if found && self.vr_enabled {
                        let new_util = best_util.saturating_add(2).min(15);
                        self.head_2way[idx][best_way] = (new_util << 28) | (best_cand & 0x0FFFFFFF);
                    }
                }
            } else if self.urcpp_enabled {
                let mut found = false;
                // Priority 1: Check long-range head (K=12) via slot [0] in 524k table
                if pos >= 12 {
                    let curr_start = pos - 12;
                    let mut h: u64 = 0xCBF29CE484222325;
                    for i in 0..12 {
                        h ^= hist.get(curr_start + i) as u64;
                        h = h.wrapping_mul(0x100000001B3);
                    }
                    let idx = (h as usize) & (self.head.len() - 1);
                    let c = self.head[idx][0];
                    if c != 0 {
                        let c_pos = (c as usize) & 0x0FFFFFFF;
                        let delta = curr_start.wrapping_sub(c_pos) & 0x0FFFFFFF;
                        if delta > 0 && delta <= hist.window_size && delta <= curr_start {
                            let c_start = curr_start - delta;
                            if hist.is_range_valid(c_start, 13) {
                                let mut matched = true;
                                for i in 0..12 {
                                    if hist.get(c_start + i) != hist.get(curr_start + i) {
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
                }

                // Priority 2: Check short-range head (K=k, e.g. 6) via slot [1] in 524k table
                if !found && pos >= k {
                    let curr_start = pos - k;
                    let mut h: u64 = 0xCBF29CE484222325;
                    for i in 0..k {
                        h ^= hist.get(curr_start + i) as u64;
                        h = h.wrapping_mul(0x100000001B3);
                    }
                    let idx = (h as usize) & (self.head.len() - 1);
                    let c = self.head[idx][1];
                    if c != 0 {
                        let c_pos = (c as usize) & 0x0FFFFFFF;
                        let delta = curr_start.wrapping_sub(c_pos) & 0x0FFFFFFF;
                        if delta > 0 && delta <= hist.window_size && delta <= curr_start {
                            let c_start = curr_start - delta;
                            if hist.is_range_valid(c_start, k + 1) {
                                let mut matched = true;
                                for i in 0..k {
                                    if hist.get(c_start + i) != hist.get(curr_start + i) {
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

        if self.assoc_mode == 4 && self.urcpp_enabled {
            // 4-Way set-associative insertion for Long head (slots [0..4])
            if pos >= 12 {
                let curr_start = pos - 12;
                let c_pos = (curr_start as u32) & 0x0FFFFFFF;
                let mut h: u64 = 0xCBF29CE484222325;
                for i in 0..12 {
                    h ^= hist.get(curr_start + i) as u64;
                    h = h.wrapping_mul(0x100000001B3);
                }
                let idx = (h as usize) & (self.head_4way.len() - 1);

                let mut matched_way = None;
                for way in 0..4 {
                    let c = self.head_4way[idx][way];
                    if c != 0 {
                        let c_old_pos = (c as usize) & 0x0FFFFFFF;
                        let delta = curr_start.wrapping_sub(c_old_pos) & 0x0FFFFFFF;
                        if delta > 0 && delta <= hist.window_size && delta <= curr_start {
                            let start = curr_start - delta;
                            if hist.is_range_valid(start, 12) {
                                let mut same = true;
                                for i in 0..12 {
                                    if hist.get(start + i) != hist.get(curr_start + i) {
                                        same = false;
                                        break;
                                    }
                                }
                                if same {
                                    matched_way = Some(way);
                                    break;
                                }
                            }
                        }
                    }
                }

                if let Some(way) = matched_way {
                    let old = self.head_4way[idx][way];
                    let util = (old >> 28) & 0x0F;
                    let new_util = util.saturating_add(1).min(15);
                    self.head_4way[idx][way] = (new_util << 28) | c_pos;
                } else {
                    let mut empty_or_expired = None;
                    let mut min_util = 16u32;
                    let mut victim_way = 0usize;

                    for way in 0..4 {
                        let c = self.head_4way[idx][way];
                        if c == 0 {
                            empty_or_expired = Some(way);
                            break;
                        }
                        let delta = curr_start.wrapping_sub((c as usize) & 0x0FFFFFFF) & 0x0FFFFFFF;
                        let valid = delta > 0 && delta <= hist.window_size && delta <= curr_start && hist.is_range_valid(curr_start - delta, 12);
                        if !valid {
                            empty_or_expired = Some(way);
                            break;
                        }
                        let u = (c >> 28) & 0x0F;
                        if u < min_util {
                            min_util = u;
                            victim_way = way;
                        }
                    }

                    if let Some(way) = empty_or_expired {
                        self.head_4way[idx][way] = (1 << 28) | c_pos;
                    } else {
                        let victim_c = self.head_4way[idx][victim_way];
                        let victim_u = (victim_c >> 28) & 0x0F;
                        if victim_u <= 1 {
                            self.head_4way[idx][victim_way] = (1 << 28) | c_pos;
                        } else {
                            self.head_4way[idx][victim_way] = ((victim_u - 1) << 28) | (victim_c & 0x0FFFFFFF);
                        }
                    }
                }
            }

            // 4-Way set-associative insertion for Short head (slots [4..8])
            if pos >= k {
                let curr_start = pos - k;
                let c_pos = (curr_start as u32) & 0x0FFFFFFF;
                let mut h: u64 = 0xCBF29CE484222325;
                for i in 0..k {
                    h ^= hist.get(curr_start + i) as u64;
                    h = h.wrapping_mul(0x100000001B3);
                }
                let idx = (h as usize) & (self.head_4way.len() - 1);

                let mut matched_way = None;
                for way in 4..8 {
                    let c = self.head_4way[idx][way];
                    if c != 0 {
                        let c_old_pos = (c as usize) & 0x0FFFFFFF;
                        let delta = curr_start.wrapping_sub(c_old_pos) & 0x0FFFFFFF;
                        if delta > 0 && delta <= hist.window_size && delta <= curr_start {
                            let start = curr_start - delta;
                            if hist.is_range_valid(start, k) {
                                let mut same = true;
                                for i in 0..k {
                                    if hist.get(start + i) != hist.get(curr_start + i) {
                                        same = false;
                                        break;
                                    }
                                }
                                if same {
                                    matched_way = Some(way);
                                    break;
                                }
                            }
                        }
                    }
                }

                if let Some(way) = matched_way {
                    let old = self.head_4way[idx][way];
                    let util = (old >> 28) & 0x0F;
                    let new_util = util.saturating_add(1).min(15);
                    self.head_4way[idx][way] = (new_util << 28) | c_pos;
                } else {
                    let mut empty_or_expired = None;
                    let mut min_util = 16u32;
                    let mut victim_way = 4usize;

                    for way in 4..8 {
                        let c = self.head_4way[idx][way];
                        if c == 0 {
                            empty_or_expired = Some(way);
                            break;
                        }
                        let delta = curr_start.wrapping_sub((c as usize) & 0x0FFFFFFF) & 0x0FFFFFFF;
                        let valid = delta > 0 && delta <= hist.window_size && delta <= curr_start && hist.is_range_valid(curr_start - delta, k);
                        if !valid {
                            empty_or_expired = Some(way);
                            break;
                        }
                        let u = (c >> 28) & 0x0F;
                        if u < min_util {
                            min_util = u;
                            victim_way = way;
                        }
                    }

                    if let Some(way) = empty_or_expired {
                        self.head_4way[idx][way] = (1 << 28) | c_pos;
                    } else {
                        let victim_c = self.head_4way[idx][victim_way];
                        let victim_u = (victim_c >> 28) & 0x0F;
                        if victim_u <= 1 {
                            self.head_4way[idx][victim_way] = (1 << 28) | c_pos;
                        } else {
                            self.head_4way[idx][victim_way] = ((victim_u - 1) << 28) | (victim_c & 0x0FFFFFFF);
                        }
                    }
                }
            }
        } else if self.assoc_mode == 5 && self.urcpp_enabled {
            let mask = self.head_skewed.len() - 1;
            // 2-Choice Skewed insertion for Long head (slots [0] and [1])
            if pos >= 12 {
                let curr_start = pos - 12;
                let c_pos = (curr_start as u32) & 0x0FFFFFFF;
                let mut ha: u64 = 0xCBF29CE484222325;
                for i in 0..12 {
                    ha ^= hist.get(curr_start + i) as u64;
                    ha = ha.wrapping_mul(0x100000001B3);
                }
                let hb = hash_kmer_skewed_b(hist, curr_start, 12);
                let idx_a = (ha as usize) & mask;
                let idx_b = (hb as usize) & mask;
                let c0 = self.head_skewed[idx_a][0];
                let c1 = self.head_skewed[idx_b][1];

                let mut matched_way = None;
                for &(idx, slot, c) in &[(idx_a, 0usize, c0), (idx_b, 1usize, c1)] {
                    if c != 0 {
                        let c_old_pos = (c as usize) & 0x0FFFFFFF;
                        let delta = curr_start.wrapping_sub(c_old_pos) & 0x0FFFFFFF;
                        if delta > 0 && delta <= hist.window_size && delta <= curr_start {
                            let start = curr_start - delta;
                            if hist.is_range_valid(start, 12) {
                                let mut same = true;
                                for i in 0..12 {
                                    if hist.get(start + i) != hist.get(curr_start + i) {
                                        same = false;
                                        break;
                                    }
                                }
                                if same {
                                    matched_way = Some((idx, slot, c));
                                    break;
                                }
                            }
                        }
                    }
                }

                if let Some((idx, slot, old)) = matched_way {
                    let util = (old >> 28) & 0x0F;
                    let new_util = util.saturating_add(1).min(15);
                    self.head_skewed[idx][slot] = (new_util << 28) | c_pos;
                } else {
                    let s0_valid = if c0 != 0 {
                        let delta0 = curr_start.wrapping_sub((c0 as usize) & 0x0FFFFFFF) & 0x0FFFFFFF;
                        delta0 > 0 && delta0 <= hist.window_size && delta0 <= curr_start && hist.is_range_valid(curr_start - delta0, 12)
                    } else { false };
                    let s1_valid = if c1 != 0 {
                        let delta1 = curr_start.wrapping_sub((c1 as usize) & 0x0FFFFFFF) & 0x0FFFFFFF;
                        delta1 > 0 && delta1 <= hist.window_size && delta1 <= curr_start && hist.is_range_valid(curr_start - delta1, 12)
                    } else { false };

                    if !s0_valid {
                        self.head_skewed[idx_a][0] = (1 << 28) | c_pos;
                    } else if !s1_valid {
                        self.head_skewed[idx_b][1] = (1 << 28) | c_pos;
                    } else {
                        let u0 = (c0 >> 28) & 0x0F;
                        let u1 = (c1 >> 28) & 0x0F;
                        let (victim_idx, victim_slot, victim_c, victim_u) = if u0 <= u1 {
                            (idx_a, 0usize, c0, u0)
                        } else {
                            (idx_b, 1usize, c1, u1)
                        };
                        if victim_u <= 1 {
                            self.head_skewed[victim_idx][victim_slot] = (1 << 28) | c_pos;
                        } else {
                            self.head_skewed[victim_idx][victim_slot] = ((victim_u - 1) << 28) | (victim_c & 0x0FFFFFFF);
                        }
                    }
                }
            }

            // 2-Choice Skewed insertion for Short head (slots [2] and [3])
            if pos >= k {
                let curr_start = pos - k;
                let c_pos = (curr_start as u32) & 0x0FFFFFFF;
                let mut ha: u64 = 0xCBF29CE484222325;
                for i in 0..k {
                    ha ^= hist.get(curr_start + i) as u64;
                    ha = ha.wrapping_mul(0x100000001B3);
                }
                let hb = hash_kmer_skewed_b(hist, curr_start, k);
                let idx_a = (ha as usize) & mask;
                let idx_b = (hb as usize) & mask;
                let c2 = self.head_skewed[idx_a][2];
                let c3 = self.head_skewed[idx_b][3];

                let mut matched_way = None;
                for &(idx, slot, c) in &[(idx_a, 2usize, c2), (idx_b, 3usize, c3)] {
                    if c != 0 {
                        let c_old_pos = (c as usize) & 0x0FFFFFFF;
                        let delta = curr_start.wrapping_sub(c_old_pos) & 0x0FFFFFFF;
                        if delta > 0 && delta <= hist.window_size && delta <= curr_start {
                            let start = curr_start - delta;
                            if hist.is_range_valid(start, k) {
                                let mut same = true;
                                for i in 0..k {
                                    if hist.get(start + i) != hist.get(curr_start + i) {
                                        same = false;
                                        break;
                                    }
                                }
                                if same {
                                    matched_way = Some((idx, slot, c));
                                    break;
                                }
                            }
                        }
                    }
                }

                if let Some((idx, slot, old)) = matched_way {
                    let util = (old >> 28) & 0x0F;
                    let new_util = util.saturating_add(1).min(15);
                    self.head_skewed[idx][slot] = (new_util << 28) | c_pos;
                } else {
                    let s2_valid = if c2 != 0 {
                        let delta2 = curr_start.wrapping_sub((c2 as usize) & 0x0FFFFFFF) & 0x0FFFFFFF;
                        delta2 > 0 && delta2 <= hist.window_size && delta2 <= curr_start && hist.is_range_valid(curr_start - delta2, k)
                    } else { false };
                    let s3_valid = if c3 != 0 {
                        let delta3 = curr_start.wrapping_sub((c3 as usize) & 0x0FFFFFFF) & 0x0FFFFFFF;
                        delta3 > 0 && delta3 <= hist.window_size && delta3 <= curr_start && hist.is_range_valid(curr_start - delta3, k)
                    } else { false };

                    if !s2_valid {
                        self.head_skewed[idx_a][2] = (1 << 28) | c_pos;
                    } else if !s3_valid {
                        self.head_skewed[idx_b][3] = (1 << 28) | c_pos;
                    } else {
                        let u2 = (c2 >> 28) & 0x0F;
                        let u3 = (c3 >> 28) & 0x0F;
                        let (victim_idx, victim_slot, victim_c, victim_u) = if u2 <= u3 {
                            (idx_a, 2usize, c2, u2)
                        } else {
                            (idx_b, 3usize, c3, u3)
                        };
                        if victim_u <= 1 {
                            self.head_skewed[victim_idx][victim_slot] = (1 << 28) | c_pos;
                        } else {
                            self.head_skewed[victim_idx][victim_slot] = ((victim_u - 1) << 28) | (victim_c & 0x0FFFFFFF);
                        }
                    }
                }
            }
        } else if self.is_2way && self.urcpp_enabled {
            // 2-Way set-associative insertion for Long head (slots [0] and [1])
            if pos >= 12 {
                let curr_start = pos - 12;
                let c_pos = (curr_start as u32) & 0x0FFFFFFF;
                let mut h: u64 = 0xCBF29CE484222325;
                for i in 0..12 {
                    h ^= hist.get(curr_start + i) as u64;
                    h = h.wrapping_mul(0x100000001B3);
                }
                let idx = (h as usize) & (self.head_2way.len() - 1);
                let c0 = self.head_2way[idx][0];
                let c1 = self.head_2way[idx][1];

                let mut matched_way = None;
                for way in 0..2 {
                    let c = self.head_2way[idx][way];
                    if c != 0 {
                        let c_old_pos = (c as usize) & 0x0FFFFFFF;
                        let delta = curr_start.wrapping_sub(c_old_pos) & 0x0FFFFFFF;
                        if delta > 0 && delta <= hist.window_size && delta <= curr_start {
                            let start = curr_start - delta;
                            if hist.is_range_valid(start, 12) {
                                let mut same = true;
                                for i in 0..12 {
                                    if hist.get(start + i) != hist.get(curr_start + i) {
                                        same = false;
                                        break;
                                    }
                                }
                                if same {
                                    matched_way = Some(way);
                                    break;
                                }
                            }
                        }
                    }
                }

                if let Some(way) = matched_way {
                    let old = self.head_2way[idx][way];
                    let util = (old >> 28) & 0x0F;
                    let new_util = util.saturating_add(1).min(15);
                    self.head_2way[idx][way] = (new_util << 28) | c_pos;
                } else {
                    let s0_valid = if c0 != 0 {
                        let delta0 = curr_start.wrapping_sub((c0 as usize) & 0x0FFFFFFF) & 0x0FFFFFFF;
                        delta0 > 0 && delta0 <= hist.window_size && delta0 <= curr_start && hist.is_range_valid(curr_start - delta0, 12)
                    } else { false };
                    let s1_valid = if c1 != 0 {
                        let delta1 = curr_start.wrapping_sub((c1 as usize) & 0x0FFFFFFF) & 0x0FFFFFFF;
                        delta1 > 0 && delta1 <= hist.window_size && delta1 <= curr_start && hist.is_range_valid(curr_start - delta1, 12)
                    } else { false };

                    if !s0_valid {
                        self.head_2way[idx][0] = (1 << 28) | c_pos;
                    } else if !s1_valid {
                        self.head_2way[idx][1] = (1 << 28) | c_pos;
                    } else {
                        let u0 = (c0 >> 28) & 0x0F;
                        let u1 = (c1 >> 28) & 0x0F;
                        let victim = if u0 <= u1 { 0 } else { 1 };
                        let victim_u = if victim == 0 { u0 } else { u1 };
                        let victim_c = if victim == 0 { c0 } else { c1 };
                        if victim_u <= 1 {
                            self.head_2way[idx][victim] = (1 << 28) | c_pos;
                        } else {
                            self.head_2way[idx][victim] = ((victim_u - 1) << 28) | (victim_c & 0x0FFFFFFF);
                        }
                    }
                }
            }

            // 2-Way set-associative insertion for Short head (slots [2] and [3])
            if pos >= k {
                let curr_start = pos - k;
                let c_pos = (curr_start as u32) & 0x0FFFFFFF;
                let mut h: u64 = 0xCBF29CE484222325;
                for i in 0..k {
                    h ^= hist.get(curr_start + i) as u64;
                    h = h.wrapping_mul(0x100000001B3);
                }
                let idx = (h as usize) & (self.head_2way.len() - 1);
                let c2 = self.head_2way[idx][2];
                let c3 = self.head_2way[idx][3];

                let mut matched_way = None;
                for way in 2..4 {
                    let c = self.head_2way[idx][way];
                    if c != 0 {
                        let c_old_pos = (c as usize) & 0x0FFFFFFF;
                        let delta = curr_start.wrapping_sub(c_old_pos) & 0x0FFFFFFF;
                        if delta > 0 && delta <= hist.window_size && delta <= curr_start {
                            let start = curr_start - delta;
                            if hist.is_range_valid(start, k) {
                                let mut same = true;
                                for i in 0..k {
                                    if hist.get(start + i) != hist.get(curr_start + i) {
                                        same = false;
                                        break;
                                    }
                                }
                                if same {
                                    matched_way = Some(way);
                                    break;
                                }
                            }
                        }
                    }
                }

                if let Some(way) = matched_way {
                    let old = self.head_2way[idx][way];
                    let util = (old >> 28) & 0x0F;
                    let new_util = util.saturating_add(1).min(15);
                    self.head_2way[idx][way] = (new_util << 28) | c_pos;
                } else {
                    let s2_valid = if c2 != 0 {
                        let delta2 = curr_start.wrapping_sub((c2 as usize) & 0x0FFFFFFF) & 0x0FFFFFFF;
                        delta2 > 0 && delta2 <= hist.window_size && delta2 <= curr_start && hist.is_range_valid(curr_start - delta2, k)
                    } else { false };
                    let s3_valid = if c3 != 0 {
                        let delta3 = curr_start.wrapping_sub((c3 as usize) & 0x0FFFFFFF) & 0x0FFFFFFF;
                        delta3 > 0 && delta3 <= hist.window_size && delta3 <= curr_start && hist.is_range_valid(curr_start - delta3, k)
                    } else { false };

                    if !s2_valid {
                        self.head_2way[idx][2] = (1 << 28) | c_pos;
                    } else if !s3_valid {
                        self.head_2way[idx][3] = (1 << 28) | c_pos;
                    } else {
                        let u2 = (c2 >> 28) & 0x0F;
                        let u3 = (c3 >> 28) & 0x0F;
                        let victim = if u2 <= u3 { 2 } else { 3 };
                        let victim_u = if victim == 2 { u2 } else { u3 };
                        let victim_c = if victim == 2 { c2 } else { c3 };
                        if victim_u <= 1 {
                            self.head_2way[idx][victim] = (1 << 28) | c_pos;
                        } else {
                            self.head_2way[idx][victim] = ((victim_u - 1) << 28) | (victim_c & 0x0FFFFFFF);
                        }
                    }
                }
            }
        } else if self.urcpp_enabled {
            if pos >= 12 {
                let curr_start = pos - 12;
                let c_pos = (curr_start as u32) & 0x0FFFFFFF;
                let mut h: u64 = 0xCBF29CE484222325;
                for i in 0..12 {
                    h ^= hist.get(curr_start + i) as u64;
                    h = h.wrapping_mul(0x100000001B3);
                }
                let idx = (h as usize) & (self.head.len() - 1);
                if self.vr_enabled {
                    let old = self.head[idx][0];
                    if old == 0 {
                        self.head[idx][0] = (1 << 28) | c_pos;
                    } else {
                        let old_util = (old >> 28) & 0x0F;
                        let old_pos = (old as usize) & 0x0FFFFFFF;
                        let delta = curr_start.wrapping_sub(old_pos) & 0x0FFFFFFF;
                        let valid = delta > 0 && delta <= hist.window_size && delta <= curr_start && hist.is_range_valid(curr_start - delta, 12);
                        if !valid {
                            self.head[idx][0] = (1 << 28) | c_pos;
                        } else {
                            let old_start = curr_start - delta;
                            let mut same = true;
                            for i in 0..12 {
                                if hist.get(old_start + i) != hist.get(curr_start + i) {
                                    same = false;
                                    break;
                                }
                            }
                            if same {
                                let new_util = old_util.saturating_add(1).min(15);
                                self.head[idx][0] = (new_util << 28) | c_pos;
                            } else if old_util <= 1 {
                                self.head[idx][0] = (1 << 28) | c_pos;
                            } else {
                                self.head[idx][0] = ((old_util - 1) << 28) | (old & 0x0FFFFFFF);
                            }
                        }
                    }
                } else {
                    self.head[idx][0] = c_pos;
                }
            }
            if pos >= k {
                let curr_start = pos - k;
                let c_pos = (curr_start as u32) & 0x0FFFFFFF;
                let mut h: u64 = 0xCBF29CE484222325;
                for i in 0..k {
                    h ^= hist.get(curr_start + i) as u64;
                    h = h.wrapping_mul(0x100000001B3);
                }
                let idx = (h as usize) & (self.head.len() - 1);
                if self.vr_enabled {
                    let old = self.head[idx][1];
                    if old == 0 {
                        self.head[idx][1] = (1 << 28) | c_pos;
                    } else {
                        let old_util = (old >> 28) & 0x0F;
                        let old_pos = (old as usize) & 0x0FFFFFFF;
                        let delta = curr_start.wrapping_sub(old_pos) & 0x0FFFFFFF;
                        let valid = delta > 0 && delta <= hist.window_size && delta <= curr_start && hist.is_range_valid(curr_start - delta, k);
                        if !valid {
                            self.head[idx][1] = (1 << 28) | c_pos;
                        } else {
                            let old_start = curr_start - delta;
                            let mut same = true;
                            for i in 0..k {
                                if hist.get(old_start + i) != hist.get(curr_start + i) {
                                    same = false;
                                    break;
                                }
                            }
                            if same {
                                let new_util = old_util.saturating_add(1).min(15);
                                self.head[idx][1] = (new_util << 28) | c_pos;
                            } else if old_util <= 1 {
                                self.head[idx][1] = (1 << 28) | c_pos;
                            } else {
                                self.head[idx][1] = ((old_util - 1) << 28) | (old & 0x0FFFFFFF);
                            }
                        }
                    }
                } else {
                    self.head[idx][1] = c_pos;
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
}

use serde::{Deserialize, Serialize};

fn default_false() -> bool {
    false
}

fn default_assoc_mode() -> u8 {
    4
}

fn default_true() -> bool {
    true
}

fn default_arm_rate() -> u32 {
    32
}

fn default_window_size() -> usize {
    4 * 1024 * 1024
}

fn default_arm_bins() -> usize {
    3
}

fn default_arm_threshold() -> i32 {
    300
}

#[allow(dead_code)]
fn default_zero() -> usize {
    0
}

fn default_zero_u32() -> u32 {
    0
}

fn default_rcpp_min_len() -> usize {
    16
}

fn default_moe_regimes() -> usize {
    7
}

fn default_moe_base_lr() -> i32 {
    20
}

fn default_moe_delta_lr() -> i32 {
    20
}

pub const MAX_REGIMES: usize = 8;
pub const NUM_REGIMES: usize = 8;
pub const REGIME_TAG: usize = 0;
pub const REGIME_MATCH: usize = 1;
pub const REGIME_PROSE: usize = 2;

/// Ensemble of 10 specialized statistical, structural, and non-local retrieval predictors.
pub const NUM_MODELS: usize = 10;

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(default)]
pub struct MixerConfig {
    pub learning_rates: [i32; NUM_MODELS],
    pub initial_weights: [i16; NUM_MODELS],
    pub apm_rate: u32,
    pub match_confidence_factor: u32,
    pub rcpp_confidence_factor: u32,
    #[serde(default = "default_zero_u32")]
    pub rcpp_conf_factor_long: u32,
    #[serde(default = "default_rcpp_min_len")]
    pub rcpp_min_len: usize,
    #[serde(default = "default_window_size", alias = "window_size")]
    pub rcpp_window_size: usize,
    #[serde(default = "default_false")]
    pub hrccp_enabled: bool,
    #[serde(default = "default_true")]
    pub urcpp_enabled: bool,
    #[serde(default = "default_true")]
    pub rcpp_vr_enabled: bool,
    #[serde(default = "default_true")]
    pub rcpp_2way_associative: bool,
    #[serde(default = "default_assoc_mode")]
    pub rcpp_assoc_mode: u8,
    #[serde(default = "default_false")]
    pub arm_enabled: bool,
    #[serde(default = "default_arm_rate")]
    pub arm_rate: u32,
    #[serde(default = "default_arm_bins")]
    pub arm_bins: usize,
    #[serde(default = "default_arm_threshold")]
    pub arm_threshold: i32,
    #[serde(default = "default_false")]
    pub arm_post_apm: bool,
    #[serde(default = "default_false")]
    pub moe_enabled: bool,
    #[serde(default = "default_moe_regimes")]
    pub moe_regimes: usize,
    #[serde(default = "default_moe_base_lr")]
    pub moe_base_lr: i32,
    #[serde(default = "default_moe_delta_lr")]
    pub moe_delta_lr: i32,
    #[serde(default = "default_false")]
    pub moe_apm_per_regime: bool,
    #[serde(default = "default_false")]
    pub xml_preproc: bool,
}

impl Default for MixerConfig {
    fn default() -> Self {
        Self {
            learning_rates: [16, 32, 48, 64, 80, 96, 64, 128, 48, 160],
            initial_weights: [100, 150, 200, 250, 300, 300, 200, 350, 150, 400],
            apm_rate: 32,
            match_confidence_factor: 60,
            rcpp_confidence_factor: 45,
            rcpp_conf_factor_long: 0,
            rcpp_min_len: 6,
            rcpp_window_size: 4 * 1024 * 1024,
            hrccp_enabled: false,
            urcpp_enabled: true,
            rcpp_vr_enabled: true,
            rcpp_2way_associative: true,
            rcpp_assoc_mode: 4,
            arm_enabled: false,
            arm_rate: 32,
            arm_bins: 3,
            arm_threshold: 300,
            arm_post_apm: false,
            moe_enabled: true,
            moe_regimes: 7,
            moe_base_lr: 20,
            moe_delta_lr: 20,
            moe_apm_per_regime: true,
            xml_preproc: false,
        }
    }
}

pub struct ModelEnsemble {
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
    pub fn new(conf_factor: u32, rcpp_conf_factor: u32, rcpp_conf_factor_long: u32, rcpp_min_len: usize, rcpp_window_size: usize, hrccp_enabled: bool, urcpp_enabled: bool, vr_enabled: bool, is_2way: bool, assoc_mode: u8) -> Self {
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
            rcpp_model: RcppModel::new(524288, rcpp_conf_factor, rcpp_conf_factor_long, rcpp_min_len, hrccp_enabled, urcpp_enabled, vr_enabled, is_2way, assoc_mode),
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
    }

    #[inline(always)]
    pub fn predict_all(
        &self,
        c0: usize,
        c1: usize,
        c2: usize,
        c3: usize,
        c4: usize,
        c6: usize,
        cw: usize,
        bit_pos: usize,
    ) -> [u32; NUM_MODELS] {
        let d0 = (self.order0[0] + self.order0[1]) as usize;
        let p0 = ((self.order0[0] as u64 * crate::reciprocal_table::RECIPROCAL_TABLE[d0]) >> 32) as u32;

        let o1 = &self.order1[c1];
        let d1 = (o1[0] + o1[1]) as usize;
        let p1 = ((o1[0] as u64 * crate::reciprocal_table::RECIPROCAL_TABLE[d1]) >> 32) as u32;

        let o2 = &self.order2[c2];
        let d2 = (o2[0] + o2[1]) as usize;
        let p2 = ((o2[0] as u64 * crate::reciprocal_table::RECIPROCAL_TABLE[d2]) >> 32) as u32;

        let o3 = &self.order3[c3];
        let d3 = (o3[0] + o3[1]) as usize;
        let p3 = ((o3[0] as u64 * crate::reciprocal_table::RECIPROCAL_TABLE[d3]) >> 32) as u32;

        let o4 = &self.order4[c4];
        let d4 = (o4[0] + o4[1]) as usize;
        let p4 = ((o4[0] as u64 * crate::reciprocal_table::RECIPROCAL_TABLE[d4]) >> 32) as u32;

        let o6 = &self.order6[c6];
        let d6 = (o6[0] + o6[1]) as usize;
        let p6 = ((o6[0] as u64 * crate::reciprocal_table::RECIPROCAL_TABLE[d6]) >> 32) as u32;

        let wm = &self.word_model[cw];
        let dw = (wm[0] + wm[1]) as usize;
        let pw = ((wm[0] as u64 * crate::reciprocal_table::RECIPROCAL_TABLE[dw]) >> 32) as u32;

        let p_match = self.match_model.predict_bit(bit_pos);
        let p_bracket = self.bracket_model.predict(c0);
        let p_rcpp = self.rcpp_model.predict_bit(bit_pos);

        [
            p0.clamp(1, SCALE - 1),
            p1.clamp(1, SCALE - 1),
            p2.clamp(1, SCALE - 1),
            p3.clamp(1, SCALE - 1),
            p4.clamp(1, SCALE - 1),
            p6.clamp(1, SCALE - 1),
            pw.clamp(1, SCALE - 1),
            p_match.clamp(1, SCALE - 1),
            p_bracket.clamp(1, SCALE - 1),
            p_rcpp.clamp(1, SCALE - 1),
        ]
    }

    #[inline(always)]
    pub fn update_all(
        &mut self,
        bit: u8,
        c0: usize,
        c1: usize,
        c2: usize,
        c3: usize,
        c4: usize,
        c6: usize,
        cw: usize,
        bit_pos: usize,
    ) {
        let idx = bit as usize;

        // Order-0 update
        self.order0[idx] += 1;
        if self.order0[0] + self.order0[1] > 2048 {
            self.order0[0] = (self.order0[0] >> 1) + 1;
            self.order0[1] = (self.order0[1] >> 1) + 1;
        }

        // Order-1 update
        let o1 = &mut self.order1[c1];
        o1[idx] = (o1[idx] + 1).min(4000);
        if o1[0] + o1[1] > 2048 {
            o1[0] = (o1[0] >> 1) + 1;
            o1[1] = (o1[1] >> 1) + 1;
        }

        // Order-2 update
        let o2 = &mut self.order2[c2];
        o2[idx] = (o2[idx] + 1).min(4000);
        if o2[0] + o2[1] > 2048 {
            o2[0] = (o2[0] >> 1) + 1;
            o2[1] = (o2[1] >> 1) + 1;
        }

        // Order-3 update
        let o3 = &mut self.order3[c3];
        o3[idx] = (o3[idx] + 1).min(4000);
        if o3[0] + o3[1] > 2048 {
            o3[0] = (o3[0] >> 1) + 1;
            o3[1] = (o3[1] >> 1) + 1;
        }

        // Order-4 update
        let o4 = &mut self.order4[c4];
        o4[idx] = (o4[idx] + 1).min(4000);
        if o4[0] + o4[1] > 2048 {
            o4[0] = (o4[0] >> 1) + 1;
            o4[1] = (o4[1] >> 1) + 1;
        }

        // Order-6 update
        let o6 = &mut self.order6[c6];
        o6[idx] = (o6[idx] + 1).min(4000);
        if o6[0] + o6[1] > 2048 {
            o6[0] = (o6[0] >> 1) + 1;
            o6[1] = (o6[1] >> 1) + 1;
        }

        // Word model update
        let wm = &mut self.word_model[cw];
        wm[idx] = (wm[idx] + 1).min(4000);
        if wm[0] + wm[1] > 2048 {
            wm[0] = (wm[0] >> 1) + 1;
            wm[1] = (wm[1] >> 1) + 1;
        }

        // Match model update
        self.match_model.update_bit(bit, bit_pos);

        // Bracket model update
        self.bracket_model.update(c0, bit);

        // RCPP model update
        self.rcpp_model.update_bit(bit, bit_pos);
    }
}

/// Neural Logistic Weight Mixer with Online SGD and Residual Gated Mixture-of-Experts (RG-MoE).
pub struct NeuralMixer {
    pub weights: [[i16; NUM_MODELS]; 256],
    pub delta_weights: [[[i16; NUM_MODELS]; 256]; NUM_REGIMES],
    pub learning_rates: [i32; NUM_MODELS],
    pub math: MathTables,
}

impl NeuralMixer {
    pub fn new(learning_rates: [i32; NUM_MODELS], initial_weights: [i16; NUM_MODELS]) -> Self {
        Self {
            weights: [initial_weights; 256],
            delta_weights: [[[0i16; NUM_MODELS]; 256]; NUM_REGIMES],
            learning_rates,
            math: MathTables::init(),
        }
    }

    #[inline(always)]
    pub fn dot(&self, ctx: usize, preds: &[u32; NUM_MODELS]) -> i32 {
        let w = &self.weights[ctx % 256];
        let mut dot: i32 = 0;

        for i in 0..NUM_MODELS {
            let stretch_val = self.math.get_stretch(preds[i]);
            dot += (w[i] as i32 * stretch_val) >> 10;
        }

        dot
    }

    #[inline(always)]
    pub fn dot_moe(&self, ctx: usize, regime: usize, preds: &[u32; NUM_MODELS]) -> i32 {
        let w_base = &self.weights[ctx % 256];
        let w_delta = &self.delta_weights[regime % NUM_REGIMES][ctx % 256];
        let mut dot: i32 = 0;

        for i in 0..NUM_MODELS {
            let w = (w_base[i] as i32) + (w_delta[i] as i32);
            let stretch_val = self.math.get_stretch(preds[i]);
            dot += (w * stretch_val) >> 10;
        }

        dot
    }

    #[inline(always)]
    pub fn mix(&self, ctx: usize, preds: &[u32; NUM_MODELS]) -> u32 {
        self.math.get_squish(self.dot(ctx, preds))
    }

    #[inline(always)]
    pub fn mix_moe(&self, ctx: usize, regime: usize, preds: &[u32; NUM_MODELS]) -> u32 {
        self.math.get_squish(self.dot_moe(ctx, regime, preds))
    }

    #[inline(always)]
    pub fn update(&mut self, ctx: usize, preds: &[u32; NUM_MODELS], mixed_p: u32, bit: u8) {
        let w = &mut self.weights[ctx % 256];
        let target = if bit == 0 { SCALE as i32 } else { 0 };
        let err = target - (mixed_p as i32);

        for i in 0..NUM_MODELS {
            let stretch_val = self.math.get_stretch(preds[i]);
            let grad = (err * stretch_val) >> 12;
            let delta = (grad * self.learning_rates[i]) >> 8;
            w[i] = (w[i] as i32 + delta).clamp(-4096, 4096) as i16;
        }
    }

    #[inline(always)]
    pub fn update_moe(
        &mut self,
        ctx: usize,
        regime: usize,
        preds: &[u32; NUM_MODELS],
        mixed_p: u32,
        bit: u8,
        base_lr_scale: i32,
        delta_lr_scale: i32,
    ) {
        let target = if bit == 0 { SCALE as i32 } else { 0 };
        let err = target - (mixed_p as i32);

        let w_base = &mut self.weights[ctx % 256];
        let w_delta = &mut self.delta_weights[regime % NUM_REGIMES][ctx % 256];

        for i in 0..NUM_MODELS {
            let stretch_val = self.math.get_stretch(preds[i]);
            let grad = (err * stretch_val) >> 12;
            let scaled = (grad * self.learning_rates[i]) >> 8;
            let d_base = (scaled * base_lr_scale) / 100;
            let d_delta = (scaled * delta_lr_scale) / 100;
            w_base[i] = (w_base[i] as i32 + d_base).clamp(-4096, 4096) as i16;
            w_delta[i] = (w_delta[i] as i32 + d_delta).clamp(-1024, 1024) as i16;
        }
    }
}

/// Adaptive Residual Model (ARM) for non-martingale residual modeling and error autocorrelation compensation.
///
/// Tracks conditional residual expectations conditioned on:
///   - Partially decoded byte-prefix context `curr_byte` in 1..255 (which implicitly encodes `bit_pos` 0..7).
///   - Quantized error category of previous residual `e_prev`.
pub struct ArmModel {
    pub table: Vec<i16>,
    pub num_bins: usize,
    pub threshold: i32,
    pub prev_err: i32,
}

impl ArmModel {
    pub fn new(num_bins: usize, threshold: i32) -> Self {
        Self {
            table: vec![0i16; MAX_REGIMES * 256 * num_bins],
            num_bins,
            threshold,
            prev_err: 0,
        }
    }

    #[inline(always)]
    pub fn get_bin(&self, err: i32) -> usize {
        if self.num_bins == 3 {
            if err > self.threshold {
                2
            } else if err < -self.threshold {
                0
            } else {
                1
            }
        } else if self.num_bins == 5 {
            let th_high = self.threshold * 3;
            if err > th_high {
                4
            } else if err > self.threshold {
                3
            } else if err < -th_high {
                0
            } else if err < -self.threshold {
                1
            } else {
                2
            }
        } else {
            if err > self.threshold { 2 } else if err < -self.threshold { 0 } else { 1 }
        }
    }

    #[inline(always)]
    pub fn predict_delta(&self, curr_byte: usize, regime: usize) -> i32 {
        let bin = self.get_bin(self.prev_err);
        let ctx = (regime.min(MAX_REGIMES - 1) * 256 + (curr_byte % 256)) * self.num_bins + bin;
        self.table[ctx] as i32
    }

    #[inline(always)]
    pub fn update(&mut self, curr_byte: usize, regime: usize, arm_err: i32, raw_err: i32, rate: u32) {
        let bin = self.get_bin(self.prev_err);
        let ctx = (regime.min(MAX_REGIMES - 1) * 256 + (curr_byte % 256)) * self.num_bins + bin;

        let delta = (arm_err * rate as i32) >> 10;
        self.table[ctx] = (self.table[ctx] as i32 + delta).clamp(-1024, 1024) as i16;

        self.prev_err = raw_err;
    }
}

/// Production High-Ratio Context-Mixing Engine.
pub struct ContextMixingEngine;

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

    pub fn compress_stream<R: Read + std::io::Seek, W: Write>(
        reader: &mut R,
        writer: &mut W,
        total_len: Option<u64>,
        config: &MixerConfig,
    ) -> io::Result<u64> {
        let total = total_len.unwrap_or(0);

        let mut filter_reader;
        let raw_reader;
        let (header_len, in_reader): (u64, &mut dyn Read) = if config.xml_preproc {
            let start_pos = reader.stream_position()?;
            let filtered_len = crate::xml_filter::count_xml_filtered_len(&mut *reader)?;
            reader.seek(std::io::SeekFrom::Start(start_pos))?;

            // Write 10-byte ZW header: magic (2B) + filtered_len (4B) + total_len (4B)
            writer.write_all(b"ZW")?;
            writer.write_all(&(filtered_len as u32).to_le_bytes())?;
            writer.write_all(&(total as u32).to_le_bytes())?;

            filter_reader = crate::xml_filter::XmlFilterReader::new(reader);
            (10, &mut filter_reader)
        } else {
            // Write 6-byte ZX header
            writer.write_all(b"ZX")?;
            writer.write_all(&(total as u32).to_le_bytes())?;

            raw_reader = reader;
            (6, &mut *raw_reader)
        };

        if total == 0 {
            return Ok(header_len);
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
            config.rcpp_2way_associative,
            config.rcpp_assoc_mode,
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
            let n = in_reader.read(&mut chunk_buf)?;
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
        Ok(header_len + payload_len)
    }

    pub fn decompress_stream<R: Read, W: Write>(
        reader: &mut R,
        writer: &mut W,
        config: &MixerConfig,
    ) -> io::Result<u64> {
        let mut magic = [0u8; 2];
        reader.read_exact(&mut magic)?;

        let (is_xml, decode_len, final_len) = if &magic == b"ZX" {
            let mut len_bytes = [0u8; 4];
            reader.read_exact(&mut len_bytes)?;
            let orig_len = u32::from_le_bytes(len_bytes) as usize;
            (false, orig_len, orig_len)
        } else if &magic == b"ZW" {
            let mut len_bytes = [0u8; 4];
            reader.read_exact(&mut len_bytes)?;
            let filtered_len = u32::from_le_bytes(len_bytes) as usize;
            let mut orig_bytes = [0u8; 4];
            reader.read_exact(&mut orig_bytes)?;
            let orig_len = u32::from_le_bytes(orig_bytes) as usize;
            (true, filtered_len, orig_len)
        } else {
            return Err(io::Error::new(io::ErrorKind::InvalidData, "Invalid ZX/ZW magic"));
        };

        if decode_len == 0 {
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
            config.rcpp_2way_associative,
            config.rcpp_assoc_mode,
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

        let mut xml_writer;
        let raw_writer;
        let out_writer: &mut dyn Write = if is_xml {
            xml_writer = crate::xml_filter::XmlFilterWriter::new(writer);
            &mut xml_writer
        } else {
            raw_writer = writer;
            &mut *raw_writer
        };

        for _ in 0..decode_len {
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
                out_writer.write_all(&out_chunk)?;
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
            out_writer.write_all(&out_chunk)?;
        }
        out_writer.flush()?;

        debug_assert_eq!(bytes_decompressed, decode_len);
        Ok(final_len as u64)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_context_mixer_invertible() {
        let text = b"The quick brown fox jumps over the lazy dog. In information theory, entropy is fundamental. \
                     Lossless compression exploits statistical redundancy across multiple orders of context.".repeat(5);
        let comp = ContextMixingEngine::compress(&text);
        let decomp = ContextMixingEngine::decompress(&comp).expect("Context mixing decompression failed");
        assert_eq!(text.to_vec(), decomp);
    }

    #[test]
    fn test_context_mixer_high_density() {
        let text = b"enwik8 test sample: <page><title>Computer Science</title><text xml:space=\"preserve\"> \
                     Data compression algorithms reduce the size of files by identifying repeating patterns.</text></page>".repeat(20);
        let comp = ContextMixingEngine::compress(&text);
        let ratio = text.len() as f64 / comp.len() as f64;
        println!("Test sample ratio: {:.2}x (orig: {}, comp: {})", ratio, text.len(), comp.len());
        assert!(ratio > 4.0, "Context mixing should easily achieve > 4.0x on repetitive markup");
        let decomp = ContextMixingEngine::decompress(&comp).expect("Decompression failed");
        assert_eq!(text.to_vec(), decomp);
    }

    #[test]
    fn test_context_mixer_with_arm_invertible() {
        let text = b"Adaptive Residual Modeling (ARM) tracks conditional residual expectations. \
                     Non-martingale error autocorrelation creates predictable bursts across bit strides. \
                     By conditioning an online secondary map on prefix and error sign, entropy is extracted.".repeat(10);
        
        // 1. Test Pre-APM ARM
        let mut cfg_pre = MixerConfig::default();
        cfg_pre.arm_enabled = true;
        cfg_pre.arm_post_apm = false;
        let comp_pre = ContextMixingEngine::compress_with_config(&text, &cfg_pre);
        let decomp_pre = ContextMixingEngine::decompress_with_config(&comp_pre, &cfg_pre).expect("Pre-APM ARM decompression failed");
        assert_eq!(text.to_vec(), decomp_pre, "Pre-APM ARM round-trip failed bit-exact verification!");

        // 2. Test Post-APM ARM
        let mut cfg_post = MixerConfig::default();
        cfg_post.arm_enabled = true;
        cfg_post.arm_post_apm = true;
        let comp_post = ContextMixingEngine::compress_with_config(&text, &cfg_post);
        let decomp_post = ContextMixingEngine::decompress_with_config(&comp_post, &cfg_post).expect("Post-APM ARM decompression failed");
        assert_eq!(text.to_vec(), decomp_post, "Post-APM ARM round-trip failed bit-exact verification!");
    }

    #[test]
    fn test_context_mixer_with_mrcpp_invertible() {
        let text = b"Multi-Scale Retrieval-Conditioned Prediction Model (M-RCPP) scales K_min to 8 and 12 bytes. \
                     Shorter exact prefixes capture frequent idiomatic phrases while preserving bit-exact invertibility.".repeat(10);
        
        for k in [8, 10, 12, 16] {
            let mut cfg = MixerConfig::default();
            cfg.rcpp_min_len = k;
            let comp = ContextMixingEngine::compress_with_config(&text, &cfg);
            let decomp = ContextMixingEngine::decompress_with_config(&comp, &cfg)
                .unwrap_or_else(|e| panic!("M-RCPP (k={}) decompression failed with: {}", k, e));
            assert_eq!(text.to_vec(), decomp, "M-RCPP (k={}) failed bit-exact invertibility!", k);
        }
    }

    #[test]
    fn test_context_mixer_with_rg_moe_invertible() {
        let text = b"<article><id>48291</id><title>Information Theory and Data Compression</title>\
                     <text>Lossless compression algorithms reduce the statistical redundancy of digital text. \
                     By maintaining online adaptive models and neural mixture weights, probabilities converge toward true entropy. \
                     Lossless compression algorithms reduce the statistical redundancy of digital text. \
                     Residual Gated Mixture of Experts (RG-MoE) dynamically adapts weight vectors to structural regimes.</text></article>".repeat(5);

        // 1. Test Pure RG-MoE
        let mut cfg_moe = MixerConfig::default();
        cfg_moe.moe_enabled = true;
        let comp_moe = ContextMixingEngine::compress_with_config(&text, &cfg_moe);
        let decomp_moe = ContextMixingEngine::decompress_with_config(&comp_moe, &cfg_moe)
            .expect("RG-MoE decompression failed");
        assert_eq!(text.to_vec(), decomp_moe, "RG-MoE failed bit-exact invertibility!");

        // 2. Test Combined RG-MoE + M-RCPP (k=8)
        let mut cfg_combo = MixerConfig::default();
        cfg_combo.moe_enabled = true;
        cfg_combo.rcpp_min_len = 8;
        let comp_combo = ContextMixingEngine::compress_with_config(&text, &cfg_combo);
        let decomp_combo = ContextMixingEngine::decompress_with_config(&comp_combo, &cfg_combo)
            .expect("RG-MoE + M-RCPP decompression failed");
        assert_eq!(text.to_vec(), decomp_combo, "RG-MoE + M-RCPP failed bit-exact invertibility!");

        // 3. Test RG-MoE with Per-Regime APM (3 Regimes)
        let mut cfg_apm = MixerConfig::default();
        cfg_apm.moe_enabled = true;
        cfg_apm.moe_apm_per_regime = true;
        let comp_apm = ContextMixingEngine::compress_with_config(&text, &cfg_apm);
        let decomp_apm = ContextMixingEngine::decompress_with_config(&comp_apm, &cfg_apm)
            .expect("RG-MoE with Per-Regime APM decompression failed");
        assert_eq!(text.to_vec(), decomp_apm, "RG-MoE with Per-Regime APM failed bit-exact invertibility!");

        // 4. Test Multi-Scale RG-MoE (4 Regimes: TAG, LONG_MATCH, SHORT_MATCH, PROSE)
        let mut cfg_4reg = MixerConfig::default();
        cfg_4reg.moe_enabled = true;
        cfg_4reg.moe_regimes = 4;
        cfg_4reg.moe_apm_per_regime = true;
        cfg_4reg.moe_base_lr = 70;
        cfg_4reg.moe_delta_lr = 30;
        cfg_4reg.rcpp_min_len = 8;
        let comp_4reg = ContextMixingEngine::compress_with_config(&text, &cfg_4reg);
        let decomp_4reg = ContextMixingEngine::decompress_with_config(&comp_4reg, &cfg_4reg)
            .expect("4-Regime Multi-Scale RG-MoE decompression failed");
        assert_eq!(text.to_vec(), decomp_4reg, "4-Regime Multi-Scale RG-MoE failed bit-exact invertibility!");

        // 5. Test 6-Regime RG-MoE (TAG, LONG_MATCH, SHORT_MATCH, ALPHA, SPACE, OTHER)
        let mut cfg_6reg = MixerConfig::default();
        cfg_6reg.moe_enabled = true;
        cfg_6reg.moe_regimes = 6;
        cfg_6reg.moe_apm_per_regime = true;
        cfg_6reg.moe_base_lr = 70;
        cfg_6reg.moe_delta_lr = 30;
        let comp_6reg = ContextMixingEngine::compress_with_config(&text, &cfg_6reg);
        let decomp_6reg = ContextMixingEngine::decompress_with_config(&comp_6reg, &cfg_6reg)
            .expect("6-Regime RG-MoE decompression failed");
        assert_eq!(text.to_vec(), decomp_6reg, "6-Regime RG-MoE failed bit-exact invertibility!");
    }

    #[test]
    fn test_context_mixer_with_rcpp_window_invertible() {
        let text = b"Bounded-Memory Rolling History Window for Retrieval-Conditioned Prediction. \
                     Circular buffers cap linear history allocations to constant physical RAM bounds. \
                     Modulo power-of-two indexing enables deterministic bit-exact decompression across stream cycles.".repeat(15);

        for window_size in [256, 1024, 4096, 16384] {
            let mut cfg = MixerConfig::default();
            cfg.rcpp_min_len = 8;
            cfg.rcpp_window_size = window_size;
            let comp = ContextMixingEngine::compress_with_config(&text, &cfg);
            let decomp = ContextMixingEngine::decompress_with_config(&comp, &cfg)
                .unwrap_or_else(|e| panic!("RCPP window_size={} decompression failed with: {}", window_size, e));
            assert_eq!(text.to_vec(), decomp, "RCPP window_size={} failed bit-exact invertibility!", window_size);
        }
    }

    #[test]
    fn test_context_mixer_with_hrccp_invertible() {
        let text = b"Hierarchical Cascading Retrieval-Conditioned Prediction Model (H-RCPP). \
                     Dual-head retrieval with K=12 long head and K=6 short head under strictly partitioned \
                     equal memory budgets verifies bit-exact lossless round-trip decompression.".repeat(15);
        let mut cfg = MixerConfig::default();
        cfg.rcpp_min_len = 6;
        cfg.hrccp_enabled = true;
        let comp = ContextMixingEngine::compress_with_config(&text, &cfg);
        let decomp = ContextMixingEngine::decompress_with_config(&comp, &cfg)
            .expect("H-RCPP decompression failed");
        assert_eq!(text.to_vec(), decomp, "H-RCPP failed bit-exact invertibility!");
    }

    #[test]
    fn test_context_mixer_with_urcpp_invertible() {
        let text = b"Unified Stratified Retrieval (U-RCPP). \
                     Unified hash table sharing K=12 long head in slot [0] and K=6 short head in slot [1] \
                     under strict 524,288 slot memory parity verifies bit-exact lossless round-trip decompression.".repeat(15);
        let mut cfg = MixerConfig::default();
        cfg.rcpp_min_len = 6;
        cfg.urcpp_enabled = true;
        let comp = ContextMixingEngine::compress_with_config(&text, &cfg);
        let decomp = ContextMixingEngine::decompress_with_config(&comp, &cfg)
            .expect("U-RCPP decompression failed");
        assert_eq!(text.to_vec(), decomp, "U-RCPP failed bit-exact invertibility!");
    }

    #[test]
    fn test_context_mixer_with_2way_associative_invertible() {
        let text = b"Two-Way Associative Multi-Timescale Retrieval (INV-033). \
                     Partitioning 1,048,576 slots into 262,144 sets of 4 ways (2 Long ways, 2 Short ways) \
                     preserves strict 4.00 MiB memory parity and provides multi-timescale anchor retention.".repeat(15);
        let mut cfg = MixerConfig::default();
        cfg.rcpp_min_len = 6;
        cfg.urcpp_enabled = true;
        cfg.rcpp_vr_enabled = true;
        cfg.rcpp_2way_associative = true;
        cfg.rcpp_assoc_mode = 2;
        let comp = ContextMixingEngine::compress_with_config(&text, &cfg);
        let decomp = ContextMixingEngine::decompress_with_config(&comp, &cfg)
            .expect("2-Way Associative U-RCPP decompression failed");
        assert_eq!(text.to_vec(), decomp, "2-Way Associative U-RCPP failed bit-exact invertibility!");
    }

    #[test]
    fn test_context_mixer_with_4way_associative_invertible() {
        let text = b"Four-Way Set-Associative U-RCPP (INV-036). \
                     Partitioning 1,048,576 slots into 131,072 sets of 8 ways (4 Long ways, 4 Short ways) \
                     under strict 4.00 MiB memory parity with 4-way utility hysteresis.".repeat(15);
        let mut cfg = MixerConfig::default();
        cfg.rcpp_min_len = 6;
        cfg.urcpp_enabled = true;
        cfg.rcpp_vr_enabled = true;
        cfg.rcpp_assoc_mode = 4;
        let comp = ContextMixingEngine::compress_with_config(&text, &cfg);
        let decomp = ContextMixingEngine::decompress_with_config(&comp, &cfg)
            .expect("4-Way Associative U-RCPP decompression failed");
        assert_eq!(text.to_vec(), decomp, "4-Way Associative U-RCPP failed bit-exact invertibility!");
    }

    #[test]
    fn test_context_mixer_with_skewed_associative_invertible() {
        let text = b"Two-Choice Skewed Associative U-RCPP (INV-036). \
                     262,144 sets with dual orthogonal hashing (hA for Way 0, hB for Way 1) \
                     under strict 4.00 MiB memory parity eliminating clustering collisions.".repeat(15);
        let mut cfg = MixerConfig::default();
        cfg.rcpp_min_len = 6;
        cfg.urcpp_enabled = true;
        cfg.rcpp_vr_enabled = true;
        cfg.rcpp_assoc_mode = 5;
        let comp = ContextMixingEngine::compress_with_config(&text, &cfg);
        let decomp = ContextMixingEngine::decompress_with_config(&comp, &cfg)
            .expect("2-Choice Skewed Associative U-RCPP decompression failed");
        assert_eq!(text.to_vec(), decomp, "2-Choice Skewed Associative U-RCPP failed bit-exact invertibility!");
    }

    #[test]
    fn test_modular_delta_28bit_boundary() {
        let mut hist = CircularHistory::new(4 * 1024 * 1024);
        let mut rcpp = RcppModel::new(524288, 45, 0, 6, false, true, true, true, 2);
        
        // Advance hist.pos to just before 2^28 (268,435,456)
        let base_pos = (1 << 28) - 100;
        hist.pos = base_pos;
        
        let pattern = b"RETRIEVAL_TEST_PHRASE_LONG_HEAD";
        for (i, &b) in pattern.iter().enumerate() {
            hist.buf[(base_pos + i) & hist.mask] = b;
        }
        hist.pos = base_pos + 12;
        
        // Insert candidate across boundary
        rcpp.on_byte_start(&hist);
        
        // Advance position past 2^28 boundary
        let after_pos = (1 << 28) + 50;
        for (i, &b) in pattern[..12].iter().enumerate() {
            hist.buf[(after_pos - 12 + i) & hist.mask] = b;
        }
        hist.pos = after_pos;
        
        // Query at position after 2^28
        rcpp.on_byte_start(&hist);
        assert_eq!(rcpp.match_len, 12, "Candidate crossing 2^28 boundary must be retrieved!");
        assert_eq!(rcpp.expected_byte, pattern[12], "Expected continuation byte must match!");
    }

    #[test]
    fn test_modular_delta_multiple_position_wraps() {
        let mut hist = CircularHistory::new(4 * 1024 * 1024);
        let mut rcpp = RcppModel::new(524288, 45, 0, 6, false, true, true, true, 2);
        
        // Test at 1 GB enwik9 scale: 1,000,000,000 bytes (which is ~3.72 * 2^28)
        let pos_1gb = 1_000_000_000usize;
        hist.pos = pos_1gb;
        
        let pattern = b"SCALE_1GB_TEST_ENWIK9_PHRASE";
        for (i, &b) in pattern.iter().enumerate() {
            hist.buf[(pos_1gb + i) & hist.mask] = b;
        }
        hist.pos = pos_1gb + 12;
        rcpp.on_byte_start(&hist);
        
        // Query 10,000 bytes later within circular window
        let query_pos = pos_1gb + 10_000;
        for (i, &b) in pattern[..12].iter().enumerate() {
            hist.buf[(query_pos - 12 + i) & hist.mask] = b;
        }
        hist.pos = query_pos;
        rcpp.on_byte_start(&hist);
        assert_eq!(rcpp.match_len, 12, "Candidate at 1 GB multi-wrap scale must be retrieved!");
        assert_eq!(rcpp.expected_byte, pattern[12]);
    }

    #[test]
    fn test_stale_candidate_expiration() {
        let mut hist = CircularHistory::new(4 * 1024 * 1024);
        let mut rcpp = RcppModel::new(524288, 45, 0, 6, false, true, true, true, 2);
        
        let start_pos = 100_000usize;
        hist.pos = start_pos;
        let pattern = b"EXPIRING_ANCHOR_PHRASE_LONG";
        for (i, &b) in pattern.iter().enumerate() {
            hist.buf[(start_pos + i) & hist.mask] = b;
        }
        hist.pos = start_pos + 12;
        rcpp.on_byte_start(&hist);
        
        // Advance beyond window (W = 4 MiB = 4,194,304 bytes)
        let stale_pos = start_pos + 4 * 1024 * 1024 + 1000;
        for (i, &b) in pattern[..12].iter().enumerate() {
            hist.buf[(stale_pos - 12 + i) & hist.mask] = b;
        }
        hist.pos = stale_pos;
        rcpp.on_byte_start(&hist);
        assert_eq!(rcpp.match_len, 0, "Candidate older than window_size must be expired!");
    }

    #[test]
    fn test_very_small_input_streams() {
        // Test edge cases: 0, 1, 2, 5, 11 bytes
        for len in [0, 1, 2, 5, 11] {
            let data = vec![b'A'; len];
            let comp = ContextMixingEngine::compress(&data);
            let decomp = ContextMixingEngine::decompress(&comp).expect("Small stream decompress failed");
            assert_eq!(data, decomp, "Small stream len={} failed bit-exact invertibility!", len);
        }
    }

    #[test]
    fn test_maximum_legal_continuation() {
        let mut hist = CircularHistory::new(4 * 1024 * 1024);
        let mut rcpp = RcppModel::new(524288, 45, 0, 6, false, true, true, true, 2);
        
        // Populate a 100-byte repeating sequence
        let pattern = b"THE_QUICK_BROWN_FOX_JUMPS_OVER_THE_LAZY_DOG_AND_CONTINUES_FOR_MANY_BYTES_OF_EXACT_MATCHING_CONTEXT!";
        let pos1 = 10_000;
        for (i, &b) in pattern.iter().enumerate() {
            hist.buf[(pos1 + i) & hist.mask] = b;
        }
        hist.pos = pos1 + 12;
        rcpp.on_byte_start(&hist);
        
        // Now query at pos2
        let pos2 = 20_000;
        for (i, &b) in pattern[..12].iter().enumerate() {
            hist.buf[(pos2 + i) & hist.mask] = b;
        }
        hist.pos = pos2 + 12;
        rcpp.on_byte_start(&hist);
        assert_eq!(rcpp.match_len, 12);
        
        // Continue for 50 more bytes
        for step in 0..50 {
            hist.buf[(pos2 + 12 + step) & hist.mask] = pattern[12 + step];
            hist.pos = pos2 + 13 + step;
            rcpp.on_byte_start(&hist);
            assert_eq!(rcpp.match_len, 13 + step);
            assert_eq!(rcpp.expected_byte, pattern[13 + step]);
        }
    }

    #[test]
    fn test_context_mixer_with_streaming_xml_preproc_invertible() {
        let text = b"<text xml:space=\"preserve\">Lossless Compression Research</text>\n<contributor><username>Researcher</username></contributor>\n<revision><timestamp>2026-11-24T00:00:00Z</timestamp><minor /></revision>\x1fLiteral1F";
        let mut cfg = MixerConfig::default();
        cfg.xml_preproc = true;

        let comp = ContextMixingEngine::compress_with_config(text, &cfg);
        assert_eq!(&comp[0..2], b"ZW", "Archive must start with ZW magic when xml_preproc is enabled");
        let decomp = ContextMixingEngine::decompress_with_config(&comp, &cfg).expect("Decompression failed");
        assert_eq!(decomp, text, "XML preprocessed context-mixing must be 100% bit-exact invertible");

        // Verify decompressing with standard default config (without explicitly setting xml_preproc)
        let decomp_default = ContextMixingEngine::decompress_with_config(&comp, &MixerConfig::default())
            .expect("Decompression with default config must automatically handle ZW archives");
        assert_eq!(decomp_default, text, "Decompressor must self-detect ZW format independently of config");
    }
}
