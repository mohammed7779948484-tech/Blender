import os
import sys
from pathlib import Path

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))
import bpy

with bpy.data.libraries.load(str(source / "FI_ShipKit.blend")) as (available, selected):
    assert "FI_FrameShip" in available.node_groups
    selected.node_groups = ["FI_FrameShip"]
obj = bpy.data.objects.new("Ship", bpy.data.meshes.new("Hull"))
bpy.context.scene.collection.objects.link(obj)
obj.modifiers.new("Frame", "NODES").node_group = selected.node_groups[0]
mesh = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
assert len(mesh.vertices) > 100 and len(mesh.polygons) > 100
print("STUDIO_OK", len(mesh.vertices), len(mesh.polygons))
