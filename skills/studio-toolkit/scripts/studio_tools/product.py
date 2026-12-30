"""Small-product set: glass, liquid, a wrapped label, stone and a moving reflection."""

import math
import bpy
from mathutils import Vector
from .geometry import attach, collection, mesh
from .shading import material
from .cinematography import point


def rounded(points, radius, steps=5):
    """Round the inner corners of an (r, z) profile so that edges catch light."""
    out = [points[0]]
    for before, corner, after in zip(points, points[1:], points[2:]):
        a, b, c = map(Vector, (before, corner, after))
        cut = min(radius, (a - b).length * 0.45, (c - b).length * 0.45)
        start, end = b + (a - b).normalized() * cut, b + (c - b).normalized() * cut
        for i in range(steps + 1):
            t = i / steps
            out.append(tuple((1 - t) ** 2 * start + 2 * t * (1 - t) * b + t * t * end))
    return [*out, points[-1]]


def lathe(name, profile, mat, parent=None, group="Product", segments=128):
    """Revolve (r, z) points into a closed solid. The ends must lie on the axis."""
    if profile[0][0] or profile[-1][0]:
        raise ValueError("Start and end the profile at radius 0")
    rings = profile[1:-1]
    verts = [(0, 0, profile[0][1])]
    for r, z in rings:
        for i in range(segments):
            a = math.tau * i / segments
            verts.append((r * math.cos(a), r * math.sin(a), z))
    verts.append((0, 0, profile[-1][1]))
    last = len(verts) - 1
    faces = []
    for i in range(segments):
        j = (i + 1) % segments
        faces.append((0, 1 + j, 1 + i))
        for k in range(len(rings) - 1):
            a, b = 1 + k * segments, 1 + (k + 1) * segments
            faces.append((a + i, a + j, b + j, b + i))
        top = 1 + (len(rings) - 1) * segments
        faces.append((top + i, top + j, last))
    return mesh(name, verts, faces, mat, group, parent, soft=True)


def _glass(name, ior, absorb=None, density=0):
    mat = material(name, (1, 1, 1), roughness=0)
    tree = mat.node_tree
    shader = tree.nodes["Principled BSDF"]
    shader.inputs["Transmission Weight"].default_value = 1
    shader.inputs["IOR"].default_value = ior
    if absorb and "Volume Absorption" not in tree.nodes:
        volume = tree.nodes.new("ShaderNodeVolumeAbsorption")
        volume.inputs["Color"].default_value = (*absorb, 1)
        volume.inputs["Density"].default_value = density
        out = next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL")
        tree.links.new(volume.outputs[0], out.inputs["Volume"])
    return mat


def _lettering(text, size, z, radius, mat, parent, spacing=1.15):
    """Wrap flat lettering around the bottle, centered on the -Y side."""
    font = bpy.data.curves.new("Lettering", "FONT")
    font.body, font.size, font.space_character = text, size, spacing
    font.align_x, font.align_y = "CENTER", "CENTER"
    font.resolution_u = 6
    flat = bpy.data.objects.new("Lettering", font)
    bpy.context.scene.collection.objects.link(flat)
    data = bpy.data.meshes.new_from_object(
        flat.evaluated_get(bpy.context.evaluated_depsgraph_get())
    )
    bpy.data.objects.remove(flat)
    bpy.data.curves.remove(font)
    data.materials.clear()
    for v in data.vertices:
        a = v.co.x / radius
        v.co = (radius * math.sin(a), -radius * math.cos(a), z + v.co.y)
    return attach("Label " + text, data, (0, 0, 0), "Product", parent, mat)


def bottle(
    name="Flacon",
    location=(0, 0, 0),
    height=0.1,
    radius=0.03,
    title="VERDANT",
    subtitle="EAU DE PARFUM",
    tint=(0.12, 0.62, 0.3),
    density=75,
    fill=0.95,
):
    """Build a hollow glass bottle with liquid, collar, stopper and a wrapped label.

    `height` and `radius` describe the glass body in meters. `density` controls the
    liquid color per meter, so a larger bottle needs a lower value.
    """
    if not (0.01 < radius < height and 0 < fill <= 1):
        raise ValueError("Check bottle proportions")
    root = attach(name, None, location, "Product")
    wall, base = radius * 0.1, height * 0.09
    neck, shoulder = radius * 0.36, height * 0.9
    outside = [(0, 0), (radius, 0), (radius, shoulder), (neck, height), (neck, height * 1.09)]
    inside = [
        (neck - wall, height * 1.09),
        (neck - wall, height * 0.985),
        (radius - wall, shoulder - wall * 1.4),
        (radius - wall, base),
        (0, base),
    ]
    clear = _glass("Flacon glass", 1.5)
    # One continuous profile gives the wall real thickness on both refracting sides.
    shell = lathe(f"{name} glass", rounded([*outside, *inside], radius * 0.14), clear, root)
    # The liquid enters the wall slightly. A gap would add a false layer of air.
    overlap = radius - wall * 0.9
    level = base + (shoulder - wall * 1.4 - base) * fill
    low = base - wall * 0.1
    liquid = [(0, low), (overlap, low), (overlap, level), (0, level)]
    juice = lathe(
        f"{name} liquid",
        rounded(liquid, radius * 0.08),
        _glass("Flacon liquid", 1.36, tint, density),
        root,
    )
    brass = material("Brushed brass", (0.91, 0.778, 0.423), 0.24, 1)
    collar = neck * 1.32
    z = height * 1.02
    ring = [(0, z), (collar, z), (collar, z + height * 0.09), (0, z + height * 0.09)]
    metal = lathe(f"{name} collar", rounded(ring, height * 0.006), brass, root)
    black = material("Lacquer", (0.012, 0.014, 0.013), 0.16)
    black.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 0.6
    z += height * 0.092
    cap = neck * 1.75
    stopper = [(0, z), (cap, z), (cap, z + height * 0.36), (0, z + height * 0.36)]
    top = lathe(f"{name} stopper", rounded(stopper, height * 0.018, 8), black, root)
    for ob in (shell, juice, metal, top):
        collection("Gloss").objects.link(ob)
    paper = material("Label stock", (0.78, 0.75, 0.67), 0.62)
    ink = material("Label ink", (0.012, 0.045, 0.028), 0.5)
    r, half = radius * 1.004, 0.92
    low, high, steps = height * 0.24, height * 0.62, 48
    verts, faces = [], []
    for i in range(steps + 1):
        a = -half + 2 * half * i / steps
        x, y = r * math.sin(a), -r * math.cos(a)
        verts += [(x, y, low), (x, y, high)]
        if i:
            faces.append((2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1))
    mesh(f"{name} label", verts, faces, paper, "Product", root, soft=True)
    middle = (low + high) / 2
    proud = radius * 1.009
    _lettering(title, height * 0.092, middle + height * 0.045, proud, ink, root)
    _lettering(subtitle, height * 0.034, middle - height * 0.065, proud, ink, root, 1.5)
    return root


def stone(size=3, color=(0.022, 0.024, 0.025), roughness=0.34, scale=70):
    """Lay a honed dark stone surface with mineral variation at z = 0."""
    mat = material("Honed stone", color, roughness)
    tree = mat.node_tree
    if "Mineral" not in tree.nodes:
        shader = tree.nodes["Principled BSDF"]
        coords = tree.nodes.new("ShaderNodeTexCoord")

        def noise(name, frequency, detail):
            node = tree.nodes.new("ShaderNodeTexNoise")
            node.name = name
            node.inputs["Scale"].default_value = frequency
            node.inputs["Detail"].default_value = detail
            tree.links.new(coords.outputs["Object"], node.inputs["Vector"])
            return node

        broad, grain = noise("Mineral", scale, 12), noise("Grain", scale * 30, 4)
        ramp = tree.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.38
        ramp.color_ramp.elements[0].color = (*(c * 0.6 for c in color), 1)
        ramp.color_ramp.elements[1].position = 0.7
        ramp.color_ramp.elements[1].color = (*(c * 1.7 for c in color), 1)
        spread = tree.nodes.new("ShaderNodeMapRange")
        spread.inputs["To Min"].default_value = roughness - 0.06
        spread.inputs["To Max"].default_value = roughness + 0.08
        bump = tree.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.35
        bump.inputs["Distance"].default_value = 0.0006
        for a, b in (
            (broad.outputs[0], ramp.inputs[0]),
            (ramp.outputs[0], shader.inputs["Base Color"]),
            (broad.outputs[0], spread.inputs["Value"]),
            (spread.outputs[0], shader.inputs["Roughness"]),
            (grain.outputs[0], bump.inputs["Height"]),
            (bump.outputs[0], shader.inputs["Normal"]),
        ):
            tree.links.new(a, b)
    h = size / 2
    verts = [(-h, -h, 0), (h, -h, 0), (h, h, 0), (-h, h, 0)]
    ob = mesh("Stone", verts, [(0, 1, 2, 3)], mat, "Set")
    wall = material("Backdrop", (0.03, 0.042, 0.038), 0.9)
    y, half, top = size * 0.4, size, size * 0.8
    verts = [(-half, y, -0.01), (half, y, -0.01), (half, y, top), (-half, y, top)]
    mesh("Backdrop", verts, [(0, 1, 2, 3)], wall, "Set")
    return ob


def _panel(name, location, target, size, gray, color=(1, 1, 1)):
    """Add an area light by the exposure it gives an 18% card at its target."""
    data = bpy.data.lights.new(name, "AREA")
    data.shape, data.size, data.size_y = "RECTANGLE", *size
    distance = (Vector(target) - Vector(location)).length
    data.energy = 10 * distance**2 * gray / 0.18
    data.color = color
    ob = attach(name, data, location, "Lighting")
    point(ob, target)
    return ob


def sweep(target=(0, 0, 0.06), frames=144, distance=0.42, travel=0.5, gray=1.2):
    """Light a small product and slide a strip reflection across it.

    Only the strip moves, and it lights only the "Gloss" collection when one exists.
    A steady light on the label then keeps the lettering readable at every frame.
    `gray` is the strip's reading on an 18% card at the target.
    """
    scene = bpy.context.scene
    if not 2 <= frames <= 5000 or distance <= 0:
        raise ValueError("Check duration and distance")
    x, y, z = target
    d = distance
    world = bpy.data.worlds.new("Product dark")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.004, 0.005, 0.006, 1)
    scene.world = world
    _panel("Label fill", (x + d * 0.35, y - d * 1.5, z + d * 0.75), target, (d * 0.9, d * 0.6), 0.1)
    _panel("Rim", (x + d * 0.95, y + d * 0.55, z + d * 0.35), target, (d * 0.18, d * 1.3), 0.3, (0.86, 0.94, 1))
    glow = _panel(
        "Liquid glow", (x - d * 0.1, y + d * 0.9, z + d * 0.1), target, (d * 1.5, d * 0.7), 0.15
    )
    # Light only the product. Otherwise the stone mirrors the panel as a hard rectangle.
    glow.light_linking.receiver_collection = collection("Product")
    pool = (x + d * 0.25, y + d * 2.75, z + d * 0.55)
    _panel("Backdrop pool", (x - d * 0.9, y + d * 1.9, z + d * 1.7), pool, (d * 0.5, d * 0.5), 0.35)
    strip = _panel("Sweep strip", (x, y - d * 0.75, z + d * 0.28), target, (d * 0.12, d * 1.25), gray)
    if gloss := scene.collection.children.get("Gloss"):
        strip.light_linking.receiver_collection = gloss
    for f in range(1, frames + 1):
        t = (f - 1) / (frames - 1)
        a = travel * math.pi * (2 * t * t * (3 - 2 * t) - 1)
        strip.location = (x + d * math.sin(a), y - d * math.cos(a), z + d * 0.28)
        point(strip, target)
        strip.keyframe_insert("location", frame=f)
        strip.keyframe_insert("rotation_euler", frame=f)
    scene.frame_start, scene.frame_end = 1, frames
    scene.frame_set(1)
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    return strip
