import os
import sys
from pathlib import Path

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))
import bpy

import runpy

bpy.ops.wm.open_mainfile(
    filepath=str(source / "assets/01-character-blue.blend"), use_scripts=False
)
mod = runpy.run_path(str(source / "blender-smart-bones.py"))
mod["register"]()
rig = max(
    (o for o in bpy.context.scene.objects if o.type == "ARMATURE"),
    key=lambda o: len(o.pose.bones),
)
bpy.context.view_layer.objects.active = rig
settings = bpy.context.scene.smart_bone_tool
settings.armature_name = rig.name
settings.control_name = rig.pose.bones[0].name
settings.action_name = "character_animation"


def count():
    return sum(len(b.constraints) for b in rig.pose.bones)


original = count()
assert bpy.ops.myops.add_smart_bone() == {"FINISHED"}
added = count() - original
assert added > 0
assert bpy.ops.myops.delete_smart_bone() == {"FINISHED"}
assert count() == original
mod["unregister"]()
print("STUDIO_OK", original, added, count())
