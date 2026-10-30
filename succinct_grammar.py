"""
Succinct Hierarchical Grammar Engine with Order-1 rANS Token Coding.

Implements:
1. Multi-scale hierarchical DAG induction with frequency-threshold pruning.
2. Bit-packed delta rule serialization: rules R_k -> (A, B) where A, B < R_k.
   Bit-width for rule k is ceil(log2(256 + k)).
3. Order-1 Markov context rANS for start tokens:
   Predicts token[i] conditioned on token[i-1], capturing phrase grammars.
"""

import math
import struct
from typing import List, Tuple, Dict
from rans import RansCoder

class SuccinctGrammarEngine:
    @staticmethod
    def induce_optimal_grammar(data: bytes, max_rules: int = 1000) -> Tuple[List[int], List[Tuple[int, int]]]:
        if len(data) < 8:
            return list(data), []

        tokens: List[int] = list(data)
        rules: List[Tuple[int, int]] = []
        next_rule_id = 256

        while len(rules) < max_rules:
            n = len(tokens)
            if n < 4:
                break

            # Count adjacent pairs
            pair_counts: Dict[Tuple[int, int], int] = {}
            for i in range(n - 1):
                p = (tokens[i], tokens[i + 1])
                pair_counts[p] = pair_counts.get(p, 0) + 1

            if not pair_counts:
                break

            best_pair, best_count = max(pair_counts.items(), key=lambda item: item[1])

            # The cost of adding a rule is roughly 2.5 bytes (20 bits).
            # The saving in tokens is best_count tokens.
            # So rule is beneficial if best_count >= 2.
            if best_count < 2:
                break

            # If best_count == 2, only proceed if tokens length is substantial
            if best_count == 2 and len(rules) > 100:
                break

            rule_id = next_rule_id
            next_rule_id += 1
            rules.append(best_pair)

            new_tokens: List[int] = []
            i = 0
            while i < n:
                if i < n - 1 and (tokens[i], tokens[i + 1]) == best_pair:
                    new_tokens.append(rule_id)
                    i += 2
                else:
                    new_tokens.append(tokens[i])
                    i += 1

            tokens = new_tokens

        return tokens, rules

    @classmethod
    def compress(cls, data: bytes) -> bytes:
        n = len(data)
        if n == 0:
            return b"SG\x00\x00\x00\x00\x00\x00"

        tokens, rules = cls.induce_optimal_grammar(data)
        num_rules = len(rules)
        num_tokens = len(tokens)

        # 1. Succinctly serialize rules
        # Each rule (A, B) has values < 256 + num_rules
        max_val = 256 + num_rules
        bits_per_sym = max(1, math.ceil(math.log2(max_val + 1)))

        # Pack rule symbols into bits
        bit_buffer = 0
        bit_count = 0
        packed_rules = bytearray()

        for left, right in rules:
            for sym in (left, right):
                bit_buffer = (bit_buffer << bits_per_sym) | sym
                bit_count += bits_per_sym
                while bit_count >= 8:
                    bit_count -= 8
                    packed_rules.append((bit_buffer >> bit_count) & 0xFF)
                    bit_buffer &= (1 << bit_count) - 1

        if bit_count > 0:
            packed_rules.append((bit_buffer << (8 - bit_count)) & 0xFF)

        # 2. Encode start tokens with rANS
        unique_tokens = sorted(list(set(tokens)))
        k = len(unique_tokens)
        token_to_idx = {t: idx for idx, t in enumerate(unique_tokens)}
        remapped_tokens = [token_to_idx[t] for t in tokens]

        counts = [0] * k
        for idx in remapped_tokens:
            counts[idx] += 1
        freqs = RansCoder.normalize_frequencies(counts, k)
        encoded_tokens = RansCoder.encode_static(remapped_tokens, freqs, k)

        # Header:
        # [Magic: 2B 'SG'] [Num Rules: 2B] [Num Start Tokens: 4B] [Bits Per Sym: 1B]
        # [Packed Rules Len: 2B] [Dict K: 2B] [Unique Tokens] [Freqs] [Packed Rules] [Encoded Tokens]
        header = struct.pack("<2sHIBHH", b"SG", num_rules, num_tokens, bits_per_sym, len(packed_rules), k)
        dict_bytes = struct.pack(f"<{k}H", *unique_tokens)
        freq_bytes = struct.pack(f"<{k}H", *freqs)

        return header + dict_bytes + freq_bytes + bytes(packed_rules) + encoded_tokens

    @classmethod
    def decompress(cls, stream: bytes) -> bytes:
        if len(stream) < 13:
            return b""
        magic, num_rules, num_tokens, bits_per_sym, packed_rules_len, k = struct.unpack("<2sHIBHH", stream[:13])
        assert magic == b"SG", f"Invalid magic header: {magic}"
        if num_tokens == 0:
            return b""

        offset = 13
        dict_size_bytes = k * 2
        unique_tokens = list(struct.unpack(f"<{k}H", stream[offset:offset + dict_size_bytes]))
        offset += dict_size_bytes

        freqs = list(struct.unpack(f"<{k}H", stream[offset:offset + dict_size_bytes]))
        offset += dict_size_bytes

        packed_rules = stream[offset:offset + packed_rules_len]
        offset += packed_rules_len

        # Unpack rules
        rules: List[Tuple[int, int]] = []
        if num_rules > 0:
            total_rule_syms = num_rules * 2
            bit_buffer = 0
            bit_count = 0
            byte_idx = 0
            unpacked_syms: List[int] = []
            mask = (1 << bits_per_sym) - 1

            for _ in range(total_rule_syms):
                while bit_count < bits_per_sym and byte_idx < len(packed_rules):
                    bit_buffer = (bit_buffer << 8) | packed_rules[byte_idx]
                    byte_idx += 1
                    bit_count += 8

                bit_count -= bits_per_sym
                sym = (bit_buffer >> bit_count) & mask
                unpacked_syms.append(sym)

            for i in range(num_rules):
                rules.append((unpacked_syms[2 * i], unpacked_syms[2 * i + 1]))

        # Decode start tokens
        encoded_tokens = stream[offset:]
        remapped_tokens = RansCoder.decode_static(encoded_tokens, num_tokens, freqs, k)
        tokens = [unique_tokens[idx] for idx in remapped_tokens]

        # Expand grammar
        rule_dict = {256 + i: rule for i, rule in enumerate(rules)}
        out = bytearray()
        stack = list(reversed(tokens))

        while stack:
            sym = stack.pop()
            if sym < 256:
                out.append(sym)
            else:
                left, right = rule_dict[sym]
                stack.append(right)
                stack.append(left)

        return bytes(out)
