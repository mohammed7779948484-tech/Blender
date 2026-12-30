import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
import bpy

sys.path.insert(0, str(root / "skills/blender-image-to-3d/scripts"))
from validate import parse, mesh_checks

args = parse(["--blend", "fixture.blend"])
obj = bpy.context.active_object
obj.scale.x = -1
report = []
count = mesh_checks(obj, args, bpy.context.evaluated_depsgraph_get(), report)
assert count == 12 and "negative scale" in report[0]["fail"]
print("STUDIO_OK", count, report[0]["fail"])
