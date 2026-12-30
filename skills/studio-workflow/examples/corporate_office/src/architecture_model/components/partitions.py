from architecture_model.blender.primitives import box, collection
from architecture_model.lookdev.materials import material


def build(spec, component):
    e = spec["envelope"]
    h = e["height"]
    x = spec["project_data"]["meeting_divider_x"]
    t = 0.1
    c = collection("Meeting_Partitions")
    m = material("wall", spec)
    # Front boundary and divider; an open door at y=-1.0 and a glazed side above a low spandrel.
    box("Meeting_Front", (4.5, t, h), (x + 2.25, -1.8, h / 2), m, c)
    for name, y1, y2 in (
        ("Door_Pier_A", -1.8, -1.575),
        ("Door_Pier_B", -0.425, 0),
        ("Meeting_Partition", 4.5, 6.8),
    ):
        box(name, (t, y2 - y1, h), (x, (y1 + y2) / 2, h / 2), m, c)
    box(
        "Meeting_Door_Header", (t, 1.15, h - 2.45), (x, -1, 2.45 + (h - 2.45) / 2), m, c
    )
    box("Meeting_Glass_Sill", (t, 4.5, 0.9), (x, 2.25, 0.45), m, c)
    box("Meeting_Glass_Header", (t, 4.5, h - 2.8), (x, 2.25, 2.8 + (h - 2.8) / 2), m, c)
