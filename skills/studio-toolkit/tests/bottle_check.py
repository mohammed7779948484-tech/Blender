"""Run in Blender on the saved bottle demo. Checks framing, sweep and label isolation."""

import bpy
from bpy_extras.object_utils import world_to_camera_view

s = bpy.context.scene
label = s.objects["Flacon label"]
strip = s.objects["Sweep strip"]
product = [o for o in bpy.data.collections["Product"].objects if o.type == "MESH"]
gloss = strip.light_linking.receiver_collection
assert s.frame_end == 144 and len(product) == 7
assert "Flacon glass" in gloss.objects and label.name not in gloss.objects
xs = []
for f in range(1, 145):
    s.frame_set(f)
    xs.append(strip.matrix_world.translation.x)
    for ob in product:
        for v in ob.data.vertices.values()[:: max(1, len(ob.data.vertices) // 60)]:
            p = world_to_camera_view(s, s.camera, ob.matrix_world @ v.co)
            assert p.z > 0 and 0.03 < p.x < 0.97 and 0.03 < p.y < 0.97, (f, ob.name, p)
assert all(a < b for a, b in zip(xs, xs[1:])) and xs[0] < -0.3 and xs[-1] > 0.3
for ob in product:
    if ob.name.startswith("Flacon ") and ob is not label:
        edges = {}
        for poly in ob.data.polygons:
            for key in poly.edge_keys:
                edges[key] = edges.get(key, 0) + 1
        assert set(edges.values()) == {2}, ob.name + " is open"
print("PASS bottle,", len(product), "meshes inside frame for 144 frames, label isolated")
