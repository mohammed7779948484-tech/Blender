from architecture_model.scene.cameras import camera, area_light


def build(spec, component):
    e = spec["envelope"]
    camera(spec, (-0.7, -5.3, 2.1), (0.2, 2.0, 1.3), 25)
    area_light("Light_Key", (-3, -3, e["height"] - 0.25), (0, 0, 1), 1400, 4)
    area_light("Light_Fill", (3, 3, e["height"] - 0.25), (0, 0, 1), 1300, 4)
