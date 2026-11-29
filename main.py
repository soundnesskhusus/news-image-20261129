#!/usr/bin/env python3
"""Entrypoint for the 29 Nov 2026 world-news image.

Reads entry.png next to this file, walks its chunks one by one and
checks every CRC, confirms the IHDR says 1024x1024 8-bit RGB(A),
inflates the IDAT payload, reverses each scanline filter (including
Paeth), probes a handful of pixels, then delivers a byte-identical
copy to MAKEFUN_OUTPUT_DIR and re-reads the copy to prove the bytes
landed intact. Any failed check exits non-zero with a plain message.
"""

import hashlib
import os
import struct
import sys
import zlib

BASE = os.path.dirname(os.path.abspath(__file__))
PICTURE = os.path.join(BASE, "entry.png")
MAGIC = b"\x89PNG\r\n\x1a\n"
CEILING = 1_048_576
SIDE = 1024


def abort(reason):
    print(f"INVALID: {reason}", file=sys.stderr)
    sys.exit(1)


def walk_chunks(path):
    """Read the file, verify the signature and every chunk CRC.

    Returns (raw bytes, list of (name, payload)).
    """
    blob = open(path, "rb").read()
    if len(blob) > CEILING:
        abort(f"entry.png is {len(blob)} bytes, above the 1 MiB limit")
    if len(blob) < 10_000:
        abort(f"entry.png is only {len(blob)} bytes — too small to be real")
    if blob[:8] != MAGIC:
        abort("PNG signature mismatch")
    chunks, cursor = [], 8
    while cursor < len(blob):
        if cursor + 8 > len(blob):
            abort("chunk header cut short at end of file")
        size, kind = struct.unpack(">I4s", blob[cursor:cursor + 8])
        tail = cursor + 8 + size + 4
        if tail > len(blob):
            abort(f"chunk {kind!r} extends past end of file")
        payload = blob[cursor + 8:cursor + 8 + size]
        stored, = struct.unpack(">I", blob[cursor + 8 + size:tail])
        if zlib.crc32(kind + payload) & 0xFFFFFFFF != stored:
            abort(f"chunk {kind!r} CRC does not match its contents")
        chunks.append((kind.decode("latin-1"), payload))
        cursor = tail
        if kind == b"IEND":
            break
    if cursor != len(blob):
        abort("bytes found after the IEND chunk")
    if not chunks or chunks[-1][0] != "IEND":
        abort("file does not end with an IEND chunk")
    if chunks[0][0] != "IHDR":
        abort("first chunk is not IHDR")
    if sum(1 for name, _ in chunks if name == "IHDR") != 1:
        abort("expected exactly one IHDR chunk")
    return blob, chunks


def header_ok(chunks):
    """Validate the IHDR fields; return (width, height, channels)."""
    ihdr = chunks[0][1]
    if len(ihdr) != 13:
        abort(f"IHDR is {len(ihdr)} bytes, expected 13")
    w, h, depth, colour, comp, filt, lace = struct.unpack(">IIBBBBB", ihdr)
    if (w, h) != (SIDE, SIDE):
        abort(f"image is {w}x{h}, expected {SIDE}x{SIDE}")
    if depth != 8:
        abort(f"bit depth is {depth}, expected 8")
    if colour not in (2, 6):
        abort(f"colour type {colour}, expected 2 (RGB) or 6 (RGBA)")
    if comp != 0 or filt != 0 or lace != 0:
        abort("compression, filter or interlace method is not standard")
    if not any(name == "IDAT" for name, _ in chunks):
        abort("no IDAT chunk present")
    return w, h, 3 if colour == 2 else 4


def paeth_pick(a, b, c):
    """PNG filter type 4 predictor: nearest of a, b, c to a+b-c."""
    guess = a + b - c
    da, db, dc = abs(guess - a), abs(guess - b), abs(guess - c)
    if da <= db and da <= dc:
        return a
    if db <= dc:
        return b
    return c


def inflate_scanlines(payload, width, height, channels):
    """Inflate the IDAT bytes and undo every row filter."""
    row_bytes = width * channels
    try:
        flat = zlib.decompress(payload)
    except zlib.error as exc:
        abort(f"IDAT data would not inflate: {exc}")
    want = height * (row_bytes + 1)
    if len(flat) != want:
        abort(f"inflated stream is {len(flat)} bytes, expected {want}")
    rows, above = [], bytearray(row_bytes)
    for r in range(height):
        ftype = flat[r * (row_bytes + 1)]
        row = bytearray(flat[r * (row_bytes + 1) + 1:
                             (r + 1) * (row_bytes + 1)])
        if ftype == 0:
            pass
        elif ftype == 1:
            for i in range(channels, row_bytes):
                row[i] = (row[i] + row[i - channels]) & 0xFF
        elif ftype == 2:
            for i in range(row_bytes):
                row[i] = (row[i] + above[i]) & 0xFF
        elif ftype == 3:
            for i in range(row_bytes):
                left = row[i - channels] if i >= channels else 0
                row[i] = (row[i] + ((left + above[i]) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(row_bytes):
                left = row[i - channels] if i >= channels else 0
                diag = above[i - channels] if i >= channels else 0
                row[i] = (row[i] + paeth_pick(left, above[i], diag)) & 0xFF
        else:
            abort(f"row {r} uses unknown filter type {ftype}")
        rows.append(bytes(row))
        above = row
    return rows


def grid_mean(rows, width, height, channels):
    """Sample a 16x16 grid; abort if the whole picture is one colour."""
    step_x, step_y = width // 16, height // 16
    seen, sums = set(), [0, 0, 0]
    for gy in range(16):
        for gx in range(16):
            x, y = gx * step_x + step_x // 2, gy * step_y + step_y // 2
            off = x * channels
            px = rows[y][off:off + 3]
            seen.add(tuple(px))
            for i in range(3):
                sums[i] += px[i]
    n = 16 * 16
    means = tuple(s // n for s in sums)
    print(f"  grid mean rgb={means}, distinct colours={len(seen)}")
    if len(seen) < 4:
        abort("image looks blank: fewer than 4 distinct colours sampled")


def probe_brightness(rows, width, height, channels):
    """Report the average brightness at the four corners and centre."""
    spots = [(0, 0), (width - 1, 0), (0, height - 1),
             (width - 1, height - 1), (width // 2, height // 2)]
    total = 0
    for x, y in spots:
        off = x * channels
        px = rows[y][off:off + 3]
        total += sum(px) // 3
        print(f"  probe ({x},{y}): rgb={tuple(px)}")
    print(f"  mean probe brightness: {total // len(spots)}")


def run():
    raw, chunks = walk_chunks(PICTURE)
    width, height, channels = header_ok(chunks)
    payload = b"".join(data for name, data in chunks if name == "IDAT")
    rows = inflate_scanlines(payload, width, height, channels)
    print(f"OK: {width}x{height} PNG, {len(chunks)} chunks, "
          f"{len(raw)} bytes, {channels} channels")
    probe_brightness(rows, width, height, channels)
    grid_mean(rows, width, height, channels)

    dest_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(dest_dir, exist_ok=True)
    dest = os.path.join(dest_dir, "entry.png")
    with open(dest, "wb") as fh:
        fh.write(raw)
    again = open(dest, "rb").read()
    if hashlib.sha256(again).hexdigest() != hashlib.sha256(raw).hexdigest():
        abort("delivered copy differs from the validated source")
    print(f"OK: delivered to {dest} "
          f"(sha256 {hashlib.sha256(again).hexdigest()[:16]}...)")
    print("VALIDATION PASSED")


if __name__ == "__main__":
    run()
