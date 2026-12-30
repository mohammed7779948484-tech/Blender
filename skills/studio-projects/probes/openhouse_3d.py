import os
import sys
from pathlib import Path

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))

from archviz.mesh import MB

builder = MB()
builder.wall("X", 0, 4, 0, 0.2, 0, 3, holes=[(1, 2, 0, 2)])
obj = builder.build("Wall", [])
assert len(obj.data.polygons) == 18
assert not obj.ray_cast((1.5, -1, 1), (0, 1, 0))[0]
assert obj.ray_cast((1.5, -1, 2.5), (0, 1, 0))[0]
print("STUDIO_OK", len(obj.data.polygons))
