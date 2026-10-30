"""
Adaptive Strided Columnar Transposition Engine (ASCT-rANS).

Automatically detects latent multi-byte channel periodicity in scientific,
audio, telemetry, tabular, and struct binary data:
1. Autocorrelation Periodicity Detector (ACPD): probes candidate strides k in [2..64].
2. Measures mutual delta entropy H(X_t ^ X_{t-k}).
3. Permutes stream into k contiguous homogeneous columns.
4. Applies intra-column differential XOR filtering.
5. Encodes structured channels with rANS.
"""

import math
import struct
from typing import List, Tuple
from rans import RansCoder

class ColumnarEngine:
    CANDIDATE_STRIDES = [2, 3, 4, 6, 8, 12, 16, 24, 32]

    @classmethod
    def detect_optimal_stride(cls, data: bytes) -> Tuple[int, float]:
        """
        Detects dominant stride by measuring differential entropy.
        Returns: (best_stride, entropy_reduction_ratio)
        """
        n = len(data)
        if n < 128:
            return 1, 0.0

        sample_len = min(n, 16384)
        sample = data[:sample_len]

        # Base 1st-order delta entropy
        def calculate_delta_entropy(stride: int) -> float:
            counts = [0] * 256
            total = sample_len - stride
            if total <= 0:
                return 8.0
            for i in range(total):
                diff = sample[i + stride] ^ sample[i]
                counts[diff] += 1
            ent = 0.0
            for c in counts:
                if c > 0:
                    p = c / total
                    ent -= p * math.log2(p)
            return ent

        base_ent = calculate_delta_entropy(1)
        best_stride = 1
        min_ent = base_ent

        for s in cls.CANDIDATE_STRIDES:
            if s < sample_len // 4:
                ent = calculate_delta_entropy(s)
                if ent < min_ent:
                    min_ent = ent
                    best_stride = s

        # Significant gain threshold: at least 0.4 bits/byte improvement
        if base_ent - min_ent > 0.4:
            return best_stride, (base_ent - min_ent)

        return 1, 0.0

    @staticmethod
    def transpose(data: bytes, stride: int) -> bytes:
        n = len(data)
        num_records = n // stride
        remainder = n % stride
        out = bytearray(n)

        # Transpose full records
        for col in range(stride):
            dest_offset = col * num_records
            for rec in range(num_records):
                out[dest_offset + rec] = data[rec * stride + col]

        # Append remainder
        if remainder > 0:
            tail_offset = num_records * stride
            out[tail_offset:] = data[tail_offset:]

        return bytes(out)

    @staticmethod
    def inverse_transpose(data: bytes, stride: int) -> bytes:
        n = len(data)
        num_records = n // stride
        remainder = n % stride
        out = bytearray(n)

        for col in range(stride):
            src_offset = col * num_records
            for rec in range(num_records):
                out[rec * stride + col] = data[src_offset + rec]

        if remainder > 0:
            tail_offset = num_records * stride
            out[tail_offset:] = data[tail_offset:]

        return bytes(out)

    @staticmethod
    def delta_xor(data: bytes, stride: int) -> bytes:
        n = len(data)
        num_records = n // stride
        out = bytearray(data)

        for col in range(stride):
            offset = col * num_records
            prev = 0
            for i in range(num_records):
                curr = out[offset + i]
                out[offset + i] = curr ^ prev
                prev = curr

        return bytes(out)

    @staticmethod
    def inverse_delta_xor(data: bytes, stride: int) -> bytes:
        n = len(data)
        num_records = n // stride
        out = bytearray(data)

        for col in range(stride):
            offset = col * num_records
            accum = 0
            for i in range(num_records):
                accum ^= out[offset + i]
                out[offset + i] = accum

        return bytes(out)

    @classmethod
    def compress(cls, data: bytes, force_stride: int = None) -> bytes:
        n = len(data)
        if n == 0:
            return b"ZC\x00\x00\x00\x00\x00"

        stride = force_stride if force_stride else cls.detect_optimal_stride(data)[0]
        if stride <= 1:
            stride = 1

        transposed = cls.transpose(data, stride)
        diff = cls.delta_xor(transposed, stride)

        # Encode diff with rANS
        counts = [0] * 256
        for b in diff:
            counts[b] += 1

        active_symbols = [s for s in range(256) if counts[s] > 0]
        freqs = RansCoder.normalize_frequencies(counts, 256)
        encoded = RansCoder.encode_static(list(diff), freqs, 256)

        # Header:
        # [Magic: 2B 'ZC'] [Orig Len: 4B] [Stride: 1B] [Num Active: 2B]
        # [Freqs] [Encoded]
        header = struct.pack("<2sIBH", b"ZC", n, stride, len(active_symbols))
        freq_bytes = bytearray()
        for s in active_symbols:
            freq_bytes.extend(struct.pack("<BH", s, freqs[s]))

        return header + bytes(freq_bytes) + encoded

    @classmethod
    def decompress(cls, stream: bytes) -> bytes:
        if len(stream) < 9:
            return b""
        magic, n, stride, num_active = struct.unpack("<2sIBH", stream[:9])
        assert magic == b"ZC", f"Invalid magic header: {magic}"
        if n == 0:
            return b""

        offset = 9
        freqs = [0] * 256
        for _ in range(num_active):
            s, f = struct.unpack_from("<BH", stream, offset)
            offset += 3
            freqs[s] = f

        encoded = stream[offset:]
        diff_symbols = RansCoder.decode_static(encoded, n, freqs, 256)
        diff_bytes = bytes(diff_symbols)

        transposed = cls.inverse_delta_xor(diff_bytes, stride)
        return cls.inverse_transpose(transposed, stride)
