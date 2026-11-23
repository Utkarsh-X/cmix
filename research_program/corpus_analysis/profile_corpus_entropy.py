import os
import sys
import math
import collections
import time
import json

def compute_n_gram_entropies(data, max_order=4):
    """
    Computes empirical conditional entropy H(X_t | X_{t-k..t-1}) for k in 0..max_order.
    Using standard Shannon formula: H(X | C) = - sum_{c, x} P(c, x) * log2 P(x | c).
    """
    results = {}
    N = len(data)
    if N == 0:
        return results

    # Order 0: H(X)
    counts0 = collections.Counter(data)
    h0 = -sum((cnt / N) * math.log2(cnt / N) for cnt in counts0.values())
    results["H0_bits_per_byte"] = round(h0, 4)

    for order in range(1, max_order + 1):
        context_counts = collections.defaultdict(collections.Counter)
        for i in range(order, N):
            ctx = bytes(data[i-order:i])
            nxt = data[i]
            context_counts[ctx][nxt] += 1
        
        total_transitions = N - order
        cond_entropy = 0.0
        for ctx, nxt_counts in context_counts.items():
            ctx_total = sum(nxt_counts.values())
            ctx_prob = ctx_total / total_transitions
            ctx_h = -sum((cnt / ctx_total) * math.log2(cnt / ctx_total) for cnt in nxt_counts.values())
            cond_entropy += ctx_prob * ctx_h
        results[f"H{order}_bits_per_byte"] = round(cond_entropy, 4)

    return results

def classify_text_composition(data):
    """
    Classifies bytes into:
    - XML tags and entities (<...>, &...;)
    - Wikitext markup ([[...]], {{...}}, {|, |}, etc.)
    - Numeric / punctuation
    - Natural language alphabetic prose
    """
    N = len(data)
    in_xml_tag = False
    in_wiki_link = False
    in_wiki_template = False
    in_wiki_table = False

    xml_bytes = 0
    wiki_bytes = 0
    prose_alpha_bytes = 0
    whitespace_bytes = 0
    numeric_bytes = 0
    punct_other_bytes = 0

    i = 0
    while i < N:
        b = data[i]
        c = chr(b) if b < 128 else '?'

        # Detect XML tag start/end
        if c == '<':
            in_xml_tag = True
            xml_bytes += 1
            i += 1
            continue
        elif in_xml_tag:
            xml_bytes += 1
            if c == '>':
                in_xml_tag = False
            i += 1
            continue

        # Detect Wikitext double bracket / brace
        if i + 1 < N:
            two = data[i:i+2]
            if two == b'[[' or two == b']]':
                wiki_bytes += 2
                in_wiki_link = (two == b'[[')
                i += 2
                continue
            elif two == b'{{' or two == b'}}':
                wiki_bytes += 2
                in_wiki_template = (two == b'{{')
                i += 2
                continue
            elif two == b'{|' or two == b'|}':
                wiki_bytes += 2
                in_wiki_table = (two == b'{|')
                i += 2
                continue

        if in_wiki_link or in_wiki_template or in_wiki_table:
            wiki_bytes += 1
        elif c.isalpha():
            prose_alpha_bytes += 1
        elif c.isspace():
            whitespace_bytes += 1
        elif c.isdigit():
            numeric_bytes += 1
        else:
            punct_other_bytes += 1
        i += 1

    return {
        "xml_pct": round(100.0 * xml_bytes / N, 2),
        "wiki_markup_pct": round(100.0 * wiki_bytes / N, 2),
        "prose_alpha_pct": round(100.0 * prose_alpha_bytes / N, 2),
        "whitespace_pct": round(100.0 * whitespace_bytes / N, 2),
        "numeric_pct": round(100.0 * numeric_bytes / N, 2),
        "other_pct": round(100.0 * punct_other_bytes / N, 2),
    }

def analyze_repetition_structure(slice_data, full_corpus, slice_offset, min_match=16):
    """
    Evaluates long-range exact repetitions:
    For every 32-byte chunk in slice_data, determine whether it occurs:
    - Locally in the slice preceding the chunk.
    - Globally in full_corpus preceding the slice offset.
    """
    chunk_size = 32
    step = 16
    local_hits = 0
    global_distant_hits = 0
    total_chunks = 0

    # Build local prefix hash map
    local_map = collections.defaultdict(list)
    
    # We will sample positions in slice_data
    for pos in range(0, len(slice_data) - chunk_size, step):
        total_chunks += 1
        chunk = bytes(slice_data[pos:pos+chunk_size])
        
        # Check if chunk occurred locally earlier
        if chunk in local_map:
            local_hits += 1
        else:
            # Check if chunk occurred in global history before slice_offset
            # To be efficient, check a rolling find or sample
            global_pos = full_corpus.find(chunk, 0, slice_offset)
            if global_pos != -1:
                global_distant_hits += 1

        local_map[chunk].append(pos)

    return {
        "total_32b_probes": total_chunks,
        "local_repeat_rate_pct": round(100.0 * local_hits / total_chunks, 2),
        "global_long_range_hit_rate_pct": round(100.0 * global_distant_hits / total_chunks, 2),
        "combined_exact_repeat_rate_pct": round(100.0 * (local_hits + global_distant_hits) / total_chunks, 2)
    }

def analyze_vocabulary(data):
    # Split into words of [a-zA-Z]
    text = data.decode("utf-8", errors="replace")
    import re
    words = re.findall(r'[A-Za-z]{2,}', text)
    counts = collections.Counter(words)
    return {
        "total_words": len(words),
        "unique_words": len(counts),
        "top_5_words": counts.most_common(5),
        "hapax_legomena_ratio": round(sum(1 for c in counts.values() if c == 1) / max(1, len(counts)), 4)
    }

def main():
    corpus_path = "E:/compress/corpora/enwik8/enwik8"
    if not os.path.exists(corpus_path):
        print(f"Error: Corpus not found at {corpus_path}")
        sys.exit(1)

    print(f"Reading corpus: {corpus_path}...")
    t0 = time.time()
    with open(corpus_path, "rb") as f:
        full_corpus = f.read()
    print(f"Loaded {len(full_corpus):,} bytes in {time.time() - t0:.2f}s.")

    slice_size = 100_000
    offsets = [
        (0, "Slice 0 [0 - 100 KB] (Canonical Tier 2 Fixture)"),
        (25_000_000, "Slice 1 [25.0 MB - 25.1 MB] (Mid-Corpus Early)"),
        (50_000_000, "Slice 2 [50.0 MB - 50.1 MB] (Mid-Corpus Median)"),
        (75_000_000, "Slice 3 [75.0 MB - 75.1 MB] (Held-Out Scale Slice)")
    ]

    report = {
        "analysis_timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "corpus_total_bytes": len(full_corpus),
        "slice_size_bytes": slice_size,
        "slices": {}
    }

    print("\nStarting multi-region profiling...")
    for offset, name in offsets:
        t_slice = time.time()
        print(f"\n--- Profiling {name} ---")
        sdata = full_corpus[offset:offset+slice_size]
        
        print("  Computing n-gram conditional entropies (H0 to H4)...")
        entropies = compute_n_gram_entropies(sdata, max_order=4)
        
        print("  Classifying text composition...")
        comp = classify_text_composition(sdata)

        print("  Analyzing vocabulary & hapax ratio...")
        vocab = analyze_vocabulary(sdata)

        print("  Evaluating long-range exact repetitions (32-byte chunks)...")
        rep = analyze_repetition_structure(sdata, full_corpus, offset, min_match=16)

        slice_result = {
            "name": name,
            "offset": offset,
            "entropies": entropies,
            "composition": comp,
            "vocabulary": vocab,
            "repetition_32b": rep,
            "profiling_time_seconds": round(time.time() - t_slice, 2)
        }
        report["slices"][f"offset_{offset}"] = slice_result
        print(f"  Finished in {slice_result['profiling_time_seconds']}s.")
        print(f"  H0={entropies['H0_bits_per_byte']} bpc, H1={entropies['H1_bits_per_byte']} bpc, H4={entropies['H4_bits_per_byte']} bpc")
        print(f"  Composition: Prose={comp['prose_alpha_pct']}%, XML={comp['xml_pct']}%, Wiki={comp['wiki_markup_pct']}%")
        print(f"  32B Repeats: Local={rep['local_repeat_rate_pct']}%, Distant Global={rep['global_long_range_hit_rate_pct']}%")

    out_json = "E:/compress/research_program/corpus_analysis/multi_region_entropy_profile.json"
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"\nSaved raw profile JSON to {out_json}")

if __name__ == "__main__":
    main()
