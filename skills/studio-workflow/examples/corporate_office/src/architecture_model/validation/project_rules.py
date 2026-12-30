"""Corporate office spatial constraints, authored only in this generated project."""

import bpy
from architecture_model.validation.stage import bounds


def issue(code, subject, message):
    return {"severity": "error", "code": code, "subject": subject, "message": message}


def run(plan, stage=None):
    spec = plan["spec"]
    objects = bpy.context.scene.objects
    out = []
    if stage in ("shell", None):
        e = spec["envelope"]
        for face in ("Front", "Back"):
            pieces = [o for o in objects if o.name.startswith("Wall_" + face + "_")]
            if len(pieces) < 2:
                out.append(issue("WALL_CONTINUITY", face, "Missing wall segments"))
            for side in (-1, 1):
                x = side * (e["width"] / 2 - e["wall_thickness"])
                if not any(
                    abs(bounds(o)[0][0 if side < 0 else 1] - x) < 0.005 for o in pieces
                ):
                    out.append(
                        issue(
                            "WALL_JUNCTION",
                            face,
                            "Wall does not meet perpendicular wall",
                        )
                    )
    if stage in ("partitioning", "workplace", None):
        divider = objects.get("Meeting_Partition")
        glass = objects.get("Meeting_Glass")
        if divider and glass:
            x = spec["project_data"]["meeting_divider_x"]
            y = -1.0
            z = 1.0
            for o in objects:
                if o.name.startswith(
                    (
                        "Meeting_Partition",
                        "Door_Pier",
                        "Meeting_Door_Header",
                        "Meeting_Glass",
                    )
                ):
                    if all(
                        a + 0.001 < v < b - 0.001
                        for (a, b), v in zip(bounds(o), (x, y, z))
                    ):
                        out.append(
                            issue(
                                "DOOR_BLOCKED", o.name, "Meeting door must be passable"
                            )
                        )
        back = next(o for o in spec["openings"] if o["id"] == "rear_window")
        kitchen = objects.get("Kitchen_Base")
        if kitchen and bounds(kitchen)[0][1] > back["offset"] - back["width"] / 2:
            out.append(
                issue(
                    "WINDOW_OBSCURED", "Kitchen_Base", "Cabinet overlaps glazing span"
                )
            )
    if stage in ("reception", "workplace", None):
        e = spec["envelope"]
        front = next(o for o in spec["openings"] if o["id"] == "front_entry")
        for o in objects:
            if o.name.startswith(
                ("Reception_", "Desk_", "Chair_", "Meeting_Chair_", "Kitchen_")
            ):
                bb = bounds(o)
                if (
                    bb[0][0] < -e["width"] / 2 + e["wall_thickness"] - 0.001
                    or bb[0][1] > e["width"] / 2 - e["wall_thickness"] + 0.001
                ):
                    out.append(
                        issue("FURNITURE_CONTAINMENT", o.name, "Outside usable width")
                    )
                if (
                    o.name.startswith("Reception_")
                    and bb[0][1] > front["offset"] - front["width"] / 2
                    and bb[0][0] < front["offset"] + front["width"] / 2
                ):
                    out.append(
                        issue(
                            "ENTRY_BLOCKED", o.name, "Reception crosses entry corridor"
                        )
                    )
    return out
