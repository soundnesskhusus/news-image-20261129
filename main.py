#!/usr/bin/env python3
"""Entrypoint for the 29 Nov front page: a chunk-walking PNG validator.

Reads entry.png produced by draw.py, walks its PNG chunks by hand,
verifies the signature, every chunk CRC, the IHDR geometry (1024x1024,
8-bit RGB), inflates the IDAT stream, un-filters the scanlines, samples
a few pixels to prove the page is not blank, then copies the file
byte-for-byte into MAKEFUN_OUTPUT_DIR and re-reads the copy.

No network access. Pure standard library.
"""

import os
import struct
import sys
import zlib

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
EXPECTED_W = 1024
EXPECTED_H = 1024
EXPECTED_DEPTH = 8
EXPECTED_COLOUR = 2  # truecolour RGB


class PngProblem(Exception):
    """Raised when any structural check on the PNG fails."""


def read_chunks(blob):
    """Yield (kind, payload) for every chunk, verifying each CRC.

    Walks the byte stream manually: 4-byte big-endian length, 4-byte
    type, payload, 4-byte CRC over type+payload. Stops after IEND.
    """
    if blob[:8] != PNG_MAGIC:
        raise PngProblem("bad PNG signature")
    pos = 8
    while pos < len(blob):
        if pos + 8 > len(blob):
            raise PngProblem("truncated chunk header")
        length = struct.unpack(">I", blob[pos:pos + 4])[0]
        kind = blob[pos + 4:pos + 8]
        end = pos + 8 + length
        if end + 4 > len(blob):
            raise PngProblem(f"truncated chunk {kind!r}")
        payload = blob[pos + 8:end]
        stored_crc = struct.unpack(">I", blob[end:end + 4])[0]
        actual_crc = zlib.crc32(kind + payload) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            raise PngProblem(f"CRC mismatch in chunk {kind!r}")
        yield kind, payload
        pos = end + 4
        if kind == b"IEND":
            break
    else:
        raise PngProblem("no IEND chunk found")


def check_ihdr(payload):
    """Parse the IHDR payload and enforce the expected geometry."""
    if len(payload) != 13:
        raise PngProblem("IHDR payload is not 13 bytes")
    width, height, depth, colour, method, filter_method, interlace = \
        struct.unpack(">IIBBBBB", payload)
    if (width, height) != (EXPECTED_W, EXPECTED_H):
        raise PngProblem(f"size {width}x{height}, expected "
                         f"{EXPECTED_W}x{EXPECTED_H}")
    if depth != EXPECTED_DEPTH or colour != EXPECTED_COLOUR:
        raise PngProblem(f"depth {depth} colour {colour}, expected "
                         f"{EXPECTED_DEPTH}/{EXPECTED_COLOUR}")
    if method != 0 or filter_method != 0 or interlace != 0:
        raise PngProblem("unexpected compression/filter method or "
                         "interlacing")
    return width, height


def paeth(left, above, above_left):
    """The Paeth predictor used by PNG filter type 4."""
    guess = left + above - above_left
    pa, pb, pc = (abs(guess - left), abs(guess - above),
                  abs(guess - above_left))
    if pa <= pb and pa <= pc:
        return left
    if pb <= pc:
        return above
    return above_left


def rebuild_rows(raw, width, height):
    """Undo the per-scanline filters; return a list of RGB byte rows."""
    stride = width * 3
    rows, previous = [], bytearray(stride)
    cursor = 0
    for _ in range(height):
        if cursor + 1 + stride > len(raw):
            raise PngProblem("IDAT stream ended early")
        kind = raw[cursor]
        cursor += 1
        line = bytearray(raw[cursor:cursor + stride])
        cursor += stride
        if kind == 0:
            pass
        elif kind == 1:
            for i in range(3, stride):
                line[i] = (line[i] + line[i - 3]) & 0xFF
        elif kind == 2:
            for i in range(stride):
                line[i] = (line[i] + previous[i]) & 0xFF
        elif kind == 3:
            for i in range(stride):
                left = line[i - 3] if i >= 3 else 0
                line[i] = (line[i] + (left + previous[i]) // 2) & 0xFF
        elif kind == 4:
            for i in range(stride):
                left = line[i - 3] if i >= 3 else 0
                up_left = previous[i - 3] if i >= 3 else 0
                line[i] = (line[i] + paeth(left, previous[i], up_left)) & 0xFF
        else:
            raise PngProblem(f"unknown filter type {kind}")
        rows.append(bytes(line))
        previous = line
    return rows


def sample_pixels(rows, width, height):
    """Spot-check a handful of pixels; fail if the page is blank."""
    spots = [(36, 40), (512, 80), (60, 300), (512, 512), (900, 700),
             (60, 900), (988, 988)]
    seen = set()
    for x, y in spots:
        row = rows[y]
        seen.add(tuple(row[x * 3:x * 3 + 3]))
    if len(seen) < 3:
        raise PngProblem("page looks blank: too few distinct pixels")
    return sorted(seen)


def validate(blob):
    """Run every structural check; return (width, height, chunk count)."""
    chunks = list(read_chunks(blob))
    kinds = [kind for kind, _ in chunks]
    if kinds[0] != b"IHDR":
        raise PngProblem("first chunk is not IHDR")
    if kinds[-1] != b"IEND":
        raise PngProblem("last chunk is not IEND")
    width, height = check_ihdr(chunks[0][1])
    idat = b"".join(payload for kind, payload in chunks if kind == b"IDAT")
    if not idat:
        raise PngProblem("no IDAT data")
    try:
        raw = zlib.decompress(idat)
    except zlib.error as exc:
        raise PngProblem(f"IDAT inflate failed: {exc}") from exc
    rows = rebuild_rows(raw, width, height)
    colours = sample_pixels(rows, width, height)
    return width, height, len(chunks), colours


def deliver(source_path):
    """Validate entry.png and copy it byte-for-byte to the output dir."""
    with open(source_path, "rb") as handle:
        blob = handle.read()
    width, height, n_chunks, colours = validate(blob)
    print(f"OK {width}x{height} RGB, {n_chunks} chunks, "
          f"{len(colours)} distinct sampled colours")
    for kind, payload in list(read_chunks(blob)):
        print(f"  chunk {kind.decode('ascii')}: {len(payload)} bytes")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, os.path.basename(source_path))
    with open(dest, "wb") as handle:
        handle.write(blob)
    with open(dest, "rb") as handle:
        again = handle.read()
    if again != blob:
        raise PngProblem("output copy differs from source")
    check_ihdr(list(read_chunks(again))[0][1])
    print(f"copied {len(blob)} bytes to {dest} and re-verified")
    return dest


def main(argv):
    """Usage: main.py [entry.png] — defaults to entry.png beside this file."""
    here = os.path.dirname(os.path.abspath(__file__))
    source = argv[1] if len(argv) > 1 else os.path.join(here, "entry.png")
    try:
        deliver(source)
    except PngProblem as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"FAIL: cannot read {source}: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))


