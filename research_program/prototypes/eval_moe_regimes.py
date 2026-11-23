#!/usr/bin/env python3
"""
INV-008 Prototype: Structural Mixture-of-Experts (MoE) Regime Profiling.
Evaluates the distribution of structural regimes across Wikipedia text:
- REGIME 0: TAG (<tag...>, attributes, quotes)
- REGIME 1: NUMERIC (digits, dates, revision IDs)
- REGIME 2: MATCH (active exact repetition >= 8 bytes)
- REGIME 3: PROSE (standard natural language text)

Measures entropy and model specialization potential in each regime.
"""

import sys
import os

def analyze_regimes(file_path):
    with open(file_path, "rb") as f:
        data = f.read()

    n = len(data)
    print(f"\nAnalyzing Structural Regimes in {os.path.basename(file_path)} ({n} bytes)...")

    regime_counts = [0, 0, 0, 0]
    in_tag = False

    # Simulate 8-mer match tracker
    seen = {}
    active_match_len = 0
    match_pos = 0

    for i, byte in enumerate(data):
        # 1. Update match state
        if active_match_len >= 8:
            match_pos += 1
            if match_pos < i and data[match_pos] == byte:
                active_match_len += 1
            else:
                active_match_len = 0

        if active_match_len < 8 and i >= 8:
            w8 = bytes(data[i-8:i])
            if w8 in seen:
                cand = seen[w8]
                if cand + 8 < i and data[cand:cand+8] == w8:
                    match_pos = cand + 8
                    active_match_len = 8
            seen[w8] = i - 8

        # 2. Update tag state
        if byte == ord(b'<'):
            in_tag = True
        elif byte == ord(b'>'):
            in_tag = False

        # 3. Classify regime
        if active_match_len >= 8:
            regime = 2 # MATCH
        elif in_tag or byte == ord(b'>'):
            regime = 0 # TAG
        elif chr(byte).isdigit():
            regime = 1 # NUMERIC
        else:
            regime = 3 # PROSE

        regime_counts[regime] += 1

    names = ["TAG (<...>)", "NUMERIC (0-9)", "MATCH (L>=8)", "PROSE (Text)"]
    print(f"{'Regime Name':<20} | {'Byte Count':<10} | {'Percentage':<10}")
    print("-" * 46)
    for r in range(4):
        pct = (regime_counts[r] / n) * 100.0
        print(f"{names[r]:<20} | {regime_counts[r]:<10} | {pct:6.2f}%")

if __name__ == "__main__":
    fixtures = [
        r"E:\compress\test_15k.dat",
        r"E:\compress\corpora\enwik8\enwik8_100kb",
        r"E:\compress\scratch\enwik8_25mb_100k.dat",
    ]
    for fix in fixtures:
        if os.path.exists(fix):
            analyze_regimes(fix)
