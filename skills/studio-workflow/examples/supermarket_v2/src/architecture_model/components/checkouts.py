from architecture_model.blender.primitives import box, collection
from architecture_model.lookdev.materials import material


def build(spec, component):
    c = collection("Checkouts")
    y = spec["project_data"]["checkout_y"]
    m = material("furniture", spec)
    for i, x in enumerate((-1.95, 1.95)):
        box(f"Checkout_{i}", (1.4, 1.0, 0.9), (x, y, 0.45), m, c)
        box(
            f"Register_{i}",
            (0.35, 0.30, 0.18),
            (x - 0.3, y, 1.0),
            material("accent", spec),
            c,
        )
