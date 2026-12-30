from pathlib import Path
import os
import sys

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True

import bpy

import importlib.util

spec = importlib.util.spec_from_file_location("wiggle_2", source / "wiggle_2.py")
addon = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = addon
spec.loader.exec_module(addon)
addon.register()

bpy.ops.object.armature_add(location=(0, 0, 0))
arm = bpy.context.object
bone = arm.pose.bones[0]
scene = bpy.context.scene
bpy.ops.object.mode_set(mode="POSE")
scene.wiggle_enable = True
bone.wiggle_tail = True
addon.build_list()

arm.location.x = 0
arm.keyframe_insert(data_path="location", frame=1)
arm.location.x = 1
arm.keyframe_insert(data_path="location", frame=4)
samples = []
for i in range(1, 13):
    scene.frame_set(i)
    bpy.context.view_layer.update()
    samples.append(round(bone.matrix[0][1], 6))
assert len(set(samples)) > 2, samples
print("STUDIO_OK", samples)
