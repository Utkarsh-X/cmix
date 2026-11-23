import re

with open('zenith/src/context_mixer.rs', 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Update RcppModel struct definition
old_rcpp_struct = """pub struct RcppModel {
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
}"""

new_rcpp_struct = """pub struct RcppModel {
    pub head: Vec<[u32; 2]>,      // Short/single head mapping K-mer hash -> [previous_prior, last_seen] (1-based offsets)
    pub head_long: Vec<[u32; 2]>, // Long head mapping K_long hash -> [previous_prior, last_seen] for H-RCPP
    pub head_2way: Vec<[u32; 4]>, // 2-way set-associative table: 262,144 sets x 4 slots (4.00 MiB)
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
}"""

assert old_rcpp_struct in code, "Failed to match old_rcpp_struct"
code = code.replace(old_rcpp_struct, new_rcpp_struct, 1)

# 2. Update RcppModel::new
old_rcpp_new = """    pub fn new(table_size: usize, conf_factor: u32, conf_factor_long: u32, min_match_len: usize, hrccp_enabled: bool, urcpp_enabled: bool, vr_enabled: bool) -> Self {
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
    }"""

new_rcpp_new = """    pub fn new(table_size: usize, conf_factor: u32, conf_factor_long: u32, min_match_len: usize, hrccp_enabled: bool, urcpp_enabled: bool, vr_enabled: bool, is_2way: bool) -> Self {
        let k = if min_match_len < 4 { 16 } else { min_match_len };
        let (s_size, l_size) = if hrccp_enabled && !urcpp_enabled {
            (table_size / 2, table_size / 2)
        } else {
            (table_size, 0)
        };
        let c_long = if conf_factor_long == 0 { conf_factor } else { conf_factor_long };
        
        let (head_1way, head_2way) = if is_2way {
            (Vec::new(), vec![[0u32; 4]; table_size / 2])
        } else {
            (vec![[0u32; 2]; s_size], Vec::new())
        };

        Self {
            head: head_1way,
            head_long: if l_size > 0 { vec![[0u32; 2]; l_size] } else { Vec::new() },
            head_2way,
            match_pos: 0,
            match_len: 0,
            expected_byte: 0,
            conf_factor,
            conf_factor_long: c_long,
            min_match_len: k,
            hrccp_enabled: hrccp_enabled && !urcpp_enabled,
            urcpp_enabled,
            vr_enabled,
            is_2way,
        }
    }"""

assert old_rcpp_new in code, "Failed to match old_rcpp_new"
code = code.replace(old_rcpp_new, new_rcpp_new, 1)

# 3. Update on_byte_start to handle is_2way
target_query_urcpp = """        if self.match_len < k {
            if self.urcpp_enabled {"""

new_query_urcpp = """        if self.match_len < k {
            if self.is_2way && self.urcpp_enabled {
                let mut found = false;
                // Priority 1: Check Long head (slots [0] and [1]) via 262k sets
                if pos >= 12 {
                    let mut h: u64 = 0xCBF29CE484222325;
                    for i in 0..12 {
                        h ^= hist.get(pos - 12 + i) as u64;
                        h = h.wrapping_mul(0x100000001B3);
                    }
                    let idx = (h as usize) & (self.head_2way.len() - 1);
                    let mut best_cand = 0u32;
                    let mut best_way = 0usize;
                    let mut best_util = 0u32;
                    for way in 0..2 {
                        let c = self.head_2way[idx][way];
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
                    if found && self.vr_enabled {
                        let new_util = best_util.saturating_add(2).min(15);
                        self.head_2way[idx][best_way] = (new_util << 28) | (best_cand & 0x0FFFFFFF);
                    }
                }

                // Priority 2: Check Short head (slots [2] and [3]) via 262k sets
                if !found && pos >= k {
                    let mut h: u64 = 0xCBF29CE484222325;
                    for i in 0..k {
                        h ^= hist.get(pos - k + i) as u64;
                        h = h.wrapping_mul(0x100000001B3);
                    }
                    let idx = (h as usize) & (self.head_2way.len() - 1);
                    let mut best_cand = 0u32;
                    let mut best_way = 2usize;
                    let mut best_util = 0u32;
                    for way in 2..4 {
                        let c = self.head_2way[idx][way];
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
                    if found && self.vr_enabled {
                        let new_util = best_util.saturating_add(2).min(15);
                        self.head_2way[idx][best_way] = (new_util << 28) | (best_cand & 0x0FFFFFFF);
                    }
                }
            } else if self.urcpp_enabled {"""

assert target_query_urcpp in code, "Failed to match target_query_urcpp"
code = code.replace(target_query_urcpp, new_query_urcpp, 1)

# 4. Update on_byte_start table insertion to handle is_2way
target_insert_urcpp = """        if self.urcpp_enabled {
            if pos >= 12 {"""

new_insert_urcpp = """        if self.is_2way && self.urcpp_enabled {
            // 2-Way set-associative insertion for Long head (slots [0] and [1])
            if pos >= 12 {
                let mut h: u64 = 0xCBF29CE484222325;
                for i in 0..12 {
                    h ^= hist.get(pos - 12 + i) as u64;
                    h = h.wrapping_mul(0x100000001B3);
                }
                let idx = (h as usize) & (self.head_2way.len() - 1);
                let new_val = ((pos - 12 + 1) as u32) & 0x0FFFFFFF;
                let c0 = self.head_2way[idx][0];
                let c1 = self.head_2way[idx][1];

                let mut matched_way = None;
                for way in 0..2 {
                    let c = self.head_2way[idx][way];
                    if c != 0 {
                        let start = ((c & 0x0FFFFFFF) as usize) - 1;
                        if hist.is_range_valid(start, 12) {
                            let mut same = true;
                            for i in 0..12 {
                                if hist.get(start + i) != hist.get(pos - 12 + i) {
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

                if let Some(way) = matched_way {
                    let old = self.head_2way[idx][way];
                    let util = (old >> 28) & 0x0F;
                    let new_util = util.saturating_add(1).min(15);
                    self.head_2way[idx][way] = (new_util << 28) | new_val;
                } else {
                    let s0_valid = c0 != 0 && hist.is_range_valid(((c0 & 0x0FFFFFFF) as usize) - 1, 12);
                    let s1_valid = c1 != 0 && hist.is_range_valid(((c1 & 0x0FFFFFFF) as usize) - 1, 12);

                    if !s0_valid {
                        self.head_2way[idx][0] = (1 << 28) | new_val;
                    } else if !s1_valid {
                        self.head_2way[idx][1] = (1 << 28) | new_val;
                    } else {
                        let u0 = (c0 >> 28) & 0x0F;
                        let u1 = (c1 >> 28) & 0x0F;
                        let victim = if u0 <= u1 { 0 } else { 1 };
                        let victim_u = if victim == 0 { u0 } else { u1 };
                        let victim_c = if victim == 0 { c0 } else { c1 };
                        if victim_u <= 1 {
                            self.head_2way[idx][victim] = (1 << 28) | new_val;
                        } else {
                            self.head_2way[idx][victim] = ((victim_u - 1) << 28) | (victim_c & 0x0FFFFFFF);
                        }
                    }
                }
            }

            // 2-Way set-associative insertion for Short head (slots [2] and [3])
            if pos >= k {
                let mut h: u64 = 0xCBF29CE484222325;
                for i in 0..k {
                    h ^= hist.get(pos - k + i) as u64;
                    h = h.wrapping_mul(0x100000001B3);
                }
                let idx = (h as usize) & (self.head_2way.len() - 1);
                let new_val = ((pos - k + 1) as u32) & 0x0FFFFFFF;
                let c2 = self.head_2way[idx][2];
                let c3 = self.head_2way[idx][3];

                let mut matched_way = None;
                for way in 2..4 {
                    let c = self.head_2way[idx][way];
                    if c != 0 {
                        let start = ((c & 0x0FFFFFFF) as usize) - 1;
                        if hist.is_range_valid(start, k) {
                            let mut same = true;
                            for i in 0..k {
                                if hist.get(start + i) != hist.get(pos - k + i) {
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

                if let Some(way) = matched_way {
                    let old = self.head_2way[idx][way];
                    let util = (old >> 28) & 0x0F;
                    let new_util = util.saturating_add(1).min(15);
                    self.head_2way[idx][way] = (new_util << 28) | new_val;
                } else {
                    let s2_valid = c2 != 0 && hist.is_range_valid(((c2 & 0x0FFFFFFF) as usize) - 1, k);
                    let s3_valid = c3 != 0 && hist.is_range_valid(((c3 & 0x0FFFFFFF) as usize) - 1, k);

                    if !s2_valid {
                        self.head_2way[idx][2] = (1 << 28) | new_val;
                    } else if !s3_valid {
                        self.head_2way[idx][3] = (1 << 28) | new_val;
                    } else {
                        let u2 = (c2 >> 28) & 0x0F;
                        let u3 = (c3 >> 28) & 0x0F;
                        let victim = if u2 <= u3 { 2 } else { 3 };
                        let victim_u = if victim == 2 { u2 } else { u3 };
                        let victim_c = if victim == 2 { c2 } else { c3 };
                        if victim_u <= 1 {
                            self.head_2way[idx][victim] = (1 << 28) | new_val;
                        } else {
                            self.head_2way[idx][victim] = ((victim_u - 1) << 28) | (victim_c & 0x0FFFFFFF);
                        }
                    }
                }
            }
        } else if self.urcpp_enabled {
            if pos >= 12 {"""

assert target_insert_urcpp in code, "Failed to match target_insert_urcpp"
code = code.replace(target_insert_urcpp, new_insert_urcpp, 1)

# 5. Add rcpp_2way_associative to MixerConfig
target_cfg_field = """    #[serde(default = "default_false")]
    pub rcpp_vr_enabled: bool,"""

new_cfg_field = """    #[serde(default = "default_false")]
    pub rcpp_vr_enabled: bool,
    #[serde(default = "default_false")]
    pub rcpp_2way_associative: bool,"""

assert target_cfg_field in code, "Failed to match target_cfg_field"
code = code.replace(target_cfg_field, new_cfg_field, 1)

target_cfg_default = """            rcpp_vr_enabled: true,"""
new_cfg_default = """            rcpp_vr_enabled: true,
            rcpp_2way_associative: false,"""
assert target_cfg_default in code, "Failed to match target_cfg_default"
code = code.replace(target_cfg_default, new_cfg_default, 1)

# 6. Update ModelEnsemble::new to pass config.rcpp_2way_associative
old_ens_new = """impl ModelEnsemble {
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
    }"""

new_ens_new = """impl ModelEnsemble {
    pub fn new(conf_factor: u32, rcpp_conf_factor: u32, rcpp_conf_factor_long: u32, rcpp_min_len: usize, rcpp_window_size: usize, hrccp_enabled: bool, urcpp_enabled: bool, vr_enabled: bool, is_2way: bool) -> Self {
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
            rcpp_model: RcppModel::new(524288, rcpp_conf_factor, rcpp_conf_factor_long, rcpp_min_len, hrccp_enabled, urcpp_enabled, vr_enabled, is_2way),
            history: CircularHistory::new(rcpp_window_size),
        }
    }"""

assert old_ens_new in code, "Failed to match old_ens_new"
code = code.replace(old_ens_new, new_ens_new, 1)

# 7. Update ModelEnsemble::new call in ContextMixingEngine::compress_stream and decompress_stream
old_call = """            config.rcpp_vr_enabled,
        );"""
new_call = """            config.rcpp_vr_enabled,
            config.rcpp_2way_associative,
        );"""

code = code.replace(old_call, new_call)

with open('zenith/src/context_mixer.rs', 'w', encoding='utf-8') as f:
    f.write(code)

print("Successfully applied 2-way associative retrieval updates to context_mixer.rs")
