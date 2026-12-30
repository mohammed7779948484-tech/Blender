import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
import bpy

group = bpy.data.node_groups.new("StudioBox", "GeometryNodeTree")
group.interface.new_socket(
    name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"
)
node = group.nodes.new("GeometryNodeMeshCube")
output = group.nodes.new("NodeGroupOutput")
group.links.new(node.outputs[0], output.inputs[0])
import tempfile
import zipfile

sys.path.insert(0, str(root))
import NodeToPython

NodeToPython.register()
scene = bpy.context.scene
with tempfile.TemporaryDirectory() as tmp:
    scene.ntp_geometry_node_group_slots.add().node_tree = group
    scene.ntp_options.mode = "ADDON"
    scene.ntp_options.name = "StudioTest"
    scene.ntp_options.dir_path = tmp
    assert bpy.ops.ntp.export() == {"FINISHED"}
    with zipfile.ZipFile(next(Path(tmp).glob("*.zip"))) as archive:
        scripts = [archive.read(f) for f in archive.namelist() if f.endswith(".py")]
        assert any(b"GeometryNodeMeshCube" in src for src in scripts)
        for src in scripts:
            compile(src, "<export>", "exec")
NodeToPython.unregister()
print("STUDIO_OK", len(scripts))
