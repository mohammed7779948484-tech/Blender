from .geometry import box, attach, label
from .shading import material
import math, random, bpy


def window(location=(0, 0, 1.5), width=1.6, height=1.7, name="Window", panes=3):
    root = attach(name, None, location, "Facade")
    frame = material("Aluminium", (0.13, 0.21, 0.23), 0.24, 0.75)
    glass = material("Facade glass", (0.055, 0.18, 0.23), 0.17, 0.52)
    if panes < 1 or width / panes < 0.1 or height < 0.15:
        raise ValueError("Invalid openings")
    for i in range(panes + 1):
        box(
            "Mullion",
            (-width / 2 + i * width / panes, 0, 0),
            (0.055, 0.1, height),
            frame,
            "Facade",
            parent=root,
        )
    for z in (-1, 1):
        box(
            "Rail",
            (0, 0, z * height / 2),
            (width + 0.05, 0.115, 0.06),
            frame,
            "Facade",
            parent=root,
        )
    box("Glass", (0, 0, 0), (width, 0.018, height), glass, "Facade", parent=root)
    return root


def street(blocks=5, seed=17, location=(0, 0, 0)):
    rng = random.Random(seed)
    road = material("Asphalt", (0.055, 0.062, 0.07), 0.88)
    stone = material("Stone", (0.39, 0.38, 0.35), 0.74)
    walls = [
        material("Facade " + str(i), c)
        for i, c in enumerate(
            [(0.53, 0.43, 0.33), (0.37, 0.45, 0.45), (0.32, 0.23, 0.17)]
        )
    ]
    offset = lambda x, y, z: tuple(a + b for a, b in zip(location, (x, y, z)))
    if not 1 <= blocks <= 60:
        raise ValueError("blocks 1..60")
    box("Road", offset(0, blocks * 4 - 4, -0.08), (9, blocks * 8, 0.16), road)
    sample = window(width=1.9, height=1.65, panes=2)
    for side in (-1, 1):
        box(
            "Sidewalk",
            offset(5.5 * side, blocks * 4 - 4, 0.08),
            (2, blocks * 8, 0.16),
            stone,
        )
        for i in range(blocks):
            floors = rng.randint(3, 8)
            box(
                "Building",
                offset(10.5 * side, 8 * i, floors * 1.6),
                (8, 7.85, floors * 3.2),
                rng.choice(walls),
                radius=0.08,
            )
            for floor in range(floors):
                for j in [-1, 0, 1]:
                    target = attach(
                        "Bay",
                        None,
                        offset(6.48 * side, 8 * i + 2.55 * j, 1.85 + floor * 3.2),
                        "Facade",
                    )
                    target.rotation_euler.z = -side * math.pi / 2
                    for part in sample.children:
                        copy = part.copy()
                        copy.parent = target
                        collection = part.users_collection[0]
                        collection.objects.link(copy)
    for part in list(sample.children) + [sample]:
        bpy.data.objects.remove(part, do_unlink=True)


def platform(length=48):
    navy = material("Enamel", (0.014, 0.064, 0.083), 0.27, 0.35)
    metal = material("Rail steel", (0.16, 0.18, 0.2), 0.24, 0.8)
    wood = material("Cedar", (0.42, 0.18, 0.065))
    tile = material("Paving", (0.33, 0.36, 0.36), 0.48)
    chalk = material("Ceramic", (0.83, 0.78, 0.62))
    black = material("Ballast", (0.037, 0.045, 0.045), 0.92)
    gold = material("Wayfinding", (0.97, 0.44, 0.038))
    strip = material("Linear lamp", (1, 0.86, 0.54), 0.22, 0, 4)
    box("Track bed", (0, length / 2 - 9, -0.15), (4, length, 0.2), black)
    for i in range(length * 2):
        box("Sleeper", (0, -9 + i * 0.5, 0), (2.65, 0.23, 0.13), metal, "Track", 0.01)
    for side in (-1, 1):
        box(
            "Rail",
            (side * 0.7175, length / 2 - 9, 0.11),
            (0.095, length, 0.12),
            metal,
            "Track",
        )
        box(
            "Platform slab",
            (side * 4.8, length / 2 - 9, 0.43),
            (6, length, 0.95),
            black,
        )
        box(
            "Safety strip",
            (side * 2.15, length / 2 - 9, 0.965),
            (0.2, length, 0.038),
            gold,
        )
        for i in range(length):
            for j in range(3):
                box(
                    "Paving slab",
                    (side * (2.8 + 2 * j), i - 8.5, 0.92),
                    (1.99, 0.99, 0.085),
                    tile,
                    "Platform",
                    0.008,
                )
        for y in range(-2, length - 9, 5):
            box("Stanchion", (side * 5.2, y, 3.54), (0.29, 0.32, 5.25), navy)
            box("Foot", (side * 5.2, y, 1.3), (0.4, 0.42, 0.68), metal)
            box("Beam", (side * 4.8, y, 5.94), (6.1, 0.22, 0.26), navy)
            for sign in (-1, 1):
                arm = box(
                    "Brace",
                    (side * 5.2 + sign * 0.75, y, 5.38),
                    (0.14, 0.14, 1.89),
                    navy,
                )
                arm.rotation_euler.y = sign * 0.93
            for z in [2.4, 2.48]:
                box("Bands", (side * 5.2, y, z), (0.296, 0.327, 0.04), gold)
            for k in range(5):
                box(
                    "Seat",
                    (side * 4.6 + k * 0.09, y + 0.9, 1.45),
                    (0.077, 2.25, 0.075),
                    wood,
                    "Bench",
                )
            for k in (0, 1.75):
                box(
                    "Leg", (side * 4.78, y + k, 1.2), (0.35, 0.07, 0.45), metal, "Bench"
                )
            box("Wayfinder", (side * 3.68, y, 4.93), (2.32, 0.1, 0.61), navy, "Signs")
            box("Hanger", (side * 3.68, y, 5.53), (0.04, 0.04, 0.65), metal, "Signs")
            label("04    /    ORBIT", (side * 3.68, y - 0.058, 4.93), 0.28, chalk)
        for i in range(20):
            box(
                "Soffit",
                (side * (1.9 + i * 0.31), length / 2 - 9, 6.17),
                (0.28, length, 0.18),
                wood,
                "Canopy",
            )
        for x in [2.15, 4.6, 6.8]:
            box(
                "Canopy light",
                (side * x, length / 2 - 9, 6.047),
                (0.067, length, 0.07),
                strip,
                "Canopy",
            )


def skyline(seed=19):
    rng = random.Random(seed)
    towers = [
        material("Concrete " + str(i), c)
        for i, c in enumerate(
            [
                (0.53, 0.48, 0.41),
                (0.42, 0.5, 0.56),
                (0.52, 0.46, 0.39),
                (0.31, 0.43, 0.47),
            ]
        )
    ]
    mirror = material("Distant glazing", (0.14, 0.25, 0.32), 0.25, 0.35)
    ground = material("Plaza", (0.22, 0.24, 0.25))
    box("Plaza", (0, 12, -0.32), (120, 125, 0.2), ground, "Context")
    for side in (-1, 1):
        for i in range(-2, 9):
            x = side * rng.uniform(21, 27)
            y = i * 9
            h = rng.randrange(3, 10)
            box(
                "City",
                (x, y, h * 1.6),
                (10, 8.75, h * 3.2),
                rng.choice(towers),
                "Context",
                0.07,
            )
            for floor in range(h):
                box(
                    "Ribbon window",
                    (x - side * 5, y, 1.9 + floor * 3.2),
                    (0.05, 7.86, 1.65),
                    mirror,
                    "Context",
                    0,
                )
            for j in range(7):
                box(
                    "Fin",
                    (x - side * 5.14, y - 3.68 + j * 1.22, h * 1.6),
                    (0.4, 0.14, h * 3.2),
                    rng.choice(towers),
                    "Context",
                    0,
                )
