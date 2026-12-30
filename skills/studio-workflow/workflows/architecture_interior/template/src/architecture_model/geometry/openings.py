"""Architectural wall segments around a rectangular opening; no Blender dependency."""


def around_opening(span, height, width, bottom, opening_height, offset=0, pier=0.3):
    left = span / 2 + offset - width / 2
    right = span / 2 - offset - width / 2
    if min(left, right) < pier or bottom < 0 or bottom + opening_height > height - 0.15:
        raise ValueError("Opening exceeds wall pier or lintel")
    result = [
        (-span / 2 + left / 2, 0, left, height),
        (span / 2 - right / 2, 0, right, height),
    ]
    if bottom > 0:
        result.append((offset, 0, width, bottom))
    result.append(
        (offset, bottom + opening_height, width, height - bottom - opening_height)
    )
    return result
