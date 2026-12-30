import os
import sys
from pathlib import Path

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))
import bpy

import importlib.util


def addon(name, root=source):
    spec = importlib.util.spec_from_file_location(name, root / "__init__.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    module.register()
    return module


addon("hardflow")
assert bpy.ops.object.hardflow_add_primitive(kind="CUBE", size=2.0) == {"FINISHED"}
obj = bpy.context.object
assert len(obj.data.vertices) == 8
from hardflow.core.boolean import add_boolean
import bmesh

bpy.ops.mesh.primitive_cube_add(size=1)
add_boolean(obj, bpy.context.object)
cut = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
bm = bmesh.new()
bm.from_mesh(cut.data)
volume = bm.calc_volume()
bm.free()
assert abs(volume - 7) < 0.001
print("STUDIO_OK", obj.name, volume)
