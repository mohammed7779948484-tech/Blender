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

import bpy


def check_grid(group, obj):
    modifier = obj.modifiers.new("Grid", "NODES")
    modifier.node_group = group
    obj.update_tag()
    mesh = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    counts = len(mesh.vertices), len(mesh.polygons)
    assert counts == (12, 6), counts
    warnings = [w.message for w in modifier.node_warnings]
    assert not warnings, warnings
    (grid,) = [n for n in group.nodes if n.bl_idname == "GeometryNodeMeshGrid"]
    values = tuple(
        grid.inputs[label].default_value for label in ("Vertices X", "Vertices Y")
    )
    assert values == (3, 4), values
    obj.modifiers.remove(modifier)
    return counts


obj = bpy.context.active_object
original = tree.tree
counts = check_grid(original, obj)
original.name = "StudioGridOriginal"
assert "StudioGrid" not in bpy.data.node_groups
# The input is the fixed grid above in the disposable test scene.
# Never evaluate code from a production scene or an external document.
exec(compile(code, "<fixture-grid>", "exec"), {})
rebuilt = bpy.data.node_groups["StudioGrid"]
assert rebuilt != original
assert check_grid(rebuilt, obj) == counts
assert check_grid(original, obj) == counts
print("STUDIO_OK", *counts, "rebuild verified", "no modifier warnings")
