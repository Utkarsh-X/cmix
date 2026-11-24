import os

SRC = "zenith/src/context_mixer.rs"

with open(SRC, "r", encoding="utf-8") as f:
    code = f.read()

# 1. Update MatchModel::on_byte_start
target_match = """        if self.match_len < 4 && pos >= 4 {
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
        }"""

replacement_match = """        if self.match_len < 4 && pos >= 4 {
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
        }"""

assert target_match in code, "Failed to find target_match in context_mixer.rs"
code = code.replace(target_match, replacement_match, 1)

# 2. Update RcppModel::on_byte_start query and insertion
target_rcpp_lookup = """        // 2. If no active match and history has >= k bytes, query hash table
        if self.match_len < k {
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
            } else if self.urcpp_enabled {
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
                }"""

replacement_rcpp_lookup = """        // 2. If no active match and history has >= k bytes, query hash table
        if self.match_len < k {
            if self.is_2way && self.urcpp_enabled {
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
                }"""

assert target_rcpp_lookup in code, "Failed to find target_rcpp_lookup in context_mixer.rs"
code = code.replace(target_rcpp_lookup, replacement_rcpp_lookup, 1)

# 3. Update RcppModel insertion (lines 928-1129)
target_rcpp_insert = """        if self.is_2way && self.urcpp_enabled {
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
        }"""

replacement_rcpp_insert = """        if self.is_2way && self.urcpp_enabled {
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
        }"""

assert target_rcpp_insert in code, "Failed to find target_rcpp_insert in context_mixer.rs"
code = code.replace(target_rcpp_insert, replacement_rcpp_insert, 1)

with open(SRC, "w", encoding="utf-8") as f:
    f.write(code)

print("Modular Delta addressing applied successfully to context_mixer.rs!")
