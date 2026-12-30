import os
import sys
from pathlib import Path

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))
import bpy

import importlib.util


def addon(name, root=source):
    spec = importlib.util.spec_from_file_location(name, root / "__init__.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    module.register()
    return module


import tempfile

extension = addon("meridian")
from meridian.operators.scene_builder import generate_godot_scene
from calibration import calibrate_light_energy

assert calibrate_light_energy("SUN", 5.0) == 5.0
assert calibrate_light_energy("POINT", 100.0) == 1.0
with tempfile.TemporaryDirectory() as work:
    props = bpy.context.scene.MX_SceneProperties
    props.mx_godot_project_path = work
    env = {"type": "color", "background_color": (0.25, 0.5, 0.75, 1)}
    scene = generate_godot_scene([], [], [], "Test", env, props, has_model=False)
    assert "[gd_scene" in scene and "WorldEnvironment" in scene
extension.unregister()
print("STUDIO_OK", len(scene))
