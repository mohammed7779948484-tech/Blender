import os
import sys
from pathlib import Path

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))
import bpy

bpy.ops.wm.open_mainfile(filepath=str(source / "data-orbs.blend"), use_scripts=False)
objects = [
    o for o in bpy.context.scene.objects if any(m.type == "NODES" for m in o.modifiers)
]
assert len(objects) >= 2
print("STUDIO_OK", [o.name for o in objects], len(bpy.data.node_groups))
