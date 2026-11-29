"""Entrypoint for the evening-edition entry.

Reads entry.png next to this file, walks its PNG chunks by hand to
prove the file is a well-formed 1024x1024 RGB image (signature, CRC
on every chunk, IHDR size, IDAT inflate, scanline unfiltering, pixel
probes), then copies it byte for byte into MAKEFUN_OUTPUT_DIR and
re-reads the copy to prove it landed intact.
"""

import os
import shutil
import struct
import sys
import zlib

EXPECTED_SIZE = (1024, 1024)
EXPECTED_MODE = "RGB"
HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE_NAME = "entry.png"

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
FILTER_KINDS = (0, 1, 2, 3, 4)


class PngInspector:
    """Minimal PNG reader: parses chunks, checks CRCs, decodes pixels."""

    def __init__(self, raw):
        self.raw = raw
        self.chunks = []          # (kind, payload) in file order
        self.width = 0
        self.height = 0
        self.bit_depth = 0
        self.colour_type = 0
        self.pixels = b""

    def parse(self):
        """Split the file into chunks, verifying signature and CRCs."""
        if not self.raw.startswith(PNG_SIGNATURE):
            raise ValueError("bad PNG signature")
        offset = len(PNG_SIGNATURE)
        while offset < len(self.raw):
            if offset + 8 > len(self.raw):
                raise ValueError("truncated chunk header")
            (length,) = struct.unpack(">I", self.raw[offset:offset + 4])
            kind = self.raw[offset + 4:offset + 8]
            start = offset + 8
            end = start + length
            if end + 4 > len(self.raw):
                raise ValueError("truncated chunk %r" % kind)
            payload = self.raw[start:end]
            (stored_crc,) = struct.unpack(">I", self.raw[end:end + 4])
            actual_crc = zlib.crc32(kind + payload) & 0xFFFFFFFF
            if stored_crc != actual_crc:
                raise ValueError("CRC mismatch in chunk %r" % kind)
            self.chunks.append((kind, payload))
            offset = end + 4
            if kind == b"IEND":
                break
        if not self.chunks or self.chunks[0][0] != b"IHDR":
            raise ValueError("first chunk is not IHDR")
        if self.chunks[-1][0] != b"IEND":
            raise ValueError("last chunk is not IEND")

    def read_header(self):
        """Pull dimensions and colour info out of the IHDR payload."""
        (width, height, depth, colour, compression, filtering,
         interlace) = struct.unpack(">IIBBBBB", self.chunks[0][1])
        if compression != 0 or filtering != 0 or interlace != 0:
            raise ValueError("unsupported PNG compression/filter/interlace")
        if colour != 2 or depth != 8:
            raise ValueError("expected 8-bit truecolour, got "
                             "colour=%d depth=%d" % (colour, depth))
        self.width, self.height = width, height
        self.bit_depth, self.colour_type = depth, colour

    def decode_pixels(self):
        """Inflate IDAT data and undo the per-scanline filters."""
        packed = b"".join(p for kind, p in self.chunks if kind == b"IDAT")
        if not packed:
            raise ValueError("no IDAT data")
        try:
            inflated = zlib.decompress(packed)
        except zlib.error as exc:
            raise ValueError("IDAT does not inflate: %s" % exc)
        stride = self.width * 3
        expected = (stride + 1) * self.height
        if len(inflated) != expected:
            raise ValueError("inflated size %d, expected %d"
                             % (len(inflated), expected))
        rows = []
        previous = bytearray(stride)
        pos = 0
        for _ in range(self.height):
            kind = inflated[pos]
            if kind not in FILTER_KINDS:
                raise ValueError("unknown scanline filter %d" % kind)
            pos += 1
            current = bytearray(inflated[pos:pos + stride])
            pos += stride
            self._unfilter(kind, current, previous, stride)
            rows.append(bytes(current))
            previous = current
        self.pixels = b"".join(rows)

    @staticmethod
    def _unfilter(kind, current, previous, stride):
        """Reverse one scanline filter in place (PNG spec filters)."""
        if kind == 0:
            return
        if kind == 1:  # Sub: add the byte three places back
            for i in range(3, stride):
                current[i] = (current[i] + current[i - 3]) & 0xFF
        elif kind == 2:  # Up: add the byte above
            for i in range(stride):
                current[i] = (current[i] + previous[i]) & 0xFF
        elif kind == 3:  # Average: add the mean of left and above
            for i in range(stride):
                left = current[i - 3] if i >= 3 else 0
                current[i] = (current[i] + (left + previous[i]) // 2) & 0xFF
        elif kind == 4:  # Paeth: add the Paeth predictor
            for i in range(stride):
                a = current[i - 3] if i >= 3 else 0
                b = previous[i]
                c = previous[i - 3] if i >= 3 else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pred = a if (pa <= pb and pa <= pc) else (
                    b if pb <= pc else c)
                current[i] = (current[i] + pred) & 0xFF

    def pixel(self, x, y):
        """Return the (r, g, b) triple at one coordinate."""
        base = (y * self.width + x) * 3
        return tuple(self.pixels[base:base + 3])


def inspect_file(path):
    """Run every check on one PNG file; return the inspector."""
    with open(path, "rb") as handle:
        raw = handle.read()
    inspector = PngInspector(raw)
    inspector.parse()
    idat_bytes = sum(len(p) for kind, p in inspector.chunks
                     if kind == b"IDAT")
    if idat_bytes < 10000:
        raise ValueError("IDAT payload only %d bytes, image looks empty"
                         % idat_bytes)
    print("chunks: %s" % ", ".join(
        "%s:%d" % (kind.decode("ascii"), len(payload))
        for kind, payload in inspector.chunks))
    inspector.read_header()
    if (inspector.width, inspector.height) != EXPECTED_SIZE:
        raise ValueError("size is %dx%d, expected 1024x1024"
                         % (inspector.width, inspector.height))
    inspector.decode_pixels()
    # Pixel probes: the page corners must be the dark navy background,
    # and the centre of the lead card must be the warm paper fill.
    corners = [inspector.pixel(2, 2), inspector.pixel(1021, 2),
               inspector.pixel(2, 1021), inspector.pixel(1021, 1021)]
    for corner in corners:
        if sum(corner) > 240:
            raise ValueError("corner pixel %r is not the dark page" % corner)
    lead_centre = inspector.pixel(512, 260)
    if sum(lead_centre) < 500:
        raise ValueError("lead card centre %r is not the paper fill"
                         % (lead_centre,))
    print("checked %s: %d chunks, %dx%d, %d pixels decoded"
          % (os.path.basename(path), len(inspector.chunks),
             inspector.width, inspector.height,
             inspector.width * inspector.height))
    return raw


def deliver(raw, out_dir):
    """Copy the validated bytes into the grader's output directory."""
    if not out_dir:
        raise ValueError("MAKEFUN_OUTPUT_DIR is not set")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, SOURCE_NAME)
    with open(target, "wb") as handle:
        handle.write(raw)
    with open(target, "rb") as handle:
        landed = handle.read()
    if landed != raw:
        raise ValueError("delivered copy differs from the source")
    print("delivered %d bytes to %s" % (len(landed), target))
    return target


def main():
    source = os.path.join(HERE, SOURCE_NAME)
    raw = inspect_file(source)
    deliver(raw, os.environ.get("MAKEFUN_OUTPUT_DIR"))
    print("ok: entry.png validated and delivered")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        sys.exit(1)
