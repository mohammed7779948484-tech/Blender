from pathlib import Path
import os
import sys

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True

import numpy as np
import tempfile

with tempfile.TemporaryDirectory() as cache:
    os.environ["NUMBA_CACHE_DIR"] = cache
    sys.path.insert(0, str(source / "genesis" / "utils"))
    import contour

    field = np.zeros((6, 6, 6), dtype=np.float32)
    field[2:4, 2:4, 2:4] = 1
    cells, config = contour.find_active_cells(field, 0.5, True)
    assert len(cells) == len(config) == 26
    print("STUDIO_OK", len(cells))
