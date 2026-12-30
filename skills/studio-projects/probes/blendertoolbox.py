import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(root))
from blendertoolbox import lookAt
from mathutils import Vector
import bpy

cam = bpy.context.scene.camera
target = Vector((1, -3, 2))
lookAt(cam, target)
bpy.context.view_layer.update()
direction = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
score = direction.dot((target - cam.location).normalized())
assert score > 0.99999
print("STUDIO_OK", score)
