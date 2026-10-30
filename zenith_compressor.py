"""
Zenith HyperCompress: Polymorphic Lossless Compression Engine.

Combines four non-standard cutting-edge compression paradigms:
1. Multi-Scale Online Grammar Induction (OG-ANS)
2. Vectorized Fast Nibble Context Mixing (FNCM-rANS)
3. Orthogonal Bit-Plane Transposition & Delta Filter (BPT-DDT)
4. Burrows-Wheeler Transform with Recency MTF & rANS (BWT-RD-rANS)
5. Zero-Expansion Fallback for High-Entropy Streams

Dynamically profiles entropy invariants and selects the optimal compression strategy.
"""

import math
import struct
import hashlib
from typing import Tuple

from grammar_engine import GrammarEngine
from succinct_grammar import SuccinctGrammarEngine
from bitplane_engine import BitPlaneEngine
from fncm_engine import FncEngine
from bwt_engine import BwtEngine
from wgt_engine import WgtEngine

class ZenithCompressor:
    MAGIC = b"ZH"
    VERSION = 2

    MODE_RAW = 0
    MODE_SUCCINCT_GRAMMAR = 1
    MODE_BITPLANE = 2
    MODE_FNCM = 3
    MODE_BWT = 4
    MODE_WGT = 5

    @staticmethod
    def calculate_shannon_entropy(data: bytes) -> float:
        if not data:
            return 0.0
        counts = [0] * 256
        for b in data:
            counts[b] += 1
        n = len(data)
        entropy = 0.0
        for c in counts:
            if c > 0:
                p = c / n
                entropy -= p * math.log2(p)
        return entropy

    @classmethod
    def compress(cls, data: bytes, force_mode: int = None) -> bytes:
        """
        Compresses input bytes using the optimal poly-algorithmic strategy.
        """
        n = len(data)
        if n == 0:
            return struct.pack("<2sBBI", cls.MAGIC, cls.VERSION, cls.MODE_RAW, 0)

        # If data is small (<= 16 bytes), overhead of any model exceeds benefit -> raw store
        if n <= 16:
            return struct.pack("<2sBBI", cls.MAGIC, cls.VERSION, cls.MODE_RAW, n) + data

        entropy = cls.calculate_shannon_entropy(data)

        # High entropy check: if entropy is near 8.0, data is likely encrypted or already compressed
        if entropy > 7.96 and n > 256 and force_mode is None:
            return struct.pack("<2sBBI", cls.MAGIC, cls.VERSION, cls.MODE_RAW, n) + data

        candidates = []

        if force_mode is not None:
            active_modes = [force_mode]
        else:
            # Multi-strategy competitive evaluation
            active_modes = [
                cls.MODE_SUCCINCT_GRAMMAR,
                cls.MODE_WGT,
                cls.MODE_BWT,
                cls.MODE_BITPLANE
            ]
            if n <= 10000:
                active_modes.append(cls.MODE_FNCM)

        best_payload = None
        best_mode = cls.MODE_RAW
        best_len = n # Raw uncompressed bound

        for mode in active_modes:
            try:
                if mode == cls.MODE_SUCCINCT_GRAMMAR:
                    cand = SuccinctGrammarEngine.compress(data)
                elif mode == cls.MODE_WGT:
                    cand = WgtEngine.compress(data)
                elif mode == cls.MODE_BITPLANE:
                    cand = BitPlaneEngine.compress(data)
                elif mode == cls.MODE_FNCM:
                    cand = FncEngine.compress_block(data)
                elif mode == cls.MODE_BWT:
                    cand = BwtEngine.compress(data)
                else:
                    cand = data

                if len(cand) < best_len:
                    best_len = len(cand)
                    best_payload = cand
                    best_mode = mode
            except Exception as e:
                continue

        # If none of the modes achieved compression (e.g. noise or expansion)
        if best_payload is None or best_len >= n:
            return struct.pack("<2sBBI", cls.MAGIC, cls.VERSION, cls.MODE_RAW, n) + data

        header = struct.pack("<2sBBI", cls.MAGIC, cls.VERSION, best_mode, n)
        return header + best_payload

    @classmethod
    def decompress(cls, stream: bytes) -> bytes:
        """
        Losslessly decompresses a Zenith compressed stream.
        """
        if len(stream) < 8:
            return b""
        magic, version, mode, orig_len = struct.unpack("<2sBBI", stream[:8])
        assert magic == cls.MAGIC, f"Invalid Zenith magic: {magic}"
        if orig_len == 0:
            return b""

        payload = stream[8:]

        if mode == cls.MODE_RAW:
            return payload[:orig_len]
        elif mode == cls.MODE_SUCCINCT_GRAMMAR:
            return SuccinctGrammarEngine.decompress(payload)
        elif mode == cls.MODE_WGT:
            return WgtEngine.decompress(payload)
        elif mode == cls.MODE_BITPLANE:
            return BitPlaneEngine.decompress(payload)
        elif mode == cls.MODE_FNCM:
            return FncEngine.decompress_block(payload)
        elif mode == cls.MODE_BWT:
            return BwtEngine.decompress(payload)
        else:
            raise ValueError(f"Unknown Zenith compression mode: {mode}")
