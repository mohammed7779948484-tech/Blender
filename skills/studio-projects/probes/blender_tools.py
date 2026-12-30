import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
import bpy

sys.path.insert(0, str(root / "addons"))
from bt_mesh_stats import _stats

obj = bpy.context.active_object
obj.modifiers.new("Tile", "ARRAY").count = 3
assert _stats(obj, False)["tris"] == 12
assert _stats(obj)["tris"] == 36
print("STUDIO_OK", _stats(obj)["tris"])
