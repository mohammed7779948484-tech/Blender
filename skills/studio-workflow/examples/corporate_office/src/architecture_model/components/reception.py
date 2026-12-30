from architecture_model.blender.primitives import box, collection
from architecture_model.lookdev.materials import material


def build(spec, component):
    c = collection("Reception")
    m = material("furniture", spec)
    box("Reception_Desk", (2.4, 0.7, 1.05), (-3.6, -4.65, 0.525), m, c)
    box(
        "Reception_Backdrop",
        (2.7, 0.15, 2.15),
        (-3.6, -5.55, 1.075),
        material("accent", spec),
        c,
    )
