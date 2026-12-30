from architecture_model.blender.primitives import box, collection
from architecture_model.lookdev.materials import material


def build(spec, component):
    e = spec["envelope"]
    c = collection("Circulation")
    mat = material("accent", spec)
    box(
        "Zone_Entry",
        (spec["project_data"]["entry_clear_width"], 1.3, 0.012),
        (0, -e["depth"] / 2 + e["wall_thickness"] + 1.0, 0.006),
        mat,
        c,
    )
