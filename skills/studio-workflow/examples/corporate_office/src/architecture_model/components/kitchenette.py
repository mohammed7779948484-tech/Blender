from architecture_model.blender.primitives import box, collection
from architecture_model.lookdev.materials import material


def build(spec, component):
    c = collection("Kitchenette")
    m = material("furniture", spec)
    box("Kitchen_Base", (2.7, 0.65, 0.88), (-4.1, 5.8, 0.44), m, c)
    box(
        "Kitchen_Counter",
        (2.85, 0.72, 0.06),
        (-4.1, 5.8, 0.91),
        material("accent", spec),
        c,
    )
    box("Kitchen_Upper", (2.7, 0.32, 0.72), (-4.1, 6.07, 2.45), m, c)
