from architecture_model.scene.cameras import camera, area_light


def build(spec, component):
    e = spec["envelope"]
    camera(
        spec,
        (0, -e["depth"] * 0.38, e["height"] * 0.58),
        (0, e["depth"] * 0.05, 1.2),
        22,
    )
    area_light("Light_Key", (-4, -4, e["height"] - 0.25), (0, 0, 1), 1500, 4)
    area_light("Light_Fill", (4, 4, e["height"] - 0.25), (0, 0, 1), 1400, 4)
