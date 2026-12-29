"""Read-only Blender scene checks. Pass -- --help to see CLI options."""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector


def parse():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True, help="New .json path. Existing files are protected.")
    cli.add_argument("--object", action="append", default=[], help="Exact name of one geometry object. Repeatable.")
    cli.add_argument("--margin", type=float, default=0.03, help="Per-edge fraction of uncropped camera gate.")
    cli.add_argument("--start", type=int)
    cli.add_argument("--end", type=int)
    cli.add_argument("--step", type=int, default=1)
    args = cli.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if not 0 <= args.margin < 0.5 or args.step < 1:
        cli.error("Use a margin in [0,0.5) and a positive integer step.")
    if args.out.suffix.lower() != ".json" or args.out.exists():
        cli.error("Choose an unused .json output path.")
    return args


def external_assets():
    """Only direct paths. Sequence members and caches need separate verification."""
    missing, manual = [], []
    packed = 0
    for category in ("images", "fonts", "movieclips", "sounds", "libraries"):
        for asset in getattr(bpy.data, category):
            if getattr(asset, "packed_file", None) or getattr(asset, "packed_files", None):
                packed += 1
                continue
            raw = asset.filepath
            if raw == "<builtin>" or getattr(asset, "source", "") in {"GENERATED", "VIEWER"}:
                continue
            identifier = category + "/" + asset.name
            if not raw or getattr(asset, "source", "") in {"TILED", "SEQUENCE"}:
                manual.append(identifier)
                continue
            path = bpy.path.abspath(raw, library=asset.library)
            if not Path(path).is_file():
                missing.append(identifier)
    return dict(packed=packed, unresolved=missing, manual=manual)


def projection(scene, cam, obj, margin):
    if cam.data.type not in {"PERSP", "ORTHO"}:
        raise ValueError("Only rectilinear perspective and orthographic cameras are supported")
    if obj.type not in {"MESH", "CURVE", "FONT", "SURFACE", "META"} or all(
            tuple(v) == (-1.0, -1.0, -1.0) for v in obj.bound_box):
        raise ValueError("Select geometry with a usable bounding box: " + obj.name)
    points = [world_to_camera_view(scene, cam, obj.matrix_world @ Vector(v)) for v in obj.bound_box]
    if not all(math.isfinite(a) for p in points for a in p):
        raise ValueError("Non-finite projection: " + obj.name)
    x, y, z = zip(*points)
    edges = [min(x), min(y), 1-max(x), 1-max(y)]
    flags = []
    if min(z) < cam.data.clip_start or max(z) > cam.data.clip_end:
        flags.append("depth_clip")
    if min(edges) < margin:
        flags.append("margin")
    if obj.hide_render:
        flags.append("hide_render")
    if not abs(obj.matrix_world.to_3x3().determinant()) or max(x) == min(x) or max(y) == min(y):
        flags.append("collapsed")
    return dict(edge_distance=[round(v, 6) for v in edges], flags=flags)


def audit(scene, opt):
    r = scene.render
    first = opt.start if opt.start is not None else scene.frame_start
    last = opt.end if opt.end is not None else scene.frame_end
    if not scene.frame_start <= first <= last <= scene.frame_end:
        raise ValueError("Requested range must be inside the scene timeline")
    if r.use_border or r.use_multiview:
        raise ValueError("Border and multi-view renders require a dedicated check")
    objects = [bpy.context.view_layer.objects[name] for name in dict.fromkeys(opt.object)]
    frames = list(range(first, last+1, opt.step))
    if frames[-1] != last:
        frames.append(last)
    rate = r.fps / r.fps_base
    data = dict(source=Path(bpy.data.filepath).name, blender=bpy.app.version_string,
                engine=r.engine, timeline=[scene.frame_start, scene.frame_end], scene_step=scene.frame_step,
                fps=rate, duration_seconds=(scene.frame_end-scene.frame_start+1) / rate,
                resolution=[r.resolution_x, r.resolution_y], percent=r.resolution_percentage,
                view_transform=scene.view_settings.view_transform, assets=external_assets(),
                margin=opt.margin, edge_order=["left","bottom","right","top"],
                samples=[], flagged_frames={o.name: [] for o in objects})
    for f in frames:
        scene.frame_set(f)
        deps = bpy.context.evaluated_depsgraph_get()
        if not scene.camera or scene.camera.type != "CAMERA":
            raise ValueError(f"No valid active camera at frame {f}")
        cam = scene.camera.evaluated_get(deps)
        row = dict(frame=f, camera=cam.name, position=[round(v, 6) for v in cam.matrix_world.translation],
                   lens_mm=cam.data.lens if cam.data.type == "PERSP" else None, targets={})
        for ob in objects:
            target = projection(scene, cam, ob.evaluated_get(deps), opt.margin)
            row["targets"][ob.name] = target
            if target["flags"]:
                data["flagged_frames"][ob.name].append(f)
        data["samples"].append(row)
    data["needs_review"] = bool(any(data["flagged_frames"].values()) or data["assets"]["manual"]
                                or data["assets"]["unresolved"] or scene.frame_step != 1)
    return data


def main():
    args = parse()
    scene = bpy.context.scene
    current = scene.frame_current, scene.frame_subframe
    try:
        report = audit(scene, args)
    finally:
        scene.frame_set(current[0], subframe=current[1])
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x", encoding="utf-8") as file:
        json.dump(report, file, ensure_ascii=False, indent=2, allow_nan=False)
    print("Sampled:", len(report["samples"]), "Needs review:", report["needs_review"], args.out)


if __name__ == "__main__":
    main()
