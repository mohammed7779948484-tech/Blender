import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
from tempfile import TemporaryDirectory
import shutil

with TemporaryDirectory() as tmp:
    shutil.copytree(
        root, Path(tmp) / "geometry_script", ignore=shutil.ignore_patterns(".git")
    )
    sys.path.insert(0, tmp)
    from geometry_script import tree, grid, Geometry

    @tree("StudioGrid")
    def studio_grid(geometry: Geometry):
        return grid(vertices_x=3, vertices_y=4).mesh


import bpy

obj = bpy.context.active_object
obj.modifiers.new("Grid", "NODES").node_group = bpy.data.node_groups["StudioGrid"]
mesh = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
assert (len(mesh.vertices), len(mesh.polygons)) == (12, 6)
print("STUDIO_OK", len(mesh.vertices), len(mesh.polygons))
