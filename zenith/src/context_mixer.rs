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

/// High-Precision Match Model tracking long repetitive phrases in text history.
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

use serde::{Deserialize, Serialize};

/// Ensemble of 9 specialized statistical and structural context predictors.
pub const NUM_MODELS: usize = 9;

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct MixerConfig {
    pub learning_rates: [i32; NUM_MODELS],
    pub initial_weights: [i16; NUM_MODELS],
    pub apm_rate: u32,
    pub match_confidence_factor: u32,
}

impl Default for MixerConfig {
    fn default() -> Self {
        Self {
            learning_rates: [16, 32, 48, 64, 80, 96, 64, 128, 48],
            initial_weights: [100, 150, 200, 250, 300, 300, 200, 350, 150],
            apm_rate: 32,
            match_confidence_factor: 60,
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
}

impl ModelEnsemble {
    pub fn new(conf_factor: u32) -> Self {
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
        }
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
        let p0 = (self.order0[0] * SCALE) / (self.order0[0] + self.order0[1]);

        let o1 = &self.order1[c1];
        let p1 = (o1[0] as u32 * SCALE) / (o1[0] + o1[1]) as u32;

        let o2 = &self.order2[c2];
        let p2 = (o2[0] as u32 * SCALE) / (o2[0] + o2[1]) as u32;

        let o3 = &self.order3[c3];
        let p3 = (o3[0] as u32 * SCALE) / (o3[0] + o3[1]) as u32;

        let o4 = &self.order4[c4];
        let p4 = (o4[0] as u32 * SCALE) / (o4[0] + o4[1]) as u32;

        let o6 = &self.order6[c6];
        let p6 = (o6[0] as u32 * SCALE) / (o6[0] + o6[1]) as u32;

        let wm = &self.word_model[cw];
        let pw = (wm[0] as u32 * SCALE) / (wm[0] + wm[1]) as u32;

        let p_match = self.match_model.predict_bit(bit_pos);
        let p_bracket = self.bracket_model.predict(c0);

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
    }
}

/// Neural Logistic Weight Mixer with Online SGD.
pub struct NeuralMixer {
    pub weights: [[i16; NUM_MODELS]; 256],
    pub learning_rates: [i32; NUM_MODELS],
    pub math: MathTables,
}

impl NeuralMixer {
    pub fn new(learning_rates: [i32; NUM_MODELS], initial_weights: [i16; NUM_MODELS]) -> Self {
        Self {
            weights: [initial_weights; 256],
            learning_rates,
            math: MathTables::init(),
        }
    }

    #[inline(always)]
    pub fn mix(&self, ctx: usize, preds: &[u32; NUM_MODELS]) -> u32 {
        let w = &self.weights[ctx % 256];
        let mut dot: i32 = 0;

        for i in 0..NUM_MODELS {
            let stretch_val = self.math.get_stretch(preds[i]);
            dot += (w[i] as i32 * stretch_val) >> 10;
        }

        self.math.get_squish(dot)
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
}

/// Production High-Ratio Context-Mixing Engine.
pub struct ContextMixingEngine;

impl ContextMixingEngine {
    pub fn compress(data: &[u8]) -> Vec<u8> {
        Self::compress_with_config(data, &MixerConfig::default())
    }

    pub fn decompress(stream: &[u8]) -> Result<Vec<u8>, &'static str> {
        Self::decompress_with_config(stream, &MixerConfig::default())
    }

    pub fn compress_with_config(data: &[u8], config: &MixerConfig) -> Vec<u8> {
        let n = data.len();
        if n == 0 {
            let mut out = b"ZX".to_vec();
            out.extend_from_slice(&0u32.to_le_bytes());
            return out;
        }

        let mut rc = BitRangeCoder::new_encoder();
        let mut ensemble = ModelEnsemble::new(config.match_confidence_factor);
        let mut mixer = NeuralMixer::new(config.learning_rates, config.initial_weights);
        let mut apm = Apm::new(256);

        let mut b1 = 0u8;
        let mut b2 = 0u8;
        let mut b3 = 0u8;
        let mut b4 = 0u8;
        let mut b6_ctx = 0u64;
        let mut word_hash = 0usize;

        for &byte in data {
            ensemble.match_model.on_byte_start(b4, b3, b2, b1);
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

                // 1. Multi-model ensemble predictions
                let preds = ensemble.predict_all(curr_byte, c1 % 65536, c2, c3, c4, c6, cw, bit_pos);

                // 2. Online neural logistic mixing
                let raw_mixed = mixer.mix(curr_byte, &preds);

                // 3. APM non-linear calibration
                let final_p0 = apm.predict(curr_byte, raw_mixed);

                // 4. Bit-level arithmetic coding
                rc.encode_bit(bit, final_p0);

                // 5. Online reinforcement / gradient updates
                mixer.update(curr_byte, &preds, raw_mixed, bit);
                apm.update(curr_byte, raw_mixed, bit, config.apm_rate);
                ensemble.update_all(bit, curr_byte, c1 % 65536, c2, c3, c4, c6, cw, bit_pos);

                curr_byte = (curr_byte << 1) | (bit as usize);
            }

            ensemble.match_model.push_byte(byte);
            ensemble.bracket_model.on_byte(byte);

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

        rc.flush();

        let mut out = Vec::with_capacity(rc.out.len() + 6);
        out.extend_from_slice(b"ZX");
        out.extend_from_slice(&(n as u32).to_le_bytes());
        out.extend_from_slice(&rc.out);
        out
    }

    pub fn decompress_with_config(stream: &[u8], config: &MixerConfig) -> Result<Vec<u8>, &'static str> {
        if stream.len() < 6 {
            return Err("Stream too short for ZX header");
        }
        if &stream[0..2] != b"ZX" {
            return Err("Invalid ZX magic");
        }

        let orig_len = u32::from_le_bytes([stream[2], stream[3], stream[4], stream[5]]) as usize;
        if orig_len == 0 {
            return Ok(Vec::new());
        }

        let payload = &stream[6..];
        let mut rc = BitRangeDecoder::new(payload);

        let mut ensemble = ModelEnsemble::new(config.match_confidence_factor);
        let mut mixer = NeuralMixer::new(config.learning_rates, config.initial_weights);
        let mut apm = Apm::new(256);

        let mut b1 = 0u8;
        let mut b2 = 0u8;
        let mut b3 = 0u8;
        let mut b4 = 0u8;
        let mut b6_ctx = 0u64;
        let mut word_hash = 0usize;

        let mut out = Vec::with_capacity(orig_len);

        for _ in 0..orig_len {
            ensemble.match_model.on_byte_start(b4, b3, b2, b1);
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
                let raw_mixed = mixer.mix(curr_byte, &preds);
                let final_p0 = apm.predict(curr_byte, raw_mixed);

                let bit = rc.decode_bit(final_p0);
                byte_val |= bit << bit_pos;

                mixer.update(curr_byte, &preds, raw_mixed, bit);
                apm.update(curr_byte, raw_mixed, bit, config.apm_rate);
                ensemble.update_all(bit, curr_byte, c1 % 65536, c2, c3, c4, c6, cw, bit_pos);

                curr_byte = (curr_byte << 1) | (bit as usize);
            }

            out.push(byte_val);
            ensemble.match_model.push_byte(byte_val);
            ensemble.bracket_model.on_byte(byte_val);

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
        }

        Ok(out)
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
}
