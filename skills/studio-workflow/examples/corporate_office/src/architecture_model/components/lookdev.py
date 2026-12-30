from architecture_model.lookdev.materials import material


def build(spec, component):
    for name in ("floor", "wall", "trim", "furniture", "glass", "accent"):
        material(name, spec)
