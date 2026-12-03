#!/usr/bin/env python3
"""Copy entry.png to the output directory, after validating it.

Writes <MAKEFUN_OUTPUT_DIR or /output>/entry.png. The copy is byte for
byte identical on every run. Exits 1 when the source image is not a
well-formed PNG of 1024x1024 pixels under 1 MiB. Standard library only.
"""

import os
import struct
import sys
import zlib

MAX_BYTES = 1048576
EXPECTED_W, EXPECTED_H = 1024, 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def validate_png(data):
    """Check the PNG structure; raise ValueError on any defect."""
    if len(data) > MAX_BYTES:
        raise ValueError("entry.png is over 1 MiB")
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("not a PNG file (bad signature)")
    pos = len(PNG_SIGNATURE)
    seen_ihdr = False
    seen_iend = False
    while pos < len(data):
        if pos + 8 > len(data):
            raise ValueError("truncated PNG chunk header")
        length, tag = struct.unpack(">I4s", data[pos:pos + 8])
        end = pos + 12 + length
        if end > len(data):
            raise ValueError("truncated PNG chunk: %r" % tag)
        chunk_data = data[pos + 8:pos + 8 + length]
        stored_crc = struct.unpack(">I", data[pos + 8 + length:end])[0]
        if zlib.crc32(tag + chunk_data) & 0xFFFFFFFF != stored_crc:
            raise ValueError("bad CRC in PNG chunk: %r" % tag)
        if tag == b"IHDR":
            if seen_ihdr:
                raise ValueError("duplicate IHDR chunk")
            seen_ihdr = True
            w, h, depth, ctype = struct.unpack(">IIBB", chunk_data[:10])
            if (w, h) != (EXPECTED_W, EXPECTED_H):
                raise ValueError("expected 1024x1024, got %dx%d" % (w, h))
            if depth != 8 or ctype != 2:
                raise ValueError("expected 8-bit RGB PNG")
        elif tag == b"IEND":
            seen_iend = True
            if end != len(data):
                raise ValueError("trailing data after IEND")
        pos = end
    if not seen_ihdr:
        raise ValueError("missing IHDR chunk")
    if not seen_iend:
        raise ValueError("missing IEND chunk")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    dst = os.path.join(out_dir, "entry.png")
    try:
        with open(src, "rb") as f:
            data = f.read()
        validate_png(data)
    except (OSError, ValueError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    with open(dst, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes)" % (dst, len(data)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
