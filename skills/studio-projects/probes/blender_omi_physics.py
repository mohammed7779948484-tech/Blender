from pathlib import Path
import os
import sys

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True

import bpy

import importlib.util

spec = importlib.util.spec_from_file_location(
    "omi_physics_body_gltf_extension", source / "omi_physics_body_gltf_extension.py"
)
addon = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = addon
spec.loader.exec_module(addon)
addon.register()

obj = bpy.context.object
obj.dimensions = (4, 6, 2)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
settings = obj.omi_physics_props
settings.is_collision = True
settings.shape_type = "box"
assert bpy.ops.object.omi_physics_auto_fit() == {"FINISHED"}
assert tuple(settings.box_size) == (4, 6, 2)
print("STUDIO_OK", tuple(settings.box_size))
