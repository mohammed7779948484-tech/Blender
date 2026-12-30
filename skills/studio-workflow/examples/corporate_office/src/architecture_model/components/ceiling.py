from architecture_model.blender.primitives import box, collection
from architecture_model.lookdev.materials import material


def build(spec, component):
    e = spec["envelope"]
    roof = box(
        "Ceiling",
        (e["width"], e["depth"], 0.14),
        (0, 0, e["height"] + 0.07),
        material("wall", spec),
        collection("Ceiling"),
    )
    roof["qa_hide"] = True
