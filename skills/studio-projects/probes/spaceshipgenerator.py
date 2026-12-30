import os
import sys
from pathlib import Path

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))

import bmesh
from spaceship_generator import ribbed_extrude_face

bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1)
bm.normal_update()
face = max(bm.faces, key=lambda face: face.normal.x)
ribbed_extrude_face(bm, face, 2.0, num_ribs=4)
assert len(bm.faces) > 6 and max(v.co.x for v in bm.verts) > 2
print("STUDIO_OK", len(bm.verts), len(bm.faces))
bm.free()
