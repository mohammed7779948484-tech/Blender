from architecture_model.blender.primitives import box, collection
from architecture_model.lookdev.materials import material


def build(spec, component):
    c = collection("Meeting_Furniture")
    m = material("furniture", spec)
    box("Meeting_Table", (2.2, 1.15, 0.74), (3.55, 2.05, 0.37), m, c)
    for i, (x, y) in enumerate(((2.2, 1.35), (2.2, 2.8), (4.9, 1.35), (4.9, 2.8))):
        box(f"Meeting_Chair_{i}", (0.5, 0.5, 0.55), (x, y, 0.275), m, c)
