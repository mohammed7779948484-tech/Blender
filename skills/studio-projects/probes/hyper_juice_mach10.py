import os
import sys
from pathlib import Path

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))

from generate_speed_animation import create_extruded_polygon_mesh
import bmesh

mesh = create_extruded_polygon_mesh("Ring", 1, 2, 1, 8, 0.1)
bm = bmesh.new()
bm.from_mesh(mesh)
assert len(bm.faces) == 32 and all(e.is_manifold for e in bm.edges)
print("STUDIO_OK", len(bm.verts), len(bm.faces))
bm.free()
