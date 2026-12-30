import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
import numpy as np
import runpy

tools = runpy.run_path(str(root / "blenderproc/python/utility/MathUtility.py"))
pose = tools["build_transformation_mat"]([1, 2, 3], [0, 0, 0])
axes = ["X", "Z", "-Y"]
converted = tools["change_target_coordinate_frame_of_transformation_matrix"](pose, axes)
point = tools["change_coordinate_frame_of_point"]([1, 2, 3], axes)
assert np.allclose(converted[:3, 3], point)
assert np.allclose(point, [1, 3, -2])
assert np.isclose(np.linalg.det(converted[:3, :3]), 1.0)
sample = runpy.run_path(str(root / "blenderproc/python/sampler/Sphere.py"))["sphere"]
np.random.seed(42)
samples = np.array([sample(point, 5, "SURFACE") for _ in range(32)])
assert np.allclose(np.linalg.norm(samples - point, axis=1), 5)
print("STUDIO_OK", point, len(samples))
