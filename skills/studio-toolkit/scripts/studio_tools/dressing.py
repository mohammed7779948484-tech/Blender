import bpy, random, math
from .geometry import collection, box, cylinder, attach
from .shading import material


def scatter(
    object_name,
    count=15,
    low=(-3, 0),
    high=(3, 10),
    seed=42,
    group="Instances",
    exclusions=(),
):
    src = bpy.context.scene.objects[object_name]
    rng = random.Random(seed)
    if src.children:
        raise ValueError("Select a single mesh or a collection instance")
    if not 1 <= count <= 20000:
        raise ValueError("Invalid count")
    made = 0
    for _ in range(count * 30):
        x, y = [rng.uniform(a, b) for a, b in zip(low, high)]
        if any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in exclusions):
            continue
        ob = src.copy()
        collection(group).objects.link(ob)
        ob.location.xy = x, y
        ob.scale *= rng.uniform(0.8, 1.2)
        ob.rotation_euler.z = rng.random() * math.tau
        made += 1
        if made == count:
            return ob
    raise ValueError("Exclusion rectangles leave too little space")


def plant(location=(0, 0, 0), name="Topiary", height=2.3):
    root = attach(name, None, location, "Planting")
    leaf = material("Cypress", (0.043, 0.16, 0.075), 0.56)
    cylinder(
        "Planter",
        (0, 0, 0.26),
        0.33,
        0.52,
        material("Clay", (0.44, 0.16, 0.078)),
        "Planting",
        root,
    )
    cylinder(
        "Stem",
        (0, 0, 0.75),
        0.062,
        1.3,
        material("Bark", (0.12, 0.07, 0.03)),
        "Planting",
        root,
    )
    box(
        "Canopy",
        (0, 0, 0.5 + height / 2),
        (0.76, 0.76, height - 1),
        leaf,
        "Planting",
        0.34,
        root,
    )
    return root


def simulate(object_name, kind="PASSIVE", mass=1):
    ob = bpy.context.scene.objects[object_name]
    if ob.type != "MESH":
        raise TypeError("Expected mesh")
    if kind == "CLOTH":
        ob.modifiers.new("Fabric", "CLOTH").settings.mass = mass
    else:
        if kind not in ("PASSIVE", "ACTIVE"):
            raise ValueError(kind)
        with bpy.context.temp_override(
            object=ob,
            active_object=ob,
            selected_objects=[ob],
            selected_editable_objects=[ob],
        ):
            if bpy.ops.rigidbody.object_add() != {"FINISHED"}:
                raise RuntimeError("Rigid body context")
        ob.rigid_body.type = kind
        ob.rigid_body.mass = mass
    return ob
