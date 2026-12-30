"""Small named palette; project code can define extra materials when needed."""

import bpy

PALETTE = {
    "wall": (0.77, 0.77, 0.74, 1),
    "floor": (0.47, 0.47, 0.44, 1),
    "trim": (0.9, 0.89, 0.84, 1),
    "furniture": (0.28, 0.39, 0.47, 1),
    "glass": (0.35, 0.62, 0.69, 1),
    "accent": (0.70, 0.42, 0.20, 1),
}
INTENTS = {
    "warm_white": (0.78, 0.74, 0.68, 1),
    "white": (0.92, 0.91, 0.87, 1),
    "oak": (0.44, 0.30, 0.18, 1),
    "blue_grey": (0.22, 0.37, 0.47, 1),
    "stone": (0.48, 0.48, 0.46, 1),
    "charcoal": (0.19, 0.21, 0.23, 1),
}


def material(name, spec):
    m = bpy.data.materials.get("Mat_" + name) or bpy.data.materials.new("Mat_" + name)
    color = INTENTS.get(
        spec.get("materials", {}).get(name, ""),
        PALETTE.get(name, (0.65, 0.65, 0.65, 1)),
    )
    m.diffuse_color = color
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Roughness"].default_value = 0.65
    return m
