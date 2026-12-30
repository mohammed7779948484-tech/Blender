from architecture_model.blender.primitives import box, collection
from architecture_model.lookdev.materials import material


def build(spec, component):
    c = collection("Refrigeration")
    y = spec["project_data"]["fridge_y"]
    for i in range(3):
        x = -5.45 + i * 1.45
        box(
            f"Fridge_{i}",
            (1.32, 0.7, 2.55),
            (x, y, 1.275),
            material("furniture", spec),
            c,
        )
        box(
            f"Fridge_Glass_{i}",
            (1.15, 0.025, 1.9),
            (x, y - 0.37, 1.3),
            material("glass", spec),
            c,
        )
