import os
import sys
from pathlib import Path

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))

import runpy

suite = runpy.run_path(str(source / "hardsurface/tests/test_hs_ops.py"))
checks = [fn for name, fn in suite.items() if name.startswith("test_")]
assert len(checks) == 8
for test in checks:
    test()
print("STUDIO_OK", len(checks))
