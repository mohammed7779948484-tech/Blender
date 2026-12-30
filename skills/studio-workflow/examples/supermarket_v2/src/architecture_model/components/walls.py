from architecture_model.blender.primitives import box, collection
from architecture_model.lookdev.materials import material
from architecture_model.geometry.openings import around_opening
from architecture_model.design.spec import opening


def build(spec, component):
    e = spec["envelope"]
    w = e["width"]
    d = e["depth"]
    h = e["height"]
    t = e["wall_thickness"]
    c = collection("Walls")
    mat = material("wall", spec)
    for side, x in (("Left", -w / 2 + t / 2), ("Right", w / 2 - t / 2)):
        box("Wall_" + side, (t, d, h), (x, 0, h / 2), mat, c)
    for face, y, op in (
        ("Front", -d / 2 + t / 2, opening(spec, "front_storefront")),
        ("Back", d / 2 - t / 2, opening(spec, "rear_window")),
    ):
        for i, (x, z, dx, dz) in enumerate(
            around_opening(
                w - 2 * t, h, op["width"], op["sill"], op["height"], op["offset"]
            )
        ):
            box(f"Wall_{face}_{i}", (dx, t, dz), (x, y, z + dz / 2), mat, c)
