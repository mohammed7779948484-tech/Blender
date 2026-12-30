"""Geometry constraints for axis-aligned interior design briefs in metres."""

from blskill.common import error


def inspect(spec, issues):
    env = spec["envelope"]
    w = env["width"]
    d = env["depth"]
    h = env["height"]
    t = env["wall_thickness"]
    if min(w, d) <= 2 * t + 0.8 or h <= 1.8 or t >= min(w, d) * 0.15:
        issues.append(
            error("ENVELOPE", "Unusable dimensions or wall thickness", "envelope")
        )
    spaces = {}
    for s in spec["spaces"]:
        if s["id"] in spaces:
            issues.append(error("DUPLICATE_ID", "Repeated space ID", s["id"]))
        spaces[s["id"]] = s
        b = s.get("bounds")
        if b and (
            abs(b["x"]) + b["width"] / 2 > w / 2 + 0.001
            or abs(b["y"]) + b["depth"] / 2 > d / 2 + 0.001
        ):
            issues.append(error("SPACE_BOUNDS", "Space exceeds envelope", s["id"]))
    elements = {}
    for e in spec["elements"]:
        if e["id"] in elements:
            issues.append(error("DUPLICATE_ID", "Repeated element ID", e["id"]))
        elements[e["id"]] = e
        if e.get("space") and e["space"] not in spaces:
            issues.append(error("SPACE_UNKNOWN", "Element space not found", e["id"]))
        b = e.get("parameters", {}).get("bounds")
        if isinstance(b, dict) and all(k in b for k in ("x", "y", "width", "depth")):
            if (
                abs(b["x"]) + b["width"] / 2 > w / 2 - t + 0.001
                or abs(b["y"]) + b["depth"] / 2 > d / 2 - t + 0.001
            ):
                issues.append(
                    error("ELEMENT_BOUNDS", "Fixture outside usable envelope", e["id"])
                )
    opening_refs = {o["id"] for o in spec.get("openings", [])}
    for rel in spec.get("relationships", []):
        if (
            rel["source"] not in elements
            and rel["source"] not in spaces
            and rel["source"] not in opening_refs
        ):
            issues.append(
                error("RELATION_UNKNOWN", "Unknown relationship source", rel["source"])
            )
        if (
            rel["target"] not in elements
            and rel["target"] not in spaces
            and rel["target"] not in opening_refs
        ):
            issues.append(
                error("RELATION_UNKNOWN", "Unknown relationship target", rel["target"])
            )
    opening_ids = set()
    for o in spec.get("openings", []):
        if o["id"] in opening_ids:
            issues.append(error("DUPLICATE_ID", "Repeated opening", o["id"]))
        opening_ids.add(o["id"])
        span = (
            w
            if o["wall"] in ("front", "back")
            else d
            if o["wall"] in ("left", "right")
            else None
        )
        if span is not None and abs(o["offset"]) + o["width"] / 2 > span / 2 - t - 0.3:
            issues.append(
                error("OPENING_CONTAINMENT", "Opening exceeds wall pier", o["id"])
            )
        if o["sill"] + o["height"] > h - 0.15:
            issues.append(error("OPENING_HEIGHT", "Opening exceeds lintel", o["id"]))
        if (
            o["wall"] not in ("front", "back", "left", "right")
            and o["wall"] not in elements
        ):
            issues.append(
                error(
                    "OPENING_WALL", "Opening references unknown wall component", o["id"]
                )
            )

    for key in (
        (set(spaces) & set(elements))
        | (set(spaces) & opening_ids)
        | (set(elements) & opening_ids)
    ):
        issues.append(
            error(
                "DUPLICATE_ID",
                "IDs must be unique across spaces, elements and openings",
                key,
            )
        )
    for aidx, a in enumerate(spec.get("openings", [])):
        for b in spec["openings"][:aidx]:
            if (
                a["wall"] == b["wall"]
                and abs(a["offset"] - b["offset"])
                < (a["width"] + b["width"]) / 2 - 0.0001
                and max(a["sill"], b["sill"])
                < min(a["sill"] + a["height"], b["sill"] + b["height"]) - 0.0001
            ):
                issues.append(
                    error(
                        "OPENING_OVERLAP",
                        "Overlapping apertures",
                        a["id"] + " / " + b["id"],
                    )
                )
