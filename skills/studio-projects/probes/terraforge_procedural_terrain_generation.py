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


import zipfile
import tempfile

with tempfile.TemporaryDirectory() as work:
    with zipfile.ZipFile(source / "Terra_Forge.zip") as archive:
        archive.extract("Terra_Forge/__init__.py", work)
        archive.extract("Terra_Forge/__manifest__.py", work)
    addon("Terra_Forge", Path(work) / "Terra_Forge")
    assert bpy.ops.mesh.add_terrain() == {"FINISHED"}
    assert any(obj.modifiers for obj in bpy.context.scene.objects if obj.type == "MESH")
    print("STUDIO_OK", len(bpy.data.node_groups))
