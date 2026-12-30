from architecture_model.blender.primitives import box, collection
from architecture_model.lookdev.materials import material


def build(spec, component):
    c = collection("Workstations")
    m = material("furniture", spec)
    accent = material("accent", spec)
    for i, (x, y) in enumerate(spec["project_data"]["desk_centers"]):
        box(f"Desk_{i}", (1.25, 0.75, 0.75), (x, y, 0.375), m, c)
        box(f"Monitor_{i}", (0.65, 0.045, 0.42), (x, y + 0.16, 1.0), accent, c)
        box(f"Chair_{i}", (0.5, 0.48, 0.52), (x, y - 0.72, 0.26), m, c)
