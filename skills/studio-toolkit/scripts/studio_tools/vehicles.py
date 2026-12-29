import math, bpy
from .geometry import attach, mesh, box, cylinder, label
from .shading import material


def coach(name="Orbit", location=(0, 0, 0), length=15):
    """Cross sections approximate a continuous rail-car shell. The cab faces -Y."""
    if length < 8:
        raise ValueError("Coach too short")
    group = "Rolling stock"
    root = attach(name, None, location, group)
    pearl = material("Porcelain", (0.83, 0.82, 0.7), 0.26, 0.45)
    orange = material("Vermilion", (0.91, 0.102, 0.018), 0.24, 0.48)
    dark = material("Rubber", (0.009, 0.013, 0.018), 0.46)
    glass = material("Cab glass", (0.016, 0.052, 0.068), 0.125, 0.66)
    glow = material("Running lights", (1, 0.9, 0.54), 0.22, 0, 6)
    alloy = material("Alloy", (0.3, 0.35, 0.37), 0.25, 0.8)

    def block(n, p, s, m, r=0.02):
        return box(n, p, s, m, group, r, root)

    def shell(n, profiles, m):
        pts = []
        faces = []
        steps = 10
        for y, w, bot, top, r in profiles:
            for i, (x, z) in enumerate(
                [
                    (w - r, top - r),
                    (-w + r, top - r),
                    (-w + r, bot + r),
                    (w - r, bot + r),
                ]
            ):
                for j in range(steps):
                    a = (i + j / (steps - 1)) * math.pi / 2
                    px = x + r * math.cos(a)
                    pz = z + r * math.sin(a)
                    if n == "Cab shell" and i >= 2:
                        px *= 0.94
                    pts.append((px, y, pz))
        ring = steps * 4
        for i in range(len(profiles) - 1):
            for j in range(ring):
                a = i * ring + j
                b = i * ring + (j + 1) % ring
                faces.append((a, b, b + ring, a + ring))
        for base in (0, len(pts) - ring):
            center = len(pts)
            pts.append(
                tuple(
                    sum(v[k] for v in pts[base : base + ring]) / ring for k in range(3)
                )
            )
            faces.extend((center, base + j, base + (j + 1) % ring) for j in range(ring))
        ob = mesh(n, pts, faces, m, group, root, True)
        for poly in ob.data.polygons:
            if len(poly.vertices) == 3:
                poly.use_smooth = False
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(island_margin=0.02)
        bpy.ops.object.mode_set(mode="OBJECT")
        return ob

    shell(
        "Cab shell",
        [
            (0.005, 1.005, 1.23, 2.7, 0.32),
            (0.045, 1.117, 1.16, 2.94, 0.34),
            (0.15, 1.248, 1.11, 3.21, 0.38),
            (0.4, 1.376, 1.05, 3.71, 0.42),
            (0.72, 1.457, 1.02, 3.98, 0.49),
            (1, 1.49, 1, 4.05, 0.55),
            (length, 1.49, 1, 4.05, 0.55),
        ],
        pearl,
    )
    shell(
        "Wraparound glass",
        [
            (-0.045, 1.05, 1.84, 2.87, 0.22),
            (-0.012, 1.16, 1.835, 3.07, 0.23),
            (0.088, 1.30, 1.83, 3.34, 0.265),
            (0.34, 1.432, 1.83, 3.78, 0.27),
            (0.68, 1.503, 1.83, 3.92, 0.26),
            (1, 1.519, 1.83, 3.93, 0.26),
            (1.53, 1.519, 1.83, 3.9, 0.26),
        ],
        glass,
    )
    shell(
        "Apron",
        [
            (-0.082, 1.01, 1.06, 1.535, 0.18),
            (-0.02, 1.21, 0.89, 1.578, 0.21),
            (0.17, 1.375, 0.74, 1.582, 0.215),
            (0.58, 1.51, 0.72, 1.582, 0.21),
            (1, 1.523, 0.72, 1.582, 0.21),
            (length + 0.02, 1.523, 0.72, 1.582, 0.21),
        ],
        orange,
    )
    block("Underframe", (0, length / 2, 0.67), (2.48, length - 0.6, 0.54), dark, 0.18)
    block("Display", (0, -0.061, 2.62), (1.56, 0.04, 0.27), dark)
    label("04    ORBIT", (0, -0.087, 2.617), 0.185, glow, root, group)
    block("Intake", (0, -0.102, 1.1), (1.16, 0.065, 0.185), dark, 0.032)
    for z in [1.046, 1.1, 1.154]:
        block("Grille", (0, -0.143, z), (1.04, 0.02, 0.01), alloy)
    for side in [-1, 1]:
        block(
            "Lens bezel",
            (side * 0.792, -0.075, 1.42),
            (0.47, 0.116, 0.185),
            dark,
            0.055,
        )
        block(
            "Headlight", (side * 0.792, -0.142, 1.42), (0.37, 0.036, 0.075), glow, 0.017
        )
        block(
            "Skirt",
            (side * 1.523, length / 2 + 0.5, 1.05),
            (0.023, length - 1, 0.088),
            pearl,
        )
        block(
            "Lintel",
            (side * 1.497, length / 2 + 0.8, 3.45),
            (0.034, length - 1.6, 0.062),
            orange,
        )
        label(
            "ORBIT   /   04",
            (side * 1.51, 4.13, 1.706),
            0.126,
            dark,
            root,
            group,
            side=True,
        )
        for i in range(int((length - 1.6) / 1.62)):
            y = 2.46 + i * 1.62
            if i % 4 == 0:
                block(
                    "Door surround", (side * 1.526, y, 2.132), (0.04, 1.53, 2.58), dark
                )
                for d in (-1, 1):
                    block(
                        "Door",
                        (side * 1.555, y + 0.36 * d, 2.132),
                        (0.037, 0.694, 2.5),
                        orange,
                    )
                    block(
                        "Door light",
                        (side * 1.579, y + 0.36 * d, 2.66),
                        (0.04, 0.49, 1.08),
                        glass,
                    )
            else:
                block("Gasket", (side * 1.508, y, 2.659), (0.055, 1.56, 1.39), dark)
                block("Side glass", (side * 1.537, y, 2.66), (0.03, 1.45, 1.28), glass)
        for y in [1.8, 3.5, length - 3.5, length - 1.8]:
            wheel = attach("Axle", None, (side * 0.76, y, 0.55), group, root)
            wheel["rolling_radius"] = 0.38
            cylinder("Tyre", (0, 0, 0), 0.38, 0.22, alloy, group, wheel, "X")
            block("Truck", (side * 1.14, y, 0.57), (0.14, 0.9, 0.32), dark)
    block(
        "Wiper", (0.25, -0.063, 2.07), (0.84, 0.018, 0.022), dark, 0.007
    ).rotation_euler.y = -0.19
    block(
        "Blade", (0.53, -0.075, 2.145), (0.027, 0.019, 0.55), dark, 0.007
    ).rotation_euler.y = 0.39
    return root


def travel(name="Orbit", distance=-3, frames=72):
    ob = bpy.context.scene.objects[name]
    start = ob.location.y
    if frames < 2 or frames > 5000:
        raise ValueError("Frames 2..5000")
    wheels = [w for w in ob.children if "rolling_radius" in w]
    for f in range(1, frames + 1):
        t = (f - 1) / (frames - 1)
        dy = distance * t * (2 - t)
        ob.location.y = start + dy
        ob.keyframe_insert(data_path="location", index=1, frame=f)
        for w in wheels:
            w.rotation_euler.x = -dy / w["rolling_radius"]
            w.keyframe_insert(data_path="rotation_euler", index=0, frame=f)
    bpy.context.scene.frame_set(1)
    return ob
