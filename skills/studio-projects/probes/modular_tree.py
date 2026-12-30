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


import hashlib
import io
import tempfile
import zipfile

release = Path(os.environ["STUDIO_MTREE_ZIP"]).read_bytes()
digests = {
    "linux": "698cf57c2fc9e695d241aea7d232493f48027b5930538e6062a6e9e320c9044a",
    "win32": "2de83eeeaafccf1818e665a61c1975bdc9e16a59cc1f78b0bfdb94c8b0241103",
}
if hashlib.sha256(release).hexdigest() != digests.get(sys.platform):
    raise ValueError(
        "Expected the official Modular Tree 5.6.0 x64 package for this platform"
    )
with zipfile.ZipFile(io.BytesIO(release)) as archive:
    wheels = [f for f in archive.namelist() if f.endswith(".whl") and "-cp313-" in f]
    if sys.version_info[:2] != (3, 13) or len(wheels) != 1:
        raise RuntimeError("Use Blender 5.2 with Python 3.13")
    modules = tempfile.mkdtemp()
    with zipfile.ZipFile(io.BytesIO(archive.read(wheels[0]))) as wheel:
        wheel.extractall(modules)
    sys.path.insert(0, modules)
addon("modular_tree")
assert bpy.ops.mtree.quick_generate(preset="OAK", add_leaves=True, seed=7249) == {
    "FINISHED"
}
counts = [
    len(obj.data.vertices) for obj in bpy.context.scene.objects if obj.type == "MESH"
]
assert max(counts) > 1000
print("STUDIO_OK", counts)
