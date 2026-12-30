import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
import importlib.util

spec = importlib.util.spec_from_file_location("runner", root / "__init__.py")
pkg = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = pkg
spec.loader.exec_module(pkg)
import bpy
import json
from runner.serialize import serialize_node_tree
from runner.deserialize import deserialize_node_tree

tree = bpy.data.node_groups.new("Studio", "ShaderNodeTree")
a = tree.nodes.new("ShaderNodeValue")
a.outputs[0].default_value = 0.75
b = tree.nodes.new("ShaderNodeMath")
tree.links.new(a.outputs[0], b.inputs[0])
data = json.loads(json.dumps(serialize_node_tree(tree)))
target = bpy.data.node_groups.new("Copy", "ShaderNodeTree")
deserialize_node_tree(target, data, {})
assert len(target.nodes) == 2 and len(target.links) == 1
assert target.links[0].from_socket.default_value == 0.75
print("STUDIO_OK", len(target.nodes), len(target.links))
