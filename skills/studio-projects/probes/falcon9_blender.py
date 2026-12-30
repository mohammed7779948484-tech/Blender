import os
import sys
from pathlib import Path

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))
import bpy

bpy.ops.wm.open_mainfile(
    filepath=str(source / "falcon9_block5.blend"), use_scripts=False
)
rig = bpy.data.objects["F9_Rig"]
assert "leg_deploy" in rig and "gridfin_deploy" in rig
count = sum(len(o.animation_data.drivers) for o in bpy.data.objects if o.animation_data)
assert count > 0


def deploy(t):
    rig["leg_deploy"] = t
    rig["gridfin_deploy"] = t
    rig.update_tag()
    bpy.context.view_layer.update()
    return {o.name: o.matrix_world.copy() for o in bpy.data.objects}


stowed, extended = deploy(0.0), deploy(1.0)
moved = sum(stowed[name] != extended[name] for name in stowed)
assert moved >= 8
print("STUDIO_OK", len(bpy.data.objects), count, moved)
