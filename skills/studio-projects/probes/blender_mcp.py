from pathlib import Path
import os
import sys

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True

import bpy

sys.path.insert(0, str(source / "addon"))
import blender_bridge_addon as bridge

bpy.ops.mesh.primitive_cone_add()
bridge._pending_task = {"cmd": "get_scene_info"}
bridge._process_pending()
info = bridge._result_data
assert info["object_count"] == len(bpy.context.scene.objects)
assert any(o["name"] == "Cone" for o in info["objects"])
print("STUDIO_OK", info["object_count"])
