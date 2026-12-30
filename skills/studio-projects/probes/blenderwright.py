from pathlib import Path
import os
import sys

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True

import bpy

sys.path.insert(0, str(source))
from addon.handlers.objects import handle_create_object, handle_get_object_info

name = "StudioTest"
handle_create_object(
    dict(type="CUBE", name=name, location=[2, 0, 3], scale=[2, 3, 0.5])
)
info = handle_get_object_info(dict(name=name))
assert tuple(info["dimensions"]) == (4, 6, 1)
assert tuple(bpy.data.objects[name].scale) == (1, 1, 1)
print("STUDIO_OK", info["dimensions"])
