"""Pure design helpers; no bpy dependency."""


def envelope(spec):
    return spec["envelope"]


def element(spec, identifier):
    return next(x for x in spec["elements"] if x["id"] == identifier)


def opening(spec, identifier):
    return next(x for x in spec.get("openings", []) if x["id"] == identifier)
