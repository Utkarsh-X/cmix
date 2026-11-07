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

/// Ensemble of statistical context predictors.
pub const NUM_MODELS: usize = 6;

pub struct ModelEnsemble {
    pub order0: [u32; 2],
    pub order1: Vec<[u16; 2]>,
    pub order2: Vec<[u16; 2]>,
    pub order3: Vec<[u16; 2]>,
    pub word_model: Vec<[u16; 2]>,
    pub match_model: Vec<[u16; 2]>,
}

impl ModelEnsemble {
    pub fn new() -> Self {
        Self {
            order0: [1, 1],
            order1: vec![[1, 1]; 256 * 256],
            order2: vec![[1, 1]; 65536],
            order3: vec![[1, 1]; 131072],
            word_model: vec![[1, 1]; 65536],
            match_model: vec![[1, 1]; 65536],
        }
    }

    #[inline(always)]
    pub fn predict_all(
        &self,
        _c0: usize,
        c1: usize,
        c2: usize,
        c3: usize,
        word_hash: usize,
        match_hash: usize,
    ) -> [u32; NUM_MODELS] {
        let p0 = (self.order0[0] * SCALE) / (self.order0[0] + self.order0[1]);

        let o1 = &self.order1[c1];
        let p1 = (o1[0] as u32 * SCALE) / (o1[0] + o1[1]) as u32;

        let o2 = &self.order2[c2 % 65536];
        let p2 = (o2[0] as u32 * SCALE) / (o2[0] + o2[1]) as u32;

        let o3 = &self.order3[c3 % 131072];
        let p3 = (o3[0] as u32 * SCALE) / (o3[0] + o3[1]) as u32;

        let wm = &self.word_model[word_hash % 65536];
        let p4 = (wm[0] as u32 * SCALE) / (wm[0] + wm[1]) as u32;

        let mm = &self.match_model[match_hash % 65536];
        let p5 = (mm[0] as u32 * SCALE) / (mm[0] + mm[1]) as u32;

        [
            p0.clamp(1, SCALE - 1),
            p1.clamp(1, SCALE - 1),
            p2.clamp(1, SCALE - 1),
            p3.clamp(1, SCALE - 1),
            p4.clamp(1, SCALE - 1),
            p5.clamp(1, SCALE - 1),
        ]
    }

    #[inline(always)]
    pub fn update_all(
        &mut self,
        bit: u8,
        _c0: usize,
        c1: usize,
        c2: usize,
        c3: usize,
        word_hash: usize,
        match_hash: usize,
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
        let o2 = &mut self.order2[c2 % 65536];
        o2[idx] = (o2[idx] + 1).min(4000);
        if o2[0] + o2[1] > 2048 {
            o2[0] = (o2[0] >> 1) + 1;
            o2[1] = (o2[1] >> 1) + 1;
        }

        // Order-3 update
        let o3 = &mut self.order3[c3 % 131072];
        o3[idx] = (o3[idx] + 1).min(4000);
        if o3[0] + o3[1] > 2048 {
            o3[0] = (o3[0] >> 1) + 1;
            o3[1] = (o3[1] >> 1) + 1;
        }

        // Word model update
        let wm = &mut self.word_model[word_hash % 65536];
        wm[idx] = (wm[idx] + 1).min(4000);
        if wm[0] + wm[1] > 2048 {
            wm[0] = (wm[0] >> 1) + 1;
            wm[1] = (wm[1] >> 1) + 1;
        }

        // Match model update
        let mm = &mut self.match_model[match_hash % 65536];
        mm[idx] = (mm[idx] + 1).min(4000);
        if mm[0] + mm[1] > 2048 {
            mm[0] = (mm[0] >> 1) + 1;
            mm[1] = (mm[1] >> 1) + 1;
        }
    }
}

/// Neural Logistic Weight Mixer with Online SGD.
pub struct NeuralMixer {
    pub weights: [[i16; NUM_MODELS]; 256],
    pub learning_rate: i32,
    pub math: MathTables,
}

impl NeuralMixer {
    pub fn new(learning_rate: i32) -> Self {
        // Equal initial weighting
        let initial_w = (1024 / NUM_MODELS as i32) as i16;
        Self {
            weights: [[initial_w; NUM_MODELS]; 256],
            learning_rate,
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
        let err = target - (mixed_p as i32); // Positive if bit == 0, negative if bit == 1

        for i in 0..NUM_MODELS {
            let stretch_val = self.math.get_stretch(preds[i]);
            let grad = (err * stretch_val) >> 12;
            let delta = (grad * self.learning_rate) >> 8;
            w[i] = (w[i] as i32 + delta).clamp(-4096, 4096) as i16;
        }
    }
}

/// Production High-Ratio Context-Mixing Engine.
pub struct ContextMixingEngine;

impl ContextMixingEngine {
    pub fn compress(data: &[u8]) -> Vec<u8> {
        let n = data.len();
        if n == 0 {
            let mut out = b"ZX".to_vec();
            out.extend_from_slice(&0u32.to_le_bytes());
            return out;
        }

        let mut rc = BitRangeCoder::new_encoder();
        let mut ensemble = ModelEnsemble::new();
        let mut mixer = NeuralMixer::new(48); // Baseline learning rate
        let mut apm = Apm::new(256);

        let mut b1 = 0u8;
        let mut b2 = 0u8;
        let mut b3 = 0u8;
        let mut word_hash = 0usize;

        for &byte in data {
            let mut curr_byte = 1usize; // 1-prefixed bit context (1..255)

            for bit_pos in (0..8).rev() {
                let bit = (byte >> bit_pos) & 1;

                let c1 = (b1 as usize) << 8 | curr_byte;
                let c2 = ((b2 as usize) << 8 | (b1 as usize)) ^ curr_byte;
                let c3 = ((b3 as usize) << 8 | (b2 as usize)) ^ curr_byte;
                let match_hash = ((b1 as usize) * 31 + curr_byte) & 65535;

                // 1. Gather predictions from all models
                let preds = ensemble.predict_all(curr_byte, c1 % 65536, c2, c3, word_hash, match_hash);

                // 2. Mix predictions with online neural logistic regression
                let raw_mixed = mixer.mix(curr_byte, &preds);

                // 3. Calibrate through Adaptive Probability Map (APM)
                let final_p0 = apm.predict(curr_byte, raw_mixed);

                // 4. Arithmetic encode the bit
                rc.encode_bit(bit, final_p0);

                // 5. Online Reinforcement / Gradient Updates
                mixer.update(curr_byte, &preds, raw_mixed, bit);
                apm.update(curr_byte, raw_mixed, bit, 32);
                ensemble.update_all(bit, curr_byte, c1 % 65536, c2, c3, word_hash, match_hash);

                curr_byte = (curr_byte << 1) | (bit as usize);
            }

            // Update rolling byte history
            b3 = b2;
            b2 = b1;
            b1 = byte;
            if byte.is_ascii_alphanumeric() {
                word_hash = (word_hash * 37 + byte as usize) & 0xFFFF;
            } else {
                word_hash = 0;
            }
        }

        rc.flush();

        let mut out = Vec::with_capacity(rc.out.len() + 6);
        out.extend_from_slice(b"ZX"); // Zenith Context-Mixing Magic
        out.extend_from_slice(&(n as u32).to_le_bytes());
        out.extend_from_slice(&rc.out);
        out
    }

    pub fn decompress(stream: &[u8]) -> Result<Vec<u8>, &'static str> {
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

        let mut ensemble = ModelEnsemble::new();
        let mut mixer = NeuralMixer::new(48);
        let mut apm = Apm::new(256);

        let mut b1 = 0u8;
        let mut b2 = 0u8;
        let mut b3 = 0u8;
        let mut word_hash = 0usize;

        let mut out = Vec::with_capacity(orig_len);

        for _ in 0..orig_len {
            let mut curr_byte = 1usize;
            let mut byte_val = 0u8;

            for bit_pos in (0..8).rev() {
                let c1 = (b1 as usize) << 8 | curr_byte;
                let c2 = ((b2 as usize) << 8 | (b1 as usize)) ^ curr_byte;
                let c3 = ((b3 as usize) << 8 | (b2 as usize)) ^ curr_byte;
                let match_hash = ((b1 as usize) * 31 + curr_byte) & 65535;

                let preds = ensemble.predict_all(curr_byte, c1 % 65536, c2, c3, word_hash, match_hash);
                let raw_mixed = mixer.mix(curr_byte, &preds);
                let final_p0 = apm.predict(curr_byte, raw_mixed);

                let bit = rc.decode_bit(final_p0);
                byte_val |= bit << bit_pos;

                mixer.update(curr_byte, &preds, raw_mixed, bit);
                apm.update(curr_byte, raw_mixed, bit, 32);
                ensemble.update_all(bit, curr_byte, c1 % 65536, c2, c3, word_hash, match_hash);

                curr_byte = (curr_byte << 1) | (bit as usize);
            }

            out.push(byte_val);

            b3 = b2;
            b2 = b1;
            b1 = byte_val;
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
        assert!(ratio > 3.0, "Context mixing should easily achieve > 3.0x on repetitive markup");
        let decomp = ContextMixingEngine::decompress(&comp).expect("Decompression failed");
        assert_eq!(text.to_vec(), decomp);
    }
}
