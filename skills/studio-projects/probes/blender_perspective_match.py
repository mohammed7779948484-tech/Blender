import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(root))
import numpy as np
from core import focal_from_vanishing_pair, hfov_from_focal

left = np.array((-400, 450, 1))
right = np.array((2000, 450, 1))
f = focal_from_vanishing_pair(left, right, 800, 450)
assert abs(f - 1200) < 0.001
assert abs(hfov_from_focal(f, 1600) - 67.380135) < 0.001
assert focal_from_vanishing_pair(left, left, 800, 450) is None
print("STUDIO_OK", f, hfov_from_focal(f, 1600))
