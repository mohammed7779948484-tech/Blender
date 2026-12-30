import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(root))
import bpy
import numpy as np
from blendify import scene

scene.set_perspective_camera((64, 48), fov_x=0.8, translation=(0, 0, 6))
bpy.ops.mesh.primitive_cube_add()
bpy.context.scene.render.compositor_device = "CPU"
color, depth, albedo = scene.render(
    use_gpu=False, samples=2, save_depth=True, save_albedo=True, aa_filter_width=0
)
assert color.shape[:2] == depth.shape[:2] == albedo.shape[:2] == (48, 64)
assert 4.9 < float(depth[24, 32]) < 5.1
assert np.any(albedo[:, :, :3] > 0)
print(
    "STUDIO_OK",
    color.shape,
    depth.shape,
    albedo.shape,
    float(depth[24, 32]),
    flush=True,
)
