"""Supermarket-specific design relations, authored in the generated project."""

import bpy
from architecture_model.validation.stage import bounds


def issue(code, subject, message):
    return {"severity": "error", "code": code, "subject": subject, "message": message}


def run(plan, stage=None):
    spec = plan["spec"]
    objects = bpy.context.scene.objects
    result = []
    if stage in ("shell", "openings", None):
        left = objects.get("Wall_Left")
        right = objects.get("Wall_Right")
        if left and right:
            for face in ("Front", "Back"):
                pieces = [o for o in objects if o.name.startswith("Wall_" + face + "_")]
                if len(pieces) < 2:
                    result.append(
                        issue("WALL_CONTINUITY", face, "Wall segments missing")
                    )
                for edge in (-1, 1):
                    x = edge * (
                        spec["envelope"]["width"] / 2
                        - spec["envelope"]["wall_thickness"]
                    )
                    if not any(
                        abs(bounds(o)[0][0 if edge < 0 else 1] - x) < 0.005
                        for o in pieces
                    ):
                        result.append(
                            issue("WALL_JUNCTION", face, "Wall fails to meet side wall")
                        )
        for target, wall in (("front_storefront", "Front"), ("rear_window", "Back")):
            op = next(o for o in spec["openings"] if o["id"] == target)
            y = (-1 if wall == "Front" else 1) * (
                spec["envelope"]["depth"] / 2 - spec["envelope"]["wall_thickness"] / 2
            )
            for frac in (-0.9, 0, 0.9):
                x = op["offset"] + frac * (op["width"] / 2 - 0.08)
                z = op["sill"] + op["height"] / 2
                if any(
                    all(
                        a + 0.001 < v < b - 0.001
                        for (a, b), v in zip(bounds(obj), (x, y, z))
                    )
                    for obj in objects
                    if obj.name.startswith("Wall_" + wall + "_")
                ):
                    result.append(
                        issue("OPENING_BLOCKED", target, "Opaque wall occupies opening")
                    )
    if stage in ("shelving", "fixtures", None):
        rows = sorted(
            (o for o in objects if o.name.startswith("Shelf_Row_")),
            key=lambda o: o.location.x,
        )
        if len(rows) != 4:
            result.append(issue("SHELF_ROWS", "shelves", "Expected four rows"))
        for a, b in zip(rows, rows[1:]):
            if bounds(b)[0][0] - bounds(a)[0][1] < 1.5 - 0.01:
                result.append(issue("AISLE_WIDTH", a.name, "Clear aisle too narrow"))
    if stage in ("fixtures", None):
        counters = [o for o in objects if o.name.startswith("Checkout_")]
        if len(counters) != 2:
            result.append(issue("CHECKOUT_COUNT", "checkouts", "Expected two counters"))
        if len(counters) == 2:
            cs = sorted(counters, key=lambda o: o.location.x)
            if bounds(cs[1])[0][0] - bounds(cs[0])[0][1] < 1.5:
                result.append(
                    issue("ENTRY_BLOCKED", "entrance", "Checkout closes circulation")
                )
        fridges = [
            o for o in objects if o.name.startswith("Fridge_") and "Glass" not in o.name
        ]
        if len(fridges) != 3:
            result.append(issue("FRIDGE_COUNT", "fridges", "Expected three fridges"))
        env = spec["envelope"]
        window = next(o for o in spec["openings"] if o["id"] == "rear_window")
        for obj in fridges:
            bb = bounds(obj)
            if (
                bb[0][0] < -env["width"] / 2 + env["wall_thickness"]
                or bb[0][1] > env["width"] / 2 - env["wall_thickness"]
                or bb[1][1] > env["depth"] / 2 - env["wall_thickness"]
            ):
                result.append(
                    issue(
                        "FRIDGE_CONTAINMENT",
                        obj.name,
                        "Cabinet outside usable footprint",
                    )
                )
            if (
                bb[0][1] > window["offset"] - window["width"] / 2
                and bb[0][0] < window["offset"] + window["width"] / 2
                and bb[1][1] > env["depth"] / 2 - 1.0
            ):
                result.append(
                    issue("WINDOW_OBSCURED", obj.name, "Cabinet obscures rear window")
                )
    return result
