import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
import tomllib
from tempfile import TemporaryDirectory

with TemporaryDirectory() as tmp:
    version = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))[
        "project"
    ]["version"]
    meta = Path(tmp) / f"nodebpy-{version}.dist-info"
    meta.mkdir()
    (meta / "METADATA").write_text(f"Name: nodebpy\nVersion: {version}\n")
    sys.path[:0] = [str(root / "src"), tmp]
    from nodebpy import geometry as g

with g.tree("StudioGrid", is_modifier=True) as tree:
    g.Grid(vertices_x=3, vertices_y=4) >> tree.outputs.geometry("Geometry")
code = tree.to_python()
assert "Grid(" in code
compile(code, "<grid>", "exec")
print(len(code))

import bpy

obj = bpy.context.active_object
obj.modifiers.new("Grid", "NODES").node_group = bpy.data.node_groups["StudioGrid"]
mesh = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
assert (len(mesh.vertices), len(mesh.polygons)) == (12, 6)
print("STUDIO_OK", len(mesh.vertices), len(mesh.polygons))
