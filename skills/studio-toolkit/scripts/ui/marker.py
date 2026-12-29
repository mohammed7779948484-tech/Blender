"""Generate a small local uncompressed AVI without ffmpeg or Python packages."""

import struct
from math import isfinite


def chunk(tag, payload):
    return (
        tag
        + struct.pack("<I", len(payload))
        + payload
        + (b"\x00" if len(payload) % 2 else b"")
    )


def movie():
    width, height, count, rate = 160, 120, 12, 24
    size = 3 * width * height
    info = struct.pack(
        "<14I",
        1_000_000 // rate,
        size * rate,
        0,
        16,
        count,
        0,
        1,
        size,
        width,
        height,
        0,
        0,
        0,
        0,
    )
    stream = struct.pack(
        "<4s4sIHH8I4h",
        b"vids",
        b"DIB ",
        0,
        0,
        0,
        0,
        1,
        rate,
        0,
        count,
        size,
        0xFFFFFFFF,
        0,
        0,
        0,
        width,
        height,
    )
    fmt = struct.pack("<IiiHHIIiiII", 40, width, height, 1, 24, 0, size, 0, 0, 0, 0)
    header = chunk(
        b"LIST",
        b"hdrl"
        + chunk(b"avih", info)
        + chunk(b"LIST", b"strl" + chunk(b"strh", stream) + chunk(b"strf", fmt)),
    )
    pixels = bytearray(b"movi")
    index = bytearray()
    for frame in range(count):
        raw = bytearray([24]) * size
        x = 40 + frame * 6
        for dx in range(-6, 7):
            for dy in range(-6, 7):
                if dx * dx + dy * dy <= 36:
                    start = 3 * ((height - 1 - (60 + dy)) * width + x + dx)
                    raw[start : start + 3] = bytes([245]) * 3
        index.extend(struct.pack("<4sIII", b"00db", 16, len(pixels), size))
        pixels.extend(chunk(b"00db", raw))
    return chunk(
        b"RIFF", b"AVI " + header + chunk(b"LIST", pixels) + chunk(b"idx1", index)
    )


def check_path(markers):
    usable = {f: (x, y) for f, x, y in markers if 1 <= f <= 12}
    if not set(range(1, 12)).issubset(usable):
        raise ValueError(
            f"Expected contiguous tracked frames 1-11. Got {sorted(usable)}"
        )
    if not all(isfinite(x) and isfinite(y) for x, y in usable.values()):
        raise ValueError("Non-finite marker coordinates")
    err = max(
        max(abs(x - (40 + 6 * (frame - 1))), abs(y - 60))
        for frame, (x, y) in usable.items()
    )
    if not 0 <= err <= 2:
        raise ValueError(f"Trajectory error {err:.2f} px exceeds 2 px")
    return f"{len(usable)} frames. Maximum coordinate error {err:.2f} px. Marker translation only."
