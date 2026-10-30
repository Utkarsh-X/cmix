"""
Online Self-Organizing Word-Grammar Transform (WGT-rANS).

Deconstructs text/code/structured streams into dual alternating channels:
1. Word channel (identifiers, keywords, alphanumeric tokens)
2. Structural separator channel (whitespace, syntax punctuation, symbols)

Maintains an adaptive LRU recency cache:
- First-time words: escaped literal string.
- Repeat words: recency rank integer.

Encoded via Range Asymmetric Numeral Systems (rANS).
"""

import re
import struct
from typing import List, Tuple
from rans import RansCoder

class WgtEngine:
    TOKEN_REGEX = re.compile(b"([a-zA-Z0-9_]+|[^a-zA-Z0-9_]+)")

    @classmethod
    def transform(cls, data: bytes) -> Tuple[List[int], List[bytes]]:
        """
        Transforms text into rank tokens and novel word literals.
        """
        tokens = cls.TOKEN_REGEX.findall(data)
        word_cache: List[bytes] = []
        rank_tokens: List[int] = []
        new_literals: List[bytes] = []

        # We reserve rank 0 for "new literal word"
        # Ranks 1..N represent 1-based index in the word cache
        MAX_CACHE_SIZE = 4096

        for tok in tokens:
            if tok in word_cache:
                idx = word_cache.index(tok)
                rank_tokens.append(idx + 1)
                # Move to front
                if idx > 0:
                    word_cache.pop(idx)
                    word_cache.insert(0, tok)
            else:
                rank_tokens.append(0) # Escape for new literal
                new_literals.append(tok)
                word_cache.insert(0, tok)
                if len(word_cache) > MAX_CACHE_SIZE:
                    word_cache.pop()

        return rank_tokens, new_literals

    @classmethod
    def inverse_transform(cls, rank_tokens: List[int], new_literals: List[bytes]) -> bytes:
        """
        Losslessly reconstructs the original byte sequence from rank tokens and new literals.
        """
        word_cache: List[bytes] = []
        lit_idx = 0
        out = bytearray()
        MAX_CACHE_SIZE = 4096

        for rank in rank_tokens:
            if rank == 0:
                tok = new_literals[lit_idx]
                lit_idx += 1
                out.extend(tok)
                word_cache.insert(0, tok)
                if len(word_cache) > MAX_CACHE_SIZE:
                    word_cache.pop()
            else:
                idx = rank - 1
                tok = word_cache[idx]
                out.extend(tok)
                if idx > 0:
                    word_cache.pop(idx)
                    word_cache.insert(0, tok)

        return bytes(out)

    @classmethod
    def compress(cls, data: bytes) -> bytes:
        """
        Compresses stream using WGT + rANS.
        Bitstream format:
        [Magic: 2B 'ZT'] [Orig Len: 4B] [Num Ranks: 4B] [Num Literals: 4B]
        [Serialized Literals]
        [rANS Encoded Ranks]
        """
        n = len(data)
        if n == 0:
            return b"ZT\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00"

        rank_tokens, new_literals = cls.transform(data)

        # Serialize new literals: [Len: 1B] [bytes]
        lit_payload = bytearray()
        for lit in new_literals:
            l = len(lit)
            if l < 255:
                lit_payload.append(l)
                lit_payload.extend(lit)
            else:
                lit_payload.append(255)
                lit_payload.extend(struct.pack("<H", l))
                lit_payload.extend(lit)

        # Encode rank tokens with rANS
        # Remap ranks to compact alphabet
        unique_ranks = sorted(list(set(rank_tokens)))
        k = len(unique_ranks)
        rank_to_idx = {r: i for i, r in enumerate(unique_ranks)}
        remapped = [rank_to_idx[r] for r in rank_tokens]

        counts = [0] * k
        for idx in remapped:
            counts[idx] += 1
        freqs = RansCoder.normalize_frequencies(counts, k)
        encoded_ranks = RansCoder.encode_static(remapped, freqs, k)

        header = struct.pack("<2sIIIIH", b"ZT", n, len(rank_tokens), len(new_literals), len(lit_payload), k)
        dict_bytes = struct.pack(f"<{k}H", *unique_ranks)
        freq_bytes = struct.pack(f"<{k}H", *freqs)

        return header + dict_bytes + freq_bytes + bytes(lit_payload) + encoded_ranks

    @classmethod
    def decompress(cls, stream: bytes) -> bytes:
        """
        Losslessly decompresses ZT stream.
        """
        if len(stream) < 20:
            return b""
        magic, n, num_ranks, num_lits, lit_len, k = struct.unpack("<2sIIIIH", stream[:20])
        assert magic == b"ZT", f"Invalid magic header: {magic}"
        if n == 0:
            return b""

        offset = 20
        dict_size = k * 2
        unique_ranks = list(struct.unpack(f"<{k}H", stream[offset:offset + dict_size]))
        offset += dict_size

        freqs = list(struct.unpack(f"<{k}H", stream[offset:offset + dict_size]))
        offset += dict_size

        lit_data = stream[offset:offset + lit_len]
        offset += lit_len

        # Parse literals
        literals: List[bytes] = []
        l_offset = 0
        for _ in range(num_lits):
            l = lit_data[l_offset]
            l_offset += 1
            if l == 255:
                l, = struct.unpack_from("<H", lit_data, l_offset)
                l_offset += 2
            tok = lit_data[l_offset:l_offset + l]
            l_offset += l
            literals.append(tok)

        # Decode ranks
        encoded_ranks = stream[offset:]
        remapped = RansCoder.decode_static(encoded_ranks, num_ranks, freqs, k)
        rank_tokens = [unique_ranks[i] for i in remapped]

        return cls.inverse_transform(rank_tokens, literals)
