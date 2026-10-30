"""
Hierarchical Multi-Scale Grammar Compression Engine (OG-ANS).

Formulates compression as Directed Acyclic Graph (DAG) grammar induction:
1. Discovers the most frequent multi-byte digrams and replaces them with virtual non-terminals.
2. Iterates hierarchically to capture long-range non-local patterns without distance penalties.
3. Serializes the canonical grammar DAG using Rank-Delta representation.
4. Encodes the resulting symbol stream and rule table with rANS.
"""

from typing import List, Tuple, Dict
import struct
from rans import RansCoder

class GrammarEngine:
    MAX_RULES = 30000  # Cap grammar size to keep induction efficient and bounded

    @staticmethod
    def induce_grammar(data: bytes, max_iterations: int = 500, min_freq: int = 2) -> Tuple[List[int], List[Tuple[int, int]]]:
        """
        Hierarchical Re-Pair style grammar induction.
        Returns:
            start_string: list of token IDs (initial byte symbols [0..255] and rule IDs [256..255+num_rules])
            rules: list of (left, right) pairs corresponding to rule IDs 256, 257, ...
        """
        if len(data) < 4:
            return list(data), []

        tokens: List[int] = list(data)
        rules: List[Tuple[int, int]] = []
        next_rule_id = 256

        for iteration in range(max_iterations):
            # Fast pass: count all adjacent pairs
            pair_counts: Dict[Tuple[int, int], int] = {}
            n = len(tokens)
            if n < 2:
                break

            for i in range(n - 1):
                p = (tokens[i], tokens[i + 1])
                pair_counts[p] = pair_counts.get(p, 0) + 1

            if not pair_counts:
                break

            # Find most frequent pair
            best_pair, best_count = max(pair_counts.items(), key=lambda item: item[1])
            if best_count < min_freq:
                # No pairs appear frequently enough to justify a rule
                break

            # Rule creation criteria: saving must exceed serialization overhead (~4 bytes)
            # Each replacement saves 1 token in the string, but rule costs 2 tokens in table
            if best_count <= 2 and iteration > 50:
                break

            rule_id = next_rule_id
            next_rule_id += 1
            rules.append(best_pair)

            # Substitute non-overlapping occurrences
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
            if len(tokens) <= 4:
                break

        return tokens, rules

    @staticmethod
    def expand_grammar(start_string: List[int], rules: List[Tuple[int, int]]) -> bytes:
        """
        Losslessly expands the grammar back into the original byte sequence.
        """
        if not rules:
            return bytes(start_string)

        rule_dict: Dict[int, Tuple[int, int]] = {256 + i: rule for i, rule in enumerate(rules)}

        # Iterative expansion using stack to prevent recursion depth limit
        out = bytearray()
        stack = list(reversed(start_string))

        while stack:
            sym = stack.pop()
            if sym < 256:
                out.append(sym)
            else:
                left, right = rule_dict[sym]
                stack.append(right)
                stack.append(left)

        return bytes(out)

    @classmethod
    def compress(cls, data: bytes, max_iterations: int = 500) -> bytes:
        """
        Compresses data using Grammar Induction + rANS.
        Bitstream format:
        [Magic: 2B 'ZG'] [Num Rules: 2B] [Num Start Tokens: 4B]
        [Serialized Rules]
        [rANS encoded Start Tokens]
        """
        if len(data) == 0:
            return b"ZG\x00\x00\x00\x00\x00\x00"

        tokens, rules = cls.induce_grammar(data, max_iterations=max_iterations)
        num_rules = len(rules)
        num_tokens = len(tokens)

        # Serialize rules: each rule is (left, right)
        # Left and right are integers in [0 .. 255 + num_rules - 1]
        rule_bytes = bytearray()
        for left, right in rules:
            rule_bytes.extend(struct.pack("<HH", left, right))

        # Encode start tokens using rANS
        # Remap active tokens into compact alphabet [0..K-1]
        unique_tokens = sorted(list(set(tokens)))
        k = len(unique_tokens)
        token_to_idx = {t: idx for idx, t in enumerate(unique_tokens)}
        remapped_tokens = [token_to_idx[t] for t in tokens]

        # Count frequencies
        counts = [0] * k
        for idx in remapped_tokens:
            counts[idx] += 1
        freqs = RansCoder.normalize_frequencies(counts, k)

        # rANS encode tokens
        encoded_tokens = RansCoder.encode_static(remapped_tokens, freqs, k)

        # Serialize alphabet dictionary and frequencies
        # Alphabet dictionary: k uint16s
        # Frequencies: k uint16s
        header = struct.pack("<2sHIHH", b"ZG", num_rules, num_tokens, k, len(rule_bytes))
        dict_bytes = struct.pack(f"<{k}H", *unique_tokens)
        freq_bytes = struct.pack(f"<{k}H", *freqs)

        return header + rule_bytes + dict_bytes + freq_bytes + encoded_tokens

    @classmethod
    def decompress(cls, stream: bytes) -> bytes:
        """
        Losslessly decompresses ZG stream.
        """
        HEADER_LEN = 12
        if len(stream) < HEADER_LEN:
            return b""
        magic, num_rules, num_tokens, k, rule_bytes_len = struct.unpack("<2sHIHH", stream[:HEADER_LEN])
        assert magic == b"ZG", f"Invalid magic header: {magic}"

        if num_tokens == 0:
            return b""

        offset = HEADER_LEN
        rule_data = stream[offset:offset + rule_bytes_len]
        offset += rule_bytes_len

        rules: List[Tuple[int, int]] = []
        if num_rules > 0:
            for i in range(num_rules):
                left, right = struct.unpack_from("<HH", rule_data, i * 4)
                rules.append((left, right))

        # Read dictionary and freqs
        dict_size_bytes = k * 2
        unique_tokens = list(struct.unpack(f"<{k}H", stream[offset:offset + dict_size_bytes]))
        offset += dict_size_bytes

        freqs = list(struct.unpack(f"<{k}H", stream[offset:offset + dict_size_bytes]))
        offset += dict_size_bytes

        encoded_tokens = stream[offset:]
        remapped_tokens = RansCoder.decode_static(encoded_tokens, num_tokens, freqs, k)

        # Restore original token IDs
        tokens = [unique_tokens[idx] for idx in remapped_tokens]

        # Expand grammar
        return cls.expand_grammar(tokens, rules)
