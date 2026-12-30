import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(root / "skills/procedural-blender-nodes"))
from nodekit.graph import Graph

graph = Graph("StudioGrid", kind="GEOMETRY", description="Validation", modifier=True)
node = graph.node("GeometryNodeMeshGrid", **{"Vertices X": 3, "Vertices Y": 4})
graph.output("Geometry", "GEOMETRY", node["Mesh"])
graph.finish()

import bpy

obj = bpy.context.active_object
obj.modifiers.new("Grid", "NODES").node_group = bpy.data.node_groups["StudioGrid"]
mesh = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
assert (len(mesh.vertices), len(mesh.polygons)) == (12, 6)
print("STUDIO_OK", len(mesh.vertices), len(mesh.polygons))
