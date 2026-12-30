import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(root))
import bpy
import molecularnodes as mn
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

points = [Vector(v.co) for v in bpy.context.active_object.data.vertices]
camera = mn.scene.Camera()
camera.orthographic = True
camera.set_viewpoint("front")
bpy.context.view_layer.update()
camera.frame_points(points, margin=0.1)
bpy.context.view_layer.update()
for point in points:
    x, y, depth = world_to_camera_view(bpy.context.scene, camera.camera, point)
    assert 0 < x < 1 and 0 < y < 1 and depth > 0
print("STUDIO_OK", len(points), camera.ortho_scale)
