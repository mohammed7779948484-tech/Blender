import os
import sys
from pathlib import Path

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))
import bpy

from camera_setup import CameraSetup
import tempfile

shots = [
    {"name": "Wide", "subject": "Cube", "start_second": 0, "end_second": 1},
    {
        "name": "Detail",
        "subject": "Cube",
        "start_second": 1,
        "end_second": 2,
        "shot_type": "CU",
    },
]
# Use only the fixed local fixture. No LLM client or external screenplay.
planner = CameraSetup.__new__(CameraSetup)
with tempfile.TemporaryDirectory() as work:
    output = Path(work) / "shots.blend"
    script = planner._generate_blender_camera_script(
        {"camera_shots": shots}, {"scene": {"duration_seconds": 2}}, "shots.blend"
    )
    previous = Path.cwd()
    try:
        os.chdir(work)
        exec(compile(script, "local_shots.py", "exec"), {})
    finally:
        os.chdir(previous)
    assert output.exists()
    cuts = [(m.frame, m.camera.name) for m in bpy.context.scene.timeline_markers]
    assert sorted(x[0] for x in cuts) == [1, 25]
    print("STUDIO_OK", cuts)
