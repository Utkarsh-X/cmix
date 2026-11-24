#!/usr/bin/env python3
"""
Integrate 4-Way Set Associativity and 2-Choice Skewed Associativity into zenith/src/context_mixer.rs
Strict 4.00 MiB memory parity:
- Mode 1: 1-Way Direct-Mapped: 524,288 sets x 2 slots = 4.00 MiB
- Mode 2: 2-Way Set-Associative: 262,144 sets x 4 slots = 4.00 MiB (Default Champion)
- Mode 4: 4-Way Set-Associative: 131,072 sets x 8 slots = 4.00 MiB
- Mode 5: 2-Choice Skewed Associative: 262,144 sets x 4 slots = 4.00 MiB
"""

from pathlib import Path

FILE_PATH = Path("zenith/src/context_mixer.rs")
content = FILE_PATH.read_text(encoding="utf-8")

# 1. Update RcppModel struct fields
old_struct = """pub struct RcppModel {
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

new_struct = """pub struct RcppModel {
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
}"""

assert old_struct in content, "Failed to find old RcppModel struct"
content = content.replace(old_struct, new_struct, 1)

# 2. Update RcppModel::new constructor
old_new_fn = """impl RcppModel {
    pub fn new(table_size: usize, conf_factor: u32, conf_factor_long: u32, min_match_len: usize, hrccp_enabled: bool, urcpp_enabled: bool, vr_enabled: bool, is_2way: bool) -> Self {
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

new_new_fn = """impl RcppModel {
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
    }"""

assert old_new_fn in content, "Failed to find old RcppModel::new fn"
content = content.replace(old_new_fn, new_new_fn, 1)

# 3. Add skewed hash functions
skewed_helpers = """#[inline(always)]
fn hash_kmer_skewed_b(hist: &CircularHistory, start: usize, len: usize) -> u64 {
    let mut h: u64 = 0x517CC1B727220A95;
    for i in 0..len {
        h ^= hist.get(start + i) as u64;
        h = h.rotate_left(5).wrapping_mul(0x27D4EB2F165667C5);
    }
    h
}
"""

if "fn hash_kmer_skewed_b" not in content:
    content = content.replace("impl RcppModel {", skewed_helpers + "\nimpl RcppModel {", 1)

# 4. Insert 4-Way and Skewed Query logic in on_byte_start
old_query_branch = """        // 2. If no active match and history has >= k bytes, query hash table
        if self.match_len < k {
            if self.is_2way && self.urcpp_enabled {"""

new_query_branch = """        // 2. If no active match and history has >= k bytes, query hash table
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
            } else if self.is_2way && self.urcpp_enabled {"""

assert old_query_branch in content, "Failed to find old query branch"
content = content.replace(old_query_branch, new_query_branch, 1)

# 5. Insert 4-Way and Skewed Insertion logic in on_byte_end
old_insert_branch = """        if self.is_2way && self.urcpp_enabled {
            // 2-Way set-associative insertion for Long head (slots [0] and [1])"""

new_insert_branch = """        if self.assoc_mode == 4 && self.urcpp_enabled {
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
            // 2-Way set-associative insertion for Long head (slots [0] and [1])"""

assert old_insert_branch in content, "Failed to find old insert branch"
content = content.replace(old_insert_branch, new_insert_branch, 1)

# 6. Update MixerConfig struct
old_config = """    pub rcpp_vr_enabled: bool,
    #[serde(default = "default_true")]
    pub rcpp_2way_associative: bool,"""

new_config = """    pub rcpp_vr_enabled: bool,
    #[serde(default = "default_true")]
    pub rcpp_2way_associative: bool,
    #[serde(default = "default_assoc_mode")]
    pub rcpp_assoc_mode: u8,"""

assert old_config in content, "Failed to find old MixerConfig fields"
content = content.replace(old_config, new_config, 1)

# Add default_assoc_mode fn
content = content.replace(
    "fn default_true() -> bool {",
    "fn default_assoc_mode() -> u8 {\n    2\n}\n\nfn default_true() -> bool {"
)

# 7. Update MixerConfig::default()
old_default = """            urcpp_enabled: true,
            rcpp_vr_enabled: true,
            rcpp_2way_associative: true,"""

new_default = """            urcpp_enabled: true,
            rcpp_vr_enabled: true,
            rcpp_2way_associative: true,
            rcpp_assoc_mode: 2,"""

assert old_default in content, "Failed to find MixerConfig::default()"
content = content.replace(old_default, new_default, 1)

# 8. Update ModelEnsemble::new
old_ensemble_new = """impl ModelEnsemble {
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

new_ensemble_new = """impl ModelEnsemble {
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
    }"""

assert old_ensemble_new in content, "Failed to find old ModelEnsemble::new"
content = content.replace(old_ensemble_new, new_ensemble_new, 1)

# 9. Update ModelEnsemble::new call sites in compress_stream and decompress_stream
old_call1 = """            config.hrccp_enabled,
            config.urcpp_enabled,
            config.rcpp_vr_enabled,
            config.rcpp_2way_associative,
        );"""

new_call1 = """            config.hrccp_enabled,
            config.urcpp_enabled,
            config.rcpp_vr_enabled,
            config.rcpp_2way_associative,
            config.rcpp_assoc_mode,
        );"""

assert content.count(old_call1) == 2, f"Expected 2 call sites for ModelEnsemble::new, found {content.count(old_call1)}"
content = content.replace(old_call1, new_call1)

# 10. Update unit test calls to RcppModel::new in tests module
old_test_call = "RcppModel::new(524288, 45, 0, 6, false, true, true, true)"
new_test_call = "RcppModel::new(524288, 45, 0, 6, false, true, true, true, 2)"
content = content.replace(old_test_call, new_test_call)

FILE_PATH.write_text(content, encoding="utf-8")
print("[+] Successfully updated zenith/src/context_mixer.rs with 4-way and skewed associativity modes!")
