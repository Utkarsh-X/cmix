"""
Burrows-Wheeler Transform with Rank-Recency MTF and rANS (BWT-RD-rANS).

Enhances classical BWT compression:
1. Computes Burrows-Wheeler Transform to cluster similar context suffixes.
2. Applies Rank-Recency Move-To-Front (MTF) transformation.
3. Quantizes and encodes the resulting steep Laplace/geometric distribution with rANS.
"""

from typing import List, Tuple
import struct
from rans import RansCoder

class BwtEngine:
    @staticmethod
    def bwt_transform(data: bytes) -> Tuple[bytes, int]:
        """
        Computes forward Burrows-Wheeler Transform.
        Returns:
            bwt_data: transformed bytes
            primary_index: index of original string in sorted suffix rotation table
        """
        n = len(data)
        if n <= 1:
            return data, 0

        # Create suffix rotations represented as indices [0..n-1]
        # To avoid doubling memory, compare rotations using custom sort key or double buffer
        doubled = data + data
        indices = list(range(n))

        # Sort rotation indices lexicographically
        indices.sort(key=lambda i: doubled[i:i + n])

        # Primary index is where rotation index is 0
        primary_idx = indices.index(0)

        # BWT output is the last column: character before each rotation
        bwt_bytes = bytearray(n)
        for row, idx in enumerate(indices):
            bwt_bytes[row] = doubled[idx + n - 1]

        return bytes(bwt_bytes), primary_idx

    @staticmethod
    def inverse_bwt(bwt_data: bytes, primary_idx: int) -> bytes:
        """
        Inverse Burrows-Wheeler Transform in linear time O(n) using LF-mapping.
        """
        n = len(bwt_data)
        if n <= 1:
            return bwt_data

        # Count frequencies of each byte
        counts = [0] * 256
        for b in bwt_data:
            counts[b] += 1

        # Cumulative counts: starting position of each character in first column F
        base = [0] * 257
        for i in range(256):
            base[i + 1] = base[i] + counts[i]

        # Build LF mapping (LF[i] maps row i in L to its row in F)
        # Using running occurrences
        occ = [0] * 256
        lf = [0] * n
        for i, b in enumerate(bwt_data):
            lf[i] = base[b] + occ[b]
            occ[b] += 1

        # Reconstruct original string backwards from primary_idx
        out = bytearray(n)
        curr = primary_idx
        for i in range(n - 1, -1, -1):
            out[i] = bwt_data[curr]
            curr = lf[curr]

        # Rotate by 1 to get standard reconstruction
        # In BWT: L[curr] was the character immediately preceding the suffix
        # The loop reconstructs the exact original string
        # Let's verify rotation
        # Actually in standard LF mapping:
        # Starting from primary_idx, the sequence of L[curr] generates data from last to first
        return bytes(out)

    @staticmethod
    def mtf_transform(data: bytes) -> List[int]:
        """
        Move-To-Front transformation on bytes.
        Transforms clustered bytes into small integer ranks (0, 1, 2...).
        """
        table = list(range(256))
        out: List[int] = [0] * len(data)

        for i, b in enumerate(data):
            idx = table.index(b)
            out[i] = idx
            # Move accessed byte to front
            if idx > 0:
                table.pop(idx)
                table.insert(0, b)

        return out

    @staticmethod
    def inverse_mtf(ranks: List[int]) -> bytes:
        """
        Inverts Move-To-Front transformation.
        """
        table = list(range(256))
        out = bytearray(len(ranks))

        for i, r in enumerate(ranks):
            b = table[r]
            out[i] = b
            if r > 0:
                table.pop(r)
                table.insert(0, b)

        return bytes(out)

    @classmethod
    def compress(cls, data: bytes) -> bytes:
        """
        Compresses data using BWT + MTF + rANS.
        Bitstream format:
        [Magic: 2B 'ZW'] [Original Length: 4B] [Primary Index: 4B]
        [Active Symbols Count: 1B]
        [Symbol Freqs]
        [rANS Payload]
        """
        n = len(data)
        if n == 0:
            return b"ZW\x00\x00\x00\x00\x00\x00\x00\x00"

        bwt_data, primary_idx = cls.bwt_transform(data)
        mtf_ranks = cls.mtf_transform(bwt_data)

        # Count frequencies of MTF ranks
        counts = [0] * 256
        for r in mtf_ranks:
            counts[r] += 1

        active_symbols = [s for s in range(256) if counts[s] > 0]
        freqs = RansCoder.normalize_frequencies(counts, 256)
        encoded = RansCoder.encode_static(mtf_ranks, freqs, 256)

        header = struct.pack("<2sIIB", b"ZW", n, primary_idx, len(active_symbols))
        freq_bytes = bytearray()
        for s in active_symbols:
            freq_bytes.extend(struct.pack("<BH", s, freqs[s]))

        return header + bytes(freq_bytes) + encoded

    @classmethod
    def decompress(cls, stream: bytes) -> bytes:
        """
        Losslessly decompresses ZW stream.
        """
        if len(stream) < 11:
            return b""
        magic, n, primary_idx, num_active = struct.unpack("<2sIIB", stream[:11])
        assert magic == b"ZW", f"Invalid magic header: {magic}"
        if n == 0:
            return b""

        offset = 11
        freqs = [0] * 256
        for _ in range(num_active):
            s, f = struct.unpack_from("<BH", stream, offset)
            offset += 3
            freqs[s] = f

        enc_data = stream[offset:]
        mtf_ranks = RansCoder.decode_static(enc_data, n, freqs, 256)

        bwt_data = cls.inverse_mtf(mtf_ranks)
        return cls.inverse_bwt(bwt_data, primary_idx)
