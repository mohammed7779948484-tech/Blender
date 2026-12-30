"""Launch only a Studio probe in the disposable interpreter created by runtime.py."""

import os
import runpy
import sys

sys.dont_write_bytecode = True
if not __debug__:
    raise RuntimeError("Probe assertions require an unoptimized interpreter")
if path := os.environ.get("STUDIO_DEPENDENCIES"):
    if "bpy" in sys.modules:
        sys.path.append(path)
    else:
        sys.path.insert(0, path)
version = []
if "bpy" in sys.modules:
    import bpy

    version = ["Blender", bpy.app.version_string]
print("STUDIO_HOST", *version, "Python", sys.version.split()[0], flush=True)
runpy.run_path(os.environ["STUDIO_PROBE"], run_name="__main__")
