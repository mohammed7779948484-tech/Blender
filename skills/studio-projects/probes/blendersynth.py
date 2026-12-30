import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
import bpy
import runpy
import mathutils

functions = runpy.run_path(str(root / "blendersynth/annotations/utils.py"))
scene = bpy.context.scene
scene.render.resolution_x = 640
scene.render.resolution_y = 480
scene.camera.location = (0, 0, 8)
scene.camera.rotation_euler = (0, 0, 0)
bpy.context.view_layer.update()
point = mathutils.Vector((0, 0, 0))
x, y = functions["project_point_to_image"](point, scene, scene.camera)
assert abs(x - 320) < 1e-3 and abs(y - 240) < 1e-3
print("STUDIO_OK", x, y)
