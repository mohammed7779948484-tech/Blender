import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(root / "src"))
import databpy as db
import numpy as np
import bpy

points = np.arange(60, dtype=np.float32).reshape(-1, 3)
obj = db.create_bob(points, name="StudioPoints")
obj.store_named_attribute(np.arange(20, dtype=np.int32), "part_id")
obj.position[:, 2] += 0.5
mesh = bpy.data.objects["StudioPoints"].data
assert [v.value for v in mesh.attributes["part_id"].data] == list(range(20))
assert mesh.vertices[-1].co.z == 59.5
print("STUDIO_OK", len(mesh.vertices), mesh.vertices[-1].co.z)
