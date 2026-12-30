from architecture_model.blender.primitives import box, collection
from architecture_model.lookdev.materials import material
from architecture_model.design.spec import element


def build(spec, component):
    p = element(spec, "shelves")["parameters"]
    c = collection("Shelf_rows")
    y = (
        spec["project_data"]["shelf_start_y"] + spec["project_data"]["shelf_end_y"]
    ) / 2
    pitch = p["width"] + p["aisle_width"]
    m = material("furniture", spec)
    edge = material("trim", spec)
    for i in range(p["rows"]):
        x = (i - (p["rows"] - 1) / 2) * pitch
        box(f"Shelf_Row_{i}", (p["width"], p["length"], 0.12), (x, y, 0.10), m, c)
        for level in range(1, 5):
            box(
                f"Shelf_Tier_{i}_{level}",
                (p["width"], p["length"] - 0.15, 0.065),
                (x, y, p["height"] * level / 5),
                m,
                c,
            )
        for end in (-1, 1):
            box(
                f"Shelf_End_{i}_{end}",
                (p["width"], 0.10, p["height"]),
                (x, y + end * (p["length"] - 0.1) / 2, p["height"] / 2),
                edge,
                c,
            )
