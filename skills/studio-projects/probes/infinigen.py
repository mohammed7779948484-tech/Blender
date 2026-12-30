import os
import sys
from pathlib import Path

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))

sys.path.insert(0, str(source / "src"))
import runpy

tools = runpy.run_path(
    str(source / "src/infinigen/core/util/math.py"), run_name="studio_infinigen_math"
)
BBox = tools["BBox"]
FixedSeed = tools["FixedSeed"]
import numpy as np

box = BBox(np.zeros(3), np.array([4.0, 3.0, 2.0]))
with FixedSeed(73):
    point = box.uniform()
with FixedSeed(73):
    other = box.uniform()
assert np.array_equal(point, other) and point in box
assert box.measure() == 24
leaf = runpy.run_path(
    str(source / "src/infinigen/perf/assets/objects/monocot/leaf_grid.py")
)
vertices, (quads, triangles), boundary = leaf["leaf_sheet"](
    [0.0, 0.06, 0.14, 0.20], [0.0, 0.03, 0.02, 0.0], weld=0.001
)
assert len(vertices) > 10 and np.isfinite(vertices).all() and boundary.any()
assert len(quads) + len(triangles) > 0
for faces in (quads, triangles):
    assert np.all((faces >= 0) & (faces < len(vertices)))
print("STUDIO_OK", box.measure(), len(vertices), len(quads), len(triangles))
