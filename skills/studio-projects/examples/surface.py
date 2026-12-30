"""Reconstruct a single ST-FLIP sample with pysplashsurf and export an OBJ in metres."""

import argparse
import json
from pathlib import Path
import sys

parser = argparse.ArgumentParser()
parser.add_argument("cache", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument("--frame", type=int, default=6)
parser.add_argument(
    "--radius",
    type=float,
    required=True,
    help="Reconstruction particle radius in metres",
)
parser.add_argument("--library", type=Path)
args = parser.parse_args()
if args.library:
    sys.path.append(str(args.library.resolve(strict=True)))
import numpy as np
import pysplashsurf

report = json.loads((args.cache / "manifest.json").read_text("utf-8"))
if (
    report["units"] != "m"
    or report["up"] != "Z"
    or not 1 <= args.frame <= len(report["samples"])
):
    raise ValueError("Expected a Z-up, metre-scale liquid cache and an available frame")
if not 0.1 <= args.radius / report["grid_spacing"] <= 1:
    raise ValueError("Choose a test radius between 0.1 and 1 grid cell")
with np.load(args.cache / f"liquid-{args.frame:04d}.npz", allow_pickle=False) as data:
    xyz = np.ascontiguousarray(data["position"], dtype=np.float32)
assert np.isfinite(xyz).all() and xyz.shape == (
    report["samples"][args.frame - 1]["count"],
    3,
)
result, _ = pysplashsurf.reconstruction_pipeline(
    xyz,
    particle_radius=args.radius,
    rest_density=1000.0,
    smoothing_length=2.0,
    cube_size=0.5,
    iso_surface_threshold=0.6,
)
mesh = result.mesh
verts, faces = mesh.vertices, mesh.triangles
assert (
    np.isfinite(verts).all()
    and len(faces)
    and faces.min() >= 0
    and faces.max() < len(verts)
)
args.output.parent.mkdir(exist_ok=True, parents=True)
with args.output.open("x", encoding="ascii") as f:
    f.write("# Z up, metres\no Liquid\n")
    np.savetxt(f, verts, fmt="v %.8g %.8g %.8g")
    np.savetxt(f, faces + 1, fmt="f %d %d %d")
print("STUDIO_SURFACE", args.output, len(verts), len(faces))
