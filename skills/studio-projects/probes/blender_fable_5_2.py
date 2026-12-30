import os
import sys
from pathlib import Path

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))

import runpy
import tempfile

with tempfile.TemporaryDirectory() as work:
    sys.argv = ["export_glb.py", "--", work, "sample", "128"]
    runpy.run_path(str(source / "tools/export_glb.py"), run_name="__main__")
    glb = Path(work) / "sample.glb"
    assert glb.read_bytes()[:4] == b"glTF"
    assert (Path(work) / "sample.json").exists()
    print("STUDIO_OK", glb.stat().st_size)
