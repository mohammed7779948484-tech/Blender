from pathlib import Path
import os
import sys

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True

import bpy

import importlib.util

spec = importlib.util.spec_from_file_location(
    "vipermesh", source / "addon/vipermesh-addon.py"
)
addon = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = addon
spec.loader.exec_module(addon)


# Call the local handler directly without opening a socket.
handler = addon.BlenderMCPServer()
before = handler.get_scene_info()
bpy.ops.mesh.primitive_cube_add(location=(1, 2, 3))
bpy.context.object.name = "Marker"
after = handler.get_scene_info()
assert after["object_count"] == before["object_count"] + 1
assert any(o["name"] == "Marker" for o in after["objects"])
print("STUDIO_OK", before["object_count"], after["object_count"])
