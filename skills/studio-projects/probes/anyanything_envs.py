import os
import sys
from pathlib import Path

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))

import types
import numpy as np

# Import only the standalone geometry modules, not the fast-marching solver.
primitives = types.ModuleType("primitives")
primitives.__path__ = [str(source / "envgen/primitives")]
sys.modules["primitives"] = primitives
from primitives.patch import catalogue, sample

specs = catalogue(seed=73)
spec = next(s for s in specs if s.family == "wall_slot")
points, regions = sample(spec)
assert len(points) == len(regions) > 0 and np.isfinite(points).all()
assert np.array_equal(points, sample(spec)[0])
print("STUDIO_OK", len(specs), points.shape)
