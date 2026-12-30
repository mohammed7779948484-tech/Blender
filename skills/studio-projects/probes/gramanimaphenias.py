import os
import sys
from pathlib import Path

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))
import bpy

import runpy
import tempfile

with tempfile.TemporaryDirectory() as work:
    path = str(Path(work) / "vertical.blend")
    sys.argv = ["setup_scene.py", "--", path]
    runpy.run_path(str(source / "scripts/setup_scene.py"), run_name="__main__")
    bpy.ops.wm.open_mainfile(filepath=path, use_scripts=False)
    scene = bpy.context.scene
    r = scene.render
    assert scene.camera and (
        scene.frame_end,
        r.fps,
        r.resolution_x,
        r.resolution_y,
    ) == (96, 24, 1080, 1920)
    print("STUDIO_OK", r.engine, len(scene.objects))
