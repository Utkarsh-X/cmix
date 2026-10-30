"""
High-Performance Asymmetric Numeral Systems (rANS) Entropy Coder.
32-bit state with 16-bit word streaming.
"""

import struct
from typing import List, Tuple

class RansCoder:
    # 32-bit state rANS with 16-bit word emission
    SCALE_BITS = 12       # M = 4096 (12-bit precision for probabilities)
    M = 1 << SCALE_BITS   # 4096
    L = 1 << 16           # Lower bound: 65,536 (2^16)

    @classmethod
    def build_symbol_table(cls, freqs: List[int]) -> Tuple[List[int], List[int]]:
        """
        Given symbol frequencies summing to M (4096),
        returns cumulative frequencies C and lookup table for decoding.
        """
        assert sum(freqs) == cls.M, f"Frequencies must sum to {cls.M}, got {sum(freqs)}"
        num_symbols = len(freqs)
        cum_freqs = [0] * (num_symbols + 1)
        for i in range(num_symbols):
            cum_freqs[i + 1] = cum_freqs[i] + freqs[i]

        slot_to_sym = [0] * cls.M
        for s in range(num_symbols):
            for slot in range(cum_freqs[s], cum_freqs[s + 1]):
                slot_to_sym[slot] = s

        return cum_freqs, slot_to_sym

    @classmethod
    def normalize_frequencies(cls, counts: List[int], alphabet_size: int) -> List[int]:
        """
        Normalize arbitrary counts to sum exactly to M (4096),
        guaranteeing every non-zero symbol has at least frequency 1.
        """
        assert len(counts) == alphabet_size
        total_count = sum(counts)
        if total_count == 0:
            base = cls.M // alphabet_size
            rem = cls.M % alphabet_size
            return [base + (1 if i < rem else 0) for i in range(alphabet_size)]

        # Find non-zero count symbols
        non_zero_indices = [i for i, c in enumerate(counts) if c > 0]
        num_active = len(non_zero_indices)
        
        # We need at least 1 count for each active symbol
        freqs = [0] * alphabet_size
        if num_active >= cls.M:
            # Degenerate: more active symbols than slots; uniform over top M
            for i in non_zero_indices[:cls.M]:
                freqs[i] = 1
            return freqs

        available = cls.M - num_active
        for i in non_zero_indices:
            # Proportional allocation
            allocated = int((counts[i] / total_count) * available)
            freqs[i] = 1 + allocated

        # Reconcile sum to exactly cls.M
        diff = cls.M - sum(freqs)
        if diff > 0:
            sorted_by_count = sorted(non_zero_indices, key=lambda idx: counts[idx], reverse=True)
            for i in range(diff):
                freqs[sorted_by_count[i % len(sorted_by_count)]] += 1
        elif diff < 0:
            sorted_by_freq = sorted(non_zero_indices, key=lambda idx: freqs[idx], reverse=True)
            idx = 0
            while diff < 0:
                target = sorted_by_freq[idx % len(sorted_by_freq)]
                if freqs[target] > 1:
                    freqs[target] -= 1
                    diff += 1
                idx += 1

        assert sum(freqs) == cls.M, f"Normalized freqs sum to {sum(freqs)} instead of {cls.M}"
        return freqs

    @classmethod
    def encode_static(cls, symbols: List[int], freqs: List[int], alphabet_size: int) -> bytes:
        """
        Encodes symbols (in reverse order) using static rANS.
        Returns serialized byte stream.
        """
        cum_freqs, _ = cls.build_symbol_table(freqs)
        state = cls.L
        out_words: List[int] = []

        # rANS encodes in reverse order so decoder reads forward
        scale_shift = cls.SCALE_BITS
        l_bound = cls.L
        
        for s in reversed(symbols):
            f = freqs[s]
            c = cum_freqs[s]

            # Invariant: state must be in [L, ((L >> scale_shift) << 16) * f)
            # which is (L >> 12) * f * 65536 = 16 * f * 65536
            max_x = ((l_bound >> scale_shift) << 16) * f
            while state >= max_x:
                out_words.append(state & 0xFFFF)
                state >>= 16

            state = ((state // f) << scale_shift) + (state % f) + c

        # Flush final 32-bit state:
        # Pushing high word, then low word so that when reversed, low word comes first
        out_words.append((state >> 16) & 0xFFFF)
        out_words.append(state & 0xFFFF)

        out_words.reverse()
        return struct.pack(f"<{len(out_words)}H", *out_words)

    @classmethod
    def decode_static(cls, data: bytes, num_symbols: int, freqs: List[int], alphabet_size: int) -> List[int]:
        """
        Decodes num_symbols from the rANS bitstream.
        """
        cum_freqs, slot_to_sym = cls.build_symbol_table(freqs)
        num_words = len(data) // 2
        words = struct.unpack(f"<{num_words}H", data)
        word_idx = 0

        # Read initial 32-bit state (low word first, then high word)
        state = words[word_idx] | (words[word_idx + 1] << 16)
        word_idx += 2

        decoded: List[int] = [0] * num_symbols
        scale_mask = cls.M - 1
        scale_shift = cls.SCALE_BITS
        l_bound = cls.L

        for i in range(num_symbols):
            slot = state & scale_mask
            s = slot_to_sym[slot]
            decoded[i] = s

            f = freqs[s]
            c = cum_freqs[s]

            state = f * (state >> scale_shift) + (slot - c)

            while state < l_bound and word_idx < num_words:
                state = (state << 16) | words[word_idx]
                word_idx += 1

        return decoded
