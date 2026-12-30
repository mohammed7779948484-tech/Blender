from pathlib import Path
import os
import sys

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True

import bpy

import importlib.util

spec = importlib.util.spec_from_file_location(
    "source_engine_collision_tools", source / "__init__.py"
)
addon = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = addon
spec.loader.exec_module(addon)
addon.register()

# The upstream popup requires a window. Collect diagnostics in the log instead.
addon.display_msg_box = lambda *args, **kwargs: print(args, kwargs)
assert bpy.ops.object.src_eng_gen_faces() == {"FINISHED"}
meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
assert len(meshes) >= 2
print("STUDIO_OK", [(obj.name, len(obj.data.polygons)) for obj in meshes])
