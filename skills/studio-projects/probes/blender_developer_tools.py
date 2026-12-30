import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
import bpy
import runpy

module = runpy.run_path(str(root / "snippets/convex_hull_collider.py"))
hull = module["convex_hull_collider"](bpy.context.active_object)
assert len(hull.data.vertices) == 8
assert sorted(round(d, 3) for d in hull.dimensions) == [2, 2, 2]
print("STUDIO_OK", hull.name)
