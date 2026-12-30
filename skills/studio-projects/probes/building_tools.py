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


addon("building_tools")
assert bpy.ops.btools.add_floorplan() == {"FINISHED"}
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
assert bpy.ops.btools.add_floors(props={"floor_count": 3, "floor_height": 3.0}) == {
    "FINISHED"
}
bpy.ops.object.mode_set(mode="OBJECT")
obj = bpy.context.object
assert obj.dimensions.z >= 9
print("STUDIO_OK", obj.dimensions.z, len(obj.data.polygons))
