import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
import importlib.util

spec = importlib.util.spec_from_file_location("geonodes", root / "__init__.py")
pkg = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = pkg
spec.loader.exec_module(pkg)


@pkg.modifier("StudioGrid")
def studio_grid():
    pkg.Mesh.Grid(vertices_x=3, vertices_y=4).out()


studio_grid.build()

import bpy

obj = bpy.context.active_object
obj.modifiers.new("Grid", "NODES").node_group = bpy.data.node_groups["StudioGrid"]
mesh = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
assert (len(mesh.vertices), len(mesh.polygons)) == (12, 6)
print("STUDIO_OK", len(mesh.vertices), len(mesh.polygons))
