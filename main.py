#!/usr/bin/env python3
"""make.fun entry: "Sum up 3 December's world news in one image"
(news-image-20261203).

The finished poster ships in this repository as entry.png —
"THE WORLD IN ONE DAY", Thursday 3 December 2026. Six panels:
Kim Jong Un in Beijing for talks with Xi Jinping; Warren
Buffett dead at 96; a migrant boat capsized off Mauritania;
oil above $96 a barrel; flash-flood warnings in California;
'slopaganda' named word of the year. A ticker along the bottom
carries three more: India's parliament grows to 850 seats with
a third reserved for women, the Pentagon reports a Chinese
anti-satellite test, and Michael Caine is dead at 93.

Running this program checks the poster against the bounty's
gate and then copies it, byte for byte, into the output
directory: MAKEFUN_OUTPUT_DIR when set, /output otherwise.
Copying a finished image is the shape the rules themselves
recommend for this bounty, and it keeps the two graded runs
byte-identical by construction.
"""

import hashlib
import os
import struct
import zlib

REPO_DIR = os.path.dirname(os.path.abspath(__file__))
POSTER_PATH = os.path.join(REPO_DIR, "entry.png")
BYTE_LIMIT = 1024 * 1024
SIDE_LIMIT = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def check_png(blob: bytes) -> None:
    """Walk the PNG chunk by chunk. The signature must be exact,
    every chunk's CRC must match its bytes, the first chunk must
    be a 13-byte IHDR with sane dimensions, and an IEND chunk
    must close the file — anything less is not a whole image.
    Walking the chunks, rather than trusting the header alone,
    also catches a poster truncated mid-way, which a header-only
    check would wave through to the judge as a broken picture."""
    if blob[:8] != PNG_SIGNATURE:
        raise ValueError("missing the 8-byte PNG signature")
    pos = 8
    saw_iend = False
    first = True
    while pos + 8 <= len(blob):
        size = struct.unpack(">I", blob[pos:pos + 4])[0]
        kind = blob[pos + 4:pos + 8]
        body = blob[pos + 8:pos + 8 + size]
        if len(body) != size or pos + 12 + size > len(blob):
            raise ValueError(f"chunk {kind!r} runs past the end of the file")
        crc_seen = struct.unpack(">I", blob[pos + 8 + size:pos + 12 + size])[0]
        crc_real = zlib.crc32(kind + body) & 0xFFFFFFFF
        if crc_seen != crc_real:
            raise ValueError(f"chunk {kind!r} fails its CRC check")
        if first and (kind != b"IHDR" or size != 13):
            raise ValueError("the first chunk is not a 13-byte IHDR")
        if kind == b"IHDR":
            width, height = struct.unpack(">II", body[:8])
            if width == 0 or height == 0:
                raise ValueError("the poster has a zero dimension")
            if width > SIDE_LIMIT or height > SIDE_LIMIT:
                raise ValueError(f"the poster is {width}x{height}, over the cap")
        if kind == b"IEND":
            saw_iend = True
            break
        first = False
        pos += 12 + size
    if not saw_iend:
        raise ValueError("no IEND chunk: the PNG is truncated")


def check_jpeg(blob: bytes) -> None:
    """A JPEG entry would have to open with the SOI marker and
    close with EOI; this entry is a PNG, so anything else that
    reaches here is simply the wrong file."""
    if blob[:2] != b"\xff\xd8" or blob[-2:] != b"\xff\xd9":
        raise ValueError("not a complete JPEG either")
    raise ValueError("this entry ships a PNG, not a JPEG")


def check_poster(blob: bytes) -> None:
    if len(blob) > BYTE_LIMIT:
        raise ValueError(f"the poster is {len(blob)} bytes, over the 1 MiB cap")
    if blob[:8] == PNG_SIGNATURE:
        check_png(blob)
    else:
        check_jpeg(blob)


def run() -> None:
    with open(POSTER_PATH, "rb") as handle:
        blob = handle.read()
    check_poster(blob)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    with open(target, "wb") as handle:
        handle.write(blob)
    with open(target, "rb") as handle:
        landed = handle.read()
    if landed != blob:
        raise ValueError("entry.png on disk differs from the shipped poster")
    short = hashlib.sha256(blob).hexdigest()[:16]
    print(f"wrote {target} ({len(blob)} bytes, sha256 {short}…)")


if __name__ == "__main__":
    run()
