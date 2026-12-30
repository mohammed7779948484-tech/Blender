import os
import sys
from pathlib import Path

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))
import bpy

import npr_shader
from npr_shader import presets

npr_shader.register()
cfg = bpy.context.scene.npr_settings
presets.ensure_default_groups(cfg)
assert bpy.ops.npr.apply() == {"FINISHED"}
assert bpy.ops.npr.outline_apply() == {"FINISHED"}
outlines = [
    obj
    for obj in bpy.context.scene.objects
    if any(m.type == "SOLIDIFY" for m in obj.modifiers)
]
assert outlines and len(bpy.data.node_groups) >= 18
print("STUDIO_OK", len(outlines), len(bpy.data.node_groups))
