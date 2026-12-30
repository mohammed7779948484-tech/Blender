from pathlib import Path
import os
import sys

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True

import bpy

assert (source / "skills/blender-simulation/SKILL.md").is_file()
scene = bpy.context.scene
cube = bpy.context.object
cube.location.z = 4
bpy.ops.rigidbody.object_add()
cube.rigid_body.mass = 1.5
bpy.ops.mesh.primitive_plane_add(size=10)
bpy.ops.rigidbody.object_add()
bpy.context.object.rigid_body.type = "PASSIVE"
bpy.context.object.rigid_body.collision_shape = "MESH"
for i in range(1, 60):
    scene.frame_set(i)
z = cube.matrix_world.translation.z
assert 0.9 < z < 1.1
print("STUDIO_OK", z)
