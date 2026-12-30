from pathlib import Path
import os
import sys

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True

import bpy

import yaml

sys.path.insert(0, str(source / "blender"))
from core.context import JobContext
from jobs.build_scene import build_scene

config = yaml.safe_load((source / "config/workflow.yaml").read_text(encoding="utf-8"))
config["paths"]["output_dir"] = str(Path.cwd())
build_scene(JobContext(config))
objects = list(Path("objects").glob("*.glb"))
assert objects and bpy.context.scene.camera is not None
target = Path.cwd() / "vegetation.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(target))
assert target.stat().st_size > 10000
print("STUDIO_OK", len(objects), target.stat().st_size)
