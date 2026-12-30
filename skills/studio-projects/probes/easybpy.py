import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(root))
import easybpy
import bpy

easybpy.set_frame_interval(12, 54)
easybpy.set_frame(36)
easybpy.create_cube()
scene = bpy.context.scene
assert (scene.frame_start, scene.frame_end, scene.frame_current) == (12, 54, 36)
assert len([o for o in scene.objects if o.type == "MESH"]) == 2
print("STUDIO_OK", scene.frame_current)
