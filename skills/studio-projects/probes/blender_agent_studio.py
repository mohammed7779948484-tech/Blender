import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
import bpy

base = root / "plugins/blender-agent-studio/skills/blender-asset-validation/scripts"
sys.path.insert(0, str(base))
from diagnose_topology import inspect_mesh

obj = bpy.context.active_object
obj.data.vertices[0].co = obj.data.vertices[1].co
obj.data.update()
findings = []
report = inspect_mesh(obj, bpy.context.evaluated_depsgraph_get(), findings, 3)
assert report["zero_length_edges"] == 1 and findings
print("STUDIO_OK", report)
