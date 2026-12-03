#!/usr/bin/env python3
"""Entry for the make.fun bounty "Sum up 3 December's world news
in one image" (news-image-20261203).

The repository ships the finished image as entry.png: a one-page
poster, "THE WORLD IN ONE DAY — THURSDAY 3 DECEMBER 2026", with
six panels (Kim Jong Un in Beijing for talks with Xi Jinping on
his first state visit to China in years; Warren Buffett dead at
96; a migrant boat capsized off Mauritania with scores dead; oil
above $96 a barrel on Strait of Hormuz fears; flash-flood
warnings in California; and Oxford naming 'slopaganda' its word
of the year) plus a ticker of three more stories (India's
parliament expansion, the Pentagon's anti-satellite report, and
Michael Caine dead at 93).

The program validates the image against the bounty's gate and
copies it to entry.png in the output directory
(MAKEFUN_OUTPUT_DIR locally, /output in the grader). The rules
themselves suggest this shape: "the simplest entry is a
repository holding the image and a one-line program that copies
it there".
"""

import hashlib
import os
import struct
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
MAX_BYTES = 1048576  # 1 MiB
MAX_SIDE = 1024


def validate(data: bytes) -> None:
    """Mirror the bounty gate: a whole PNG or JPEG, at most 1 MiB,
    at most 1024 by 1024 pixels. For a PNG the header is checked
    properly — the IHDR chunk must be first, its CRC must match,
    and neither dimension may be zero — because the gate reads the
    file as a whole image, not as loose bytes."""
    if len(data) > MAX_BYTES:
        raise ValueError(f"image is {len(data)} bytes, over the 1 MiB cap")
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        if data[8:12] != b"\x00\x00\x00\x0d" or data[12:16] != b"IHDR":
            raise ValueError("PNG does not open with a 13-byte IHDR chunk")
        stored_crc = struct.unpack(">I", data[29:33])[0]
        if stored_crc != zlib.crc32(data[12:29]) & 0xFFFFFFFF:
            raise ValueError("PNG IHDR checksum does not match its contents")
        width, height = struct.unpack(">II", data[16:24])
        if width == 0 or height == 0:
            raise ValueError("PNG has a zero dimension")
        if width > MAX_SIDE or height > MAX_SIDE:
            raise ValueError(f"PNG is {width}x{height}, over 1024 on a side")
    elif data[:2] == b"\xff\xd8":
        if data[-2:] != b"\xff\xd9":
            raise ValueError("JPEG does not end with its end marker")
    else:
        raise ValueError("image is neither PNG nor JPEG")


def main() -> None:
    with open(SOURCE, "rb") as handle:
        data = handle.read()
    validate(data)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as handle:
        handle.write(data)
    digest = hashlib.sha256(data).hexdigest()[:16]
    print(f"wrote {path} ({len(data)} bytes, sha256 {digest}…)")


if __name__ == "__main__":
    main()
