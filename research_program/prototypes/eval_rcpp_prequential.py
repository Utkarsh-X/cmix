#!/usr/bin/env python3
"""
Retrieval-Conditioned Prediction (RCPP) Offline Prequential Scoring Harness
Artifact ID: RP-PROTO-001
Associated Dossier: RP-ARCH-001 (RETRIEVAL_CONDITIONED_PREDICTION_DOSSIER.md)

Evaluates the theoretical and empirical bit-rate reduction (BPC) achievable by
augmenting a local n-gram context model with non-local exact-match phrase retrieval.
Runs purely prequentially: predictions at byte t use only data from [0, t-1].
"""

import sys
import os
import math
import time
from collections import defaultdict

def evaluate_rcpp(data: bytes, min_match_len: int = 16, alpha_max: float = 0.95, warmup_bytes: int = 0):
    """
    Evaluates prequential cross-entropy on data with:
    1. Local baseline predictor: Adaptive Order-3 / Order-4 Markov model.
    2. RCPP retrieval predictor: Hash-indexed exact phrase retrieval from decoded history.
    3. Blended predictor: Mixture of local and retrieval models.
    If warmup_bytes > 0, the first warmup_bytes are ingested into the models and index
    WITHOUT scoring, and evaluation statistics are recorded only for the remaining bytes.
    """
    n = len(data)
    if n == 0 or warmup_bytes >= n:
        return {}

    # Local predictor: order-3 context counts
    order3_counts = defaultdict(lambda: defaultdict(int))
    order2_counts = defaultdict(lambda: defaultdict(int))
    order1_counts = defaultdict(lambda: defaultdict(int))
    order0_counts = defaultdict(int)
    total_order0 = 0

    retrieval_index = defaultdict(list)
    K = min_match_len

    total_bits_local = 0.0
    total_bits_retrieval = 0.0
    total_bits_blended = 0.0

    retrieval_active_bytes = 0
    retrieval_correct_bytes = 0
    match_lengths = []

    start_time = time.time()

    active_match_pos = -1
    active_match_len = 0

    eval_bytes = n - warmup_bytes

    for t in range(n):
        actual_byte = data[t]
        is_eval = (t >= warmup_bytes)

        # -------------------------------------------------------------
        # 1. Local Baseline Prediction P_local(actual_byte)
        # -------------------------------------------------------------
        c3 = data[t-3:t] if t >= 3 else None
        c2 = data[t-2:t] if t >= 2 else None
        c1 = data[t-1:t] if t >= 1 else None

        o3 = order3_counts.get(c3) if c3 else None
        o2 = order2_counts.get(c2) if c2 else None
        o1 = order1_counts.get(c1) if c1 else None

        p0 = (order0_counts[actual_byte] + 1.0) / (total_order0 + 256.0)
        p1 = (o1[actual_byte] + 1.0) / (o1['__total__'] + 256.0) if o1 else p0
        p2 = (o2[actual_byte] + 1.0) / (o2['__total__'] + 256.0) if o2 else p1
        p3 = (o3[actual_byte] + 1.0) / (o3['__total__'] + 256.0) if o3 else p2

        p_local = 0.50 * p3 + 0.25 * p2 + 0.15 * p1 + 0.10 * p0
        p_local = max(1e-7, min(1.0 - 1e-7, p_local))

        if is_eval:
            bits_local = -math.log2(p_local)
            total_bits_local += bits_local

        # -------------------------------------------------------------
        # 2. RCPP Retrieval Prediction P_ret(actual_byte)
        # -------------------------------------------------------------
        predicted_byte = None
        match_len = 0

        if active_match_pos >= 0 and active_match_len >= K:
            cand_pos = active_match_pos + active_match_len
            if cand_pos < t:
                predicted_byte = data[cand_pos]
                match_len = active_match_len

        if (predicted_byte is None or match_len < K) and t >= K:
            query = data[t-K:t]
            hits = retrieval_index.get(query)
            if hits:
                best_hit = hits[-1]
                l = K
                while t - l - 1 >= 0 and best_hit - (l - K) - 1 >= 0 and data[t - l - 1] == data[best_hit - (l - K) - 1]:
                    l += 1
                active_match_pos = best_hit - (l - K)
                active_match_len = l
                cand_pos = active_match_pos + active_match_len
                if cand_pos < t:
                    predicted_byte = data[cand_pos]
                    match_len = active_match_len

        if predicted_byte is not None and match_len >= K:
            if is_eval:
                retrieval_active_bytes += 1
                if predicted_byte == actual_byte:
                    retrieval_correct_bytes += 1
                match_lengths.append(match_len)

            conf = 1.0 - 1.0 / (1.0 + math.exp((min(match_len, 64) - K) / 8.0))
            conf = min(alpha_max, max(0.20, conf))

            p_ret = conf if actual_byte == predicted_byte else (1.0 - conf) / 255.0
            alpha = conf
        else:
            p_ret = p_local
            alpha = 0.0

        p_ret = max(1e-7, min(1.0 - 1e-7, p_ret))

        if is_eval:
            bits_ret = -math.log2(p_ret)
            total_bits_retrieval += bits_ret

        # -------------------------------------------------------------
        # 3. Blended Prediction P_blend(actual_byte)
        # -------------------------------------------------------------
        p_blend = (1.0 - alpha) * p_local + alpha * p_ret
        p_blend = max(1e-7, min(1.0 - 1e-7, p_blend))

        if is_eval:
            bits_blend = -math.log2(p_blend)
            total_bits_blended += bits_blend

        # -------------------------------------------------------------
        # 4. Update Causal State (Local Counts & Index)
        # -------------------------------------------------------------
        if active_match_pos >= 0:
            expected_here = data[active_match_pos + active_match_len] if (active_match_pos + active_match_len) < t else None
            if expected_here == actual_byte:
                active_match_len += 1
            else:
                active_match_pos = -1
                active_match_len = 0

        order0_counts[actual_byte] += 1
        total_order0 += 1
        if c1:
            order1_counts[c1][actual_byte] += 1
            order1_counts[c1]['__total__'] += 1
        if c2:
            order2_counts[c2][actual_byte] += 1
            order2_counts[c2]['__total__'] += 1
        if c3:
            order3_counts[c3][actual_byte] += 1
            order3_counts[c3]['__total__'] += 1

        if t >= K:
            kmer = data[t - K:t]
            retrieval_index[kmer].append(t - K)

    elapsed = time.time() - start_time

    bpc_local = total_bits_local / eval_bytes
    bpc_ret = total_bits_retrieval / eval_bytes
    bpc_blend = total_bits_blended / eval_bytes

    delta_bits = total_bits_local - total_bits_blended
    delta_bytes = delta_bits / 8.0

    accuracy = (retrieval_correct_bytes / retrieval_active_bytes * 100.0) if retrieval_active_bytes > 0 else 0.0
    coverage = (retrieval_active_bytes / eval_bytes * 100.0)

    avg_match_len = (sum(match_lengths) / len(match_lengths)) if match_lengths else 0.0

    return {
        "warmup_bytes": warmup_bytes,
        "bytes_evaluated": eval_bytes,
        "elapsed_sec": round(elapsed, 2),
        "bpc_local": round(bpc_local, 4),
        "bpc_retrieval": round(bpc_ret, 4),
        "bpc_blended": round(bpc_blend, 4),
        "delta_bits": round(delta_bits, 1),
        "delta_bytes": round(delta_bytes, 1),
        "retrieval_coverage_pct": round(coverage, 2),
        "retrieval_accuracy_pct": round(accuracy, 2),
        "avg_match_length": round(avg_match_len, 1),
    }

def main():
    if len(sys.argv) < 2:
        print("Usage: eval_rcpp_prequential.py <corpus_file> [slice_size] [offset]")
        sys.exit(1)

    file_path = sys.argv[1]
    slice_size = int(sys.argv[2]) if len(sys.argv) > 2 else 100000
    offset = int(sys.argv[3]) if len(sys.argv) > 3 else 0

    if not os.path.exists(file_path):
        print(f"Error: file not found: {file_path}")
        sys.exit(1)

    print(f"Loading {slice_size} bytes from {file_path} at offset {offset}...")
    with open(file_path, "rb") as f:
        f.seek(offset)
        data = f.read(slice_size)

    print(f"Read {len(data)} bytes. Running prequential RCPP simulation...")
    res = evaluate_rcpp(data, min_match_len=16)

    print("\n============================================================")
    print("      RCPP PREQUENTIAL EVALUATION REPORT")
    print("============================================================")
    print(f"Evaluated bytes:           {res['bytes_evaluated']:,} B")
    print(f"Elapsed time:              {res['elapsed_sec']} s")
    print(f"Local Markov BPC:          {res['bpc_local']:.4f} bpc ({res['bytes_evaluated'] * res['bpc_local'] / 8:.1f} B)")
    print(f"Blended RCPP BPC:          {res['bpc_blended']:.4f} bpc ({res['bytes_evaluated'] * res['bpc_blended'] / 8:.1f} B)")
    print(f"Entropy Reduction (BPC):   {res['bpc_local'] - res['bpc_blended']:.4f} bpc")
    print(f"Total Bit Savings:         {res['delta_bits']:.1f} bits")
    print(f"Net Payload Reduction:     -{res['delta_bytes']:.1f} bytes ({(res['delta_bytes'] / (res['bytes_evaluated'] * res['bpc_local'] / 8) * 100):.2f}% gain)")
    print("------------------------------------------------------------")
    print(f"Retrieval Coverage:        {res['retrieval_coverage_pct']:.2f}% of input bytes")
    print(f"Retrieval Prediction Acc:  {res['retrieval_accuracy_pct']:.2f}%")
    print(f"Average Match Length:      {res['avg_match_length']:.1f} bytes")
    print("============================================================")

if __name__ == "__main__":
    main()
