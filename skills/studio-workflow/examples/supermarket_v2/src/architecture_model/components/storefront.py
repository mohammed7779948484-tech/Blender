from architecture_model.blender.primitives import box, collection
from architecture_model.lookdev.materials import material
from architecture_model.design.spec import opening


def build(spec, component):
    e = spec["envelope"]
    front = opening(spec, "front_storefront")
    back = opening(spec, "rear_window")
    c = collection("Storefront")
    glass = material("glass", spec)
    trim = material("trim", spec)
    fy = -e["depth"] / 2 + e["wall_thickness"] / 2
    by = e["depth"] / 2 - e["wall_thickness"] / 2
    entry = spec["project_data"]["entry_clear_width"]
    wing = (front["width"] - entry) / 2
    for side, label in ((-1, "Left"), (1, "Right")):
        x = side * (entry / 2 + wing / 2)
        box(
            f"Storefront_{label}Pane",
            (wing - 0.08, 0.035, front["height"] - 0.12),
            (x, fy, front["height"] / 2),
            glass,
            c,
        )
        box(
            f"Storefront_{label}Mullion",
            (0.07, 0.08, front["height"]),
            (side * entry / 2, fy, front["height"] / 2),
            trim,
            c,
        )
    box(
        "Entrance_Header",
        (entry, 0.08, 0.07),
        (0, fy, front["height"] - 0.035),
        trim,
        c,
    )
    box(
        "Window_Glass",
        (back["width"] - 0.08, 0.035, back["height"] - 0.08),
        (back["offset"], by, back["sill"] + back["height"] / 2),
        glass,
        c,
    )
