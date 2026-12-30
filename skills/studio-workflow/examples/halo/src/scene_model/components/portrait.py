import math
import bpy
from studio_tools import area, camera
from studio_tools.geometry import mesh
from studio_tools.shading import material


def build(spec, component):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.world = bpy.data.worlds.new("Night")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes.get("Background").inputs["Color"].default_value = (
        0.08,
        0.13,
        0.17,
        1,
    )
    # Fold a single closed profile into a tabletop with a seamless cove.
    profile = [(-0.35, 0), (0.19, 0)]
    for i in range(1, 33):
        a = math.pi * i / 64
        profile.append((0.19 + 0.26 * math.sin(a), 0.26 * (1 - math.cos(a))))
    profile.extend([(0.45, 0.72), (0.46, 0.72), (0.46, -0.01), (-0.35, -0.01)])
    n = len(profile)
    verts = [(x, y, z) for x in (-0.78, 0.78) for y, z in profile]
    faces = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    faces.extend([tuple(range(n)), tuple(range(n, 2 * n))])
    cove = mesh(
        "Cove", verts, faces, material("Ink", (0.012, 0.029, 0.036), 0.68), "Stage"
    )
    for face in cove.data.polygons[:34]:
        face.use_smooth = True
    scene.render.resolution_x = 1500
    scene.render.resolution_y = 1000
    scene.render.resolution_percentage = 100
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    target = (0, 0, 0.18)
    camera((0.47, -1.23, 0.54), target, 67, name="Portrait")
    area("Key", (-0.42, -0.35, 0.6), target, 10, 0.38)
    area("Rim", (0.22, 0.26, 0.48), target, 12, 0.25, (0.62, 0.83, 1))
    area("Strip", (0.38, -0.32, 0.19), target, 3, 0.16)
