"""Bake numbered, synchronized ST-FLIP point samples for a small liquid test."""

import argparse
import json
from pathlib import Path
import sys

import numpy as np

parser = argparse.ArgumentParser()
parser.add_argument("source", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument("--backend", choices=["cpu", "cuda"], default="cpu")
parser.add_argument("--frames", type=int, choices=range(2, 49), default=12)
parser.add_argument("--library", type=Path)
args = parser.parse_args(
    sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else None
)
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from projects import catalogue, select
from snapshots import verify

project = select(catalogue(), "P063")
source = verify(project, args.source.resolve())
if args.library:
    sys.path.append(str(args.library.resolve(strict=True)))
sys.path.insert(0, str(source))
from stflip import STFLIPSolver, Params

fps = 24
params = Params(
    resolution=(16, 12, 16),
    dx=0.075,
    gravity=(0, 0, -9.81),
    frame_dt=1 / fps,
    particles_per_cell=3,
    seed=103,
)
solver = STFLIPSolver(params, args.backend)
assert solver.be.is_gpu == (args.backend == "cuda")
mask = np.zeros(params.resolution, dtype=bool)
mask[2:7, 2:10, 2:12] = True
solver.add_liquid_mask(mask)
out = args.output.resolve()
out.mkdir(parents=True, exist_ok=False)
samples = []
for frame in range(1, args.frames + 1):
    if frame > 1:
        solver.step_frame()
    points, velocity = solver.get_render_particles()
    assert points.shape == velocity.shape and len(points)
    assert np.isfinite(points).all() and np.isfinite(velocity).all()
    path = out / f"liquid-{frame:04d}.npz"
    np.savez_compressed(path, position=points, velocity=velocity)
    with np.load(path, allow_pickle=False) as data:
        assert np.array_equal(data["position"], points) and np.array_equal(
            data["velocity"], velocity
        )
    samples.append(
        dict(
            file=path.name,
            frame=frame,
            count=len(points),
            mean_z=float(points[:, 2].mean()),
        )
    )
assert samples[1]["mean_z"] < samples[0]["mean_z"]
report = dict(
    revision=project["rev"],
    backend=args.backend,
    fps=fps,
    units="m",
    up="Z",
    velocity_units="m/s",
    grid_spacing=params.dx,
    seed=103,
    samples=samples,
)
(out / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print("STUDIO_LIQUID", out, len(samples), samples[-1])
