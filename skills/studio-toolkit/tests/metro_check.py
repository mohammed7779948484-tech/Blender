"""Run in Blender on the saved metro demo. Checks motion and framing over all frames."""

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

s = bpy.context.scene
train = s.objects["Orbit"]
wheels = [w for w in train.children if "rolling_radius" in w]
assert len(wheels) == 8 and s.camera and s.frame_end == 72
track = []
camera = []
for f in range(1, 73):
    s.frame_set(f)
    track.append(train.location.y)
    camera.append(s.camera.matrix_world.translation.copy())
    for w in wheels:
        assert (
            abs(w.rotation_euler.x * w["rolling_radius"] + train.location.y - 3) < 1e-4
        )
        assert abs(w.matrix_world.translation.z - w["rolling_radius"] - 0.17) < 0.0001
    for x, z in [(0, 2.1), (0, 3.8), (0.8, 1.35), (-0.8, 1.35)]:
        screen = world_to_camera_view(s, s.camera, Vector((x, train.location.y, z)))
        assert screen.z > 0 and 0.02 < screen.x < 0.98 and 0.02 < screen.y < 0.98, (
            f,
            screen,
        )
assert abs(track[0] - 3) < 1e-5 and abs(track[-1]) < 1e-5
assert all(a > b for a, b in zip(track, track[1:]))
assert (camera[0] - camera[-1]).length > 2
print(
    "PASS",
    len(s.objects),
    "objects, 72 frames, wheel roll, stopping distance and cab projections",
)
