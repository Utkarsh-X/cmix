import os

SRC = "zenith/src/context_mixer.rs"

tests_code = """
    #[test]
    fn test_modular_delta_28bit_boundary() {
        let mut hist = CircularHistory::new(4 * 1024 * 1024);
        let mut rcpp = RcppModel::new(524288, 45, 0, 6, false, true, true, true);
        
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
        let mut rcpp = RcppModel::new(524288, 45, 0, 6, false, true, true, true);
        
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
        let mut rcpp = RcppModel::new(524288, 45, 0, 6, false, true, true, true);
        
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
        let mut rcpp = RcppModel::new(524288, 45, 0, 6, false, true, true, true);
        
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
}
"""

with open(SRC, "r", encoding="utf-8") as f:
    code = f.read()

# Replace the closing brace of mod tests
last_brace_idx = code.rfind("}")
assert last_brace_idx != -1

# Find the second to last brace if last brace is closing the file
mod_tests_idx = code.rfind("mod tests {")
assert mod_tests_idx != -1

# Insert before the closing brace of mod tests
end_of_mod_tests = code.rfind("}")
code = code[:end_of_mod_tests] + tests_code

with open(SRC, "w", encoding="utf-8") as f:
    f.write(code)

print("Boundary tests appended successfully to context_mixer.rs!")
