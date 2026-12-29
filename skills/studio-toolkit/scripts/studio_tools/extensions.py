"""Use only specific operators with observable postconditions. No scene reset."""

import bpy, addon_utils


def enable(key):
    import catalogue

    t = catalogue.pick(key)
    mod = t["module"]
    found = {m.__name__ for m in addon_utils.modules(refresh=True)}
    for m in (mod, mod.replace("blender_org", "user_default")):
        if m in found and (
            addon_utils.check(m)[1] or addon_utils.enable(m, default_set=True)
        ):
            return m
    raise RuntimeError(
        f"Missing {t['name']}. Run scripts/install.py {key} then verify.py --tool {key}."
    )


def add(op, **kwargs):
    if not op.poll() or op(**kwargs) != {"FINISHED"}:
        raise RuntimeError(str(op))


def panel(intensity=3.5, new_rig=True):
    enable(210)
    area = next(a for a in bpy.context.screen.areas if a.type == "VIEW_3D")
    with bpy.context.temp_override(area=area):
        if new_rig:
            add(bpy.ops.scene.create_leomoon_light_studio)
        add(bpy.ops.scene.add_leomoon_studio_light)
        ob = bpy.context.object
        node = ob.active_material.node_tree.nodes["Group"].inputs["Intensity"]
        node.default_value = intensity
        if abs(node.default_value - intensity) > 0.0001:
            raise RuntimeError("Panel intensity")
        return ob


def shake():
    enable(204)
    c = bpy.context.scene.camera
    if not c:
        raise RuntimeError("Make a camera first")
    bpy.context.view_layer.objects.active = c
    count = len(c.camera_shakes)
    add(bpy.ops.object.camera_shake_add)
    if len(c.camera_shakes) != count + 1:
        raise RuntimeError("Shake not added")
    return c


def car_rig():
    enable(201)
    bpy.ops.object.select_all(action="DESELECT")
    add(bpy.ops.object.armature_car_deformation_rig)
    rig = bpy.context.object
    if rig.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    count = len(rig.data.bones)
    add(bpy.ops.pose.car_animation_rig_generate)
    if rig.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    if len(rig.data.bones) <= count:
        raise RuntimeError("Missing wheel controls")
    return rig


def asset(kind, seed=3):
    mapping = {
        "plan": (202, bpy.ops.btools.add_floorplan, {}),
        "tree": (
            72,
            bpy.ops.curve.tree_add,
            dict(seed=seed, do_update=True, bevel=True, showLeaves=True),
        ),
        "bolt": (137, bpy.ops.mesh.bolt_add, dict(bf_Model_Type="bf_Model_Bolt")),
    }
    for part in ("window", "door", "room", "stairs", "shelves", "column"):
        mapping[part] = (63, getattr(bpy.ops.mesh, "archimesh_" + part), {})
    key, op, args = mapping[kind]
    enable(key)
    before = set(bpy.data.objects)
    add(op, **args)
    result = [
        ob for ob in set(bpy.data.objects) - before if ob.type in ("MESH", "CURVE")
    ]
    if not result:
        raise RuntimeError("No geometry")
    return result[0]
