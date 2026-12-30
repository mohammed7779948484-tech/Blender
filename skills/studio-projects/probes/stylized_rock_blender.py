from pathlib import Path
import os
import sys

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True

import bpy

import importlib.util

spec = importlib.util.spec_from_file_location(
    "stylized_rock", source / "StylizedRock.py"
)
addon = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = addon
spec.loader.exec_module(addon)
addon.register()

obj = bpy.context.object
assert bpy.ops.object.stylized_rock_modifiers() == {"FINISHED"}
mesh = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
assert len(mesh.vertices) > len(obj.data.vertices)
print("STUDIO_OK", [m.type for m in obj.modifiers], len(mesh.vertices))
