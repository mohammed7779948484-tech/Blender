import os
import sys
from pathlib import Path

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))
import bpy

sys.path.insert(0, str(source / "server/scripts"))
from process_model import apply_procedural_animation

apply_procedural_animation("spin")
bpy.context.scene.frame_set(31)
obj = bpy.data.objects["Cube"]
assert abs(obj.rotation_euler.z - 3.14159) < 0.001
print("STUDIO_OK", obj.animation_data.action.name, obj.rotation_euler.z)
