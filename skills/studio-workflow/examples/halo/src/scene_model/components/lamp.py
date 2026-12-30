"""Dimensions in metres. Build all fixtures around the same hoop centre."""

import math
import bpy
from studio_tools.geometry import cylinder
from studio_tools.shading import material


def build(spec, component):
    params = next(
        e["parameters"] for e in spec["elements"] if e["id"] == component["id"]
    )
    r, g = params["ring_radius"], params["globe_radius"]
    gold = material("Polished brass", (0.82, 0.48, 0.17), 0.21, 0.94)
    jade = material("Jade enamel", (0.018, 0.108, 0.077), 0.24, 0.18)
    opal = material("Opal glass", (1, 0.72, 0.4), 0.35, 0, 2.7)

    def lathe(name, radius, lo, hi, mat, bevel=0.001):
        ob = cylinder(name, (0, 0, (hi + lo) / 2), radius, hi - lo, mat, "Lamp")
        edge = ob.modifiers.new("Turned edge", "BEVEL")
        edge.width = bevel
        edge.segments = 4
        edge.limit_method = "ANGLE"
        edge.harden_normals = True

    lathe("Sole", 0.083, 0, 0.006, gold)
    lathe("Jade", 0.09, 0.006, 0.043, jade, 0.005)
    lathe("Reveal", 0.084, 0.043, 0.045, gold)
    lathe("Step", 0.074, 0.045, 0.054, jade, 0.003)
    lathe("Pivot", 0.019, 0.054, 0.074, gold)
    z = 0.073 + r
    lathe("Stem", 0.005, z + g + 0.008, z + r, gold)
    lathe("Socket", 0.018, z + g - 0.002, z + g + 0.01, gold)
    bpy.ops.mesh.primitive_torus_add(
        major_segments=144,
        minor_segments=24,
        major_radius=r,
        minor_radius=0.008,
        rotation=(math.pi / 2, 0, 0),
        location=(0, 0, z),
    )

    def finish(name, mat):
        ob = bpy.context.object
        ob.name = name
        ob.data.materials.append(mat)
        for f in ob.data.polygons:
            f.use_smooth = True

    finish("Halo", gold)
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=80, ring_count=48, radius=g, location=(0, 0, z)
    )
    finish("Opal", opal)
