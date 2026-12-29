"""Transfer a path to Blender and cut lengths to timeline markers."""

import bpy
from .geometry import attach


def svg_path(data, scale=0.01, samples=16, name="Outline", bevel=0.012):
    from svgpathtools import parse_path

    if not 2 <= samples <= 256 or scale <= 0:
        raise ValueError("Invalid sampling")
    paths = parse_path(data).continuous_subpaths()
    if not paths:
        raise ValueError("Empty SVG path")
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = bevel
    for part in paths:
        spline = curve.splines.new("POLY")
        coords = [seg.point(i / samples) for seg in part for i in range(samples)]
        spline.use_cyclic_u = part.isclosed()
        if not spline.use_cyclic_u:
            coords.append(part[-1].end)
        spline.points.add(len(coords) - 1)
        for v, p in zip(spline.points, coords):
            v.co = (p.real * scale, -p.imag * scale, 0, 1)
    return attach(name, curve, (0, 0, 0), "Graphics")


def editorial(cuts, start=1):
    import opentimelineio as otio

    s = bpy.context.scene
    fps = s.render.fps / s.render.fps_base
    timeline = otio.schema.Timeline(name="Assembly")
    track = otio.schema.Track(kind=otio.schema.TrackKind.Video)
    timeline.tracks.append(track)
    time = otio.opentime.RationalTime
    if not cuts:
        raise ValueError("No cuts")
    for name, n in cuts:
        if not isinstance(n, int) or n < 1:
            raise ValueError("Frames must be positive integers")
        clip = otio.schema.Clip(
            name=name, source_range=otio.opentime.TimeRange(time(0, fps), time(n, fps))
        )
        track.append(clip)
    for clip in track:
        offset = round(clip.range_in_parent().start_time.value)
        s.timeline_markers.new(clip.name, frame=start + offset)
    text = bpy.data.texts.new("Assembly.otio")
    text.write(otio.adapters.write_to_string(timeline, adapter_name="otio_json"))
    return text
