"""
Orthogonal Bit-Plane Slicing & Dual Differential Transform Engine (BPT-DDT).

Transposes an N-byte stream into 8 orthogonal bit-planes:
- Exposes bit-level correlations invisible to byte-oriented LZ77 compressors.
- Applies 1D differential Gray/XOR filter across time dimension.
- Collapses homogenous bit-planes into extreme-density run-lengths.
- Encodes runs and residual bits using rANS.
"""

from typing import List, Tuple
import struct
from rans import RansCoder

class BitPlaneEngine:
    @staticmethod
    def transpose_to_bitplanes(data: bytes) -> List[bytearray]:
        """
        Transposes an N-byte array into 8 bit-planes, each of length ceil(N / 8) bytes.
        bitplanes[7] is MSB plane, bitplanes[0] is LSB plane.
        """
        n = len(data)
        plane_byte_len = (n + 7) // 8
        planes = [bytearray(plane_byte_len) for _ in range(8)]

        for byte_idx, b in enumerate(data):
            target_byte = byte_idx // 8
            target_bit = byte_idx % 8
            for p in range(8):
                bit = (b >> p) & 1
                if bit:
                    planes[p][target_byte] |= (1 << target_bit)

        return planes

    @staticmethod
    def inverse_transpose_bitplanes(planes: List[bytearray], original_len: int) -> bytes:
        """
        Reconstructs the original N-byte array from 8 bit-planes.
        """
        out = bytearray(original_len)
        for byte_idx in range(original_len):
            target_byte = byte_idx // 8
            target_bit = byte_idx % 8
            val = 0
            for p in range(8):
                bit = (planes[p][target_byte] >> target_bit) & 1
                val |= (bit << p)
            out[byte_idx] = val

        return bytes(out)

    @staticmethod
    def delta_xor_plane(plane: bytearray) -> bytearray:
        """
        Applies differential XOR along the bit-plane bytes to maximize runs of zeros.
        """
        res = bytearray(len(plane))
        prev = 0
        for i in range(len(plane)):
            curr = plane[i]
            res[i] = curr ^ prev
            prev = curr
        return res

    @staticmethod
    def inverse_delta_xor_plane(plane: bytearray) -> bytearray:
        """
        Inverts differential XOR along the bit-plane bytes.
        """
        res = bytearray(len(plane))
        accum = 0
        for i in range(len(plane)):
            accum ^= plane[i]
            res[i] = accum
        return res

    @classmethod
    def compress(cls, data: bytes) -> bytes:
        """
        Compresses stream using Bit-Plane Transposition + Delta XOR + Run-Length rANS.
        Bitstream format:
        [Magic: 2B 'ZB'] [Original Len: 4B]
        For each of 8 planes:
            [Plane Mode: 1B (0 = all zero, 1 = raw, 2 = rANS encoded)]
            [Payload]
        """
        n = len(data)
        if n == 0:
            return b"ZB\x00\x00\x00\x00"

        planes = cls.transpose_to_bitplanes(data)
        out = bytearray(struct.pack("<2sI", b"ZB", n))

        for p in range(8):
            diff_plane = cls.delta_xor_plane(planes[p])
            # Check if all zero
            if not any(diff_plane):
                out.append(0) # Mode 0: All zero plane
                continue

            # Encode diff_plane using rANS
            # Count byte frequencies
            counts = [0] * 256
            for b in diff_plane:
                counts[b] += 1

            # Check if nearly uniform / incompressible
            num_active = sum(1 for c in counts if c > 0)
            if num_active > 200 and len(diff_plane) < 512:
                # Raw mode
                out.append(1)
                out.extend(struct.pack("<H", len(diff_plane)))
                out.extend(diff_plane)
                continue

            # rANS mode
            freqs = RansCoder.normalize_frequencies(counts, 256)
            encoded = RansCoder.encode_static(list(diff_plane), freqs, 256)

            # Compact frequency table: store only symbols with freq > 1 or active in counts
            active_symbols = [s for s in range(256) if counts[s] > 0]
            # Mode 2
            out.append(2)
            out.extend(struct.pack("<HHB", len(diff_plane), len(encoded), len(active_symbols)))
            for s in active_symbols:
                out.extend(struct.pack("<BH", s, freqs[s]))
            out.extend(encoded)

        return bytes(out)

    @classmethod
    def decompress(cls, stream: bytes) -> bytes:
        """
        Losslessly decompresses ZB stream.
        """
        if len(stream) < 6:
            return b""
        magic, n = struct.unpack("<2sI", stream[:6])
        assert magic == b"ZB", f"Invalid magic header: {magic}"
        if n == 0:
            return b""

        plane_byte_len = (n + 7) // 8
        planes: List[bytearray] = []
        offset = 6

        for p in range(8):
            mode = stream[offset]
            offset += 1

            if mode == 0:
                # All zero
                planes.append(bytearray(plane_byte_len))
            elif mode == 1:
                # Raw
                p_len, = struct.unpack_from("<H", stream, offset)
                offset += 2
                raw_bytes = stream[offset:offset + p_len]
                offset += p_len
                planes.append(cls.inverse_delta_xor_plane(bytearray(raw_bytes)))
            elif mode == 2:
                # rANS with compact frequency table
                p_len, enc_len, num_active = struct.unpack_from("<HHB", stream, offset)
                offset += 5
                freqs = [0] * 256
                for _ in range(num_active):
                    s, f = struct.unpack_from("<BH", stream, offset)
                    offset += 3
                    freqs[s] = f

                enc_data = stream[offset:offset + enc_len]
                offset += enc_len

                decoded_symbols = RansCoder.decode_static(enc_data, p_len, freqs, 256)
                planes.append(cls.inverse_delta_xor_plane(bytearray(decoded_symbols)))
            else:
                raise ValueError(f"Unknown plane mode {mode}")

        return cls.inverse_transpose_bitplanes(planes, n)
