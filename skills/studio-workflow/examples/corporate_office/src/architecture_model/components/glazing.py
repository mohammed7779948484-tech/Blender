from architecture_model.blender.primitives import box, collection
from architecture_model.lookdev.materials import material
from architecture_model.design.spec import opening


def build(spec, component):
    c = collection("Glazing")
    m = material("glass", spec)
    x = spec["project_data"]["meeting_divider_x"]
    box("Meeting_Glass", (0.035, 4.46, 1.86), (x, 2.25, 1.85), m, c)
    back = opening(spec, "rear_window")
    e = spec["envelope"]
    box(
        "Window_Glass",
        (back["width"] - 0.06, 0.035, back["height"] - 0.06),
        (
            back["offset"],
            e["depth"] / 2 - e["wall_thickness"] / 2,
            back["sill"] + back["height"] / 2,
        ),
        m,
        c,
    )
