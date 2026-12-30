from architecture_model.blender.primitives import box, collection
from architecture_model.lookdev.materials import material


def build(spec, component):
    e = spec["envelope"]
    box(
        "Floor",
        (e["width"], e["depth"], 0.18),
        (0, 0, -0.09),
        material("floor", spec),
        collection("Floor"),
    )
