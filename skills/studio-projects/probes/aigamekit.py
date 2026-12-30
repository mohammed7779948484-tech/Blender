import os
import sys
from pathlib import Path

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))
import bpy

sys.path.insert(0, str(source / "Animator3D/src"))
from animator3d import bpy_ops

bpy.ops.object.armature_add(enter_editmode=True)
rig = bpy.context.object
bones = rig.data.edit_bones
root = bones[0]
root.name = "Hips"
for i, name in enumerate(("Spine", "Chest", "Neck", "Head")):
    child = bones.new(name)
    child.parent = root
    child.head = root.tail
    child.tail = (0, 0, i + 2)
    root = child
bpy.ops.object.mode_set(mode="OBJECT")
bpy_ops.breathe_idle_keyframes(rig.name, frame_end=48, action_name="Breath")
action = bpy.data.actions["Breath"]
count = sum(
    len(c.keyframe_points)
    for layer in action.layers
    for strip in layer.strips
    for bag in strip.channelbags
    for c in bag.fcurves
)
assert count and list(action.frame_range) == [1, 48]
import tempfile

with tempfile.TemporaryDirectory() as work:
    glb = Path(work) / "idle.glb"
    bpy_ops.export_glb(glb)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    assert bpy.ops.import_scene.gltf(filepath=str(glb)) == {"FINISHED"}
    assert any("Breath" in a.name for a in bpy.data.actions)
    print("STUDIO_OK", count, glb.stat().st_size, list(bpy.data.actions.keys()))
