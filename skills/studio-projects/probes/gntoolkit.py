import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
import importlib.util

spec = importlib.util.spec_from_file_location("gnt", root / "__init__.py")
pkg = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = pkg
spec.loader.exec_module(pkg)
import bpy

group = bpy.data.node_groups.new("StudioBox", "GeometryNodeTree")
group.interface.new_socket(
    name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"
)
node = group.nodes.new("GeometryNodeMeshCube")
output = group.nodes.new("NodeGroupOutput")
group.links.new(node.outputs[0], output.inputs[0])
from gnt.serializer import serialize_node_tree
import json


def dump():
    return json.dumps(serialize_node_tree(group), sort_keys=True)


before = dump()
assert "GeometryNodeMeshCube" in before and before == dump()
node.inputs[0].default_value = (1, 2, 3)
assert before != dump()
print("STUDIO_OK", len(before))
