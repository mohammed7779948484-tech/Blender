import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
import runpy
import numpy as np

layout = runpy.run_path(str(root / "src/bpyrenderer/camera/layout.py"))
points, poses, elevations, angles = layout["get_camera_positions_on_sphere"](
    center=(0, 0, 0), radius=3, elevations=[0, 35], num_camera_per_layer=6
)
assert len(points) == len(poses) == 12
for point, pose in zip(points, poses):
    assert abs(point.length - 3.0) < 0.001
    assert np.allclose(pose[:3, 2], np.asarray(point) / 3, atol=1e-5)
print("STUDIO_OK", len(poses))
