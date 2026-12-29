"""Specific probes for new extension candidates. No package is downloaded here."""

import bpy


def require(test, reason):
    if not test:
        raise RuntimeError(reason)


def run(op, **kwargs):
    require(op.poll(), "Operator context unavailable")
    require(op(**kwargs) == {"FINISHED"}, "Operator did not finish")


def studio():
    area = next(a for a in bpy.context.screen.areas if a.type == "VIEW_3D")
    before = set(bpy.data.objects)
    with bpy.context.temp_override(area=area):
        run(bpy.ops.scene.create_leomoon_light_studio)
        run(bpy.ops.scene.add_leomoon_studio_light)
        panel = bpy.context.object
        require(
            panel not in before and panel.active_material and panel.parent,
            "No panel material/parent",
        )
        intensity = panel.active_material.node_tree.nodes["Group"].inputs["Intensity"]
        intensity.default_value = 3.5
        require(
            abs(intensity.default_value - 3.5) < 0.001, "Panel intensity not writable"
        )
    return "new panel, material and intensity=3.5"


def shake():
    camera = bpy.context.scene.camera
    bpy.context.view_layer.objects.active = camera
    run(bpy.ops.object.camera_shake_add)
    require(len(camera.camera_shakes) == 1, "Expected one shake")
    matrices = []
    for f in [1, 5, 9]:
        bpy.context.scene.frame_set(f)
        matrices.append(camera.matrix_world.copy())
    require(any(m != matrices[0] for m in matrices[1:]), "Camera did not move")
    return "active camera received a shake and varied over three samples"


def plan():
    before = set(bpy.data.objects)
    run(bpy.ops.btools.add_floorplan)
    meshes = [o for o in set(bpy.data.objects) - before if o.type == "MESH"]
    area = sum(p.area for ob in meshes for p in ob.data.polygons)
    require(area > 0.001, "Missing floor plan")
    return f"floor area in Blender units: {area:.3f}"


def car():
    bpy.ops.object.select_all(action="DESELECT")
    run(bpy.ops.object.armature_car_deformation_rig)
    rig = bpy.context.object
    require(rig.type == "ARMATURE", "Missing deformation rig")
    if rig.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    count = len(rig.data.bones)
    run(bpy.ops.pose.car_animation_rig_generate)
    names = [b.name.lower() for b in rig.data.bones]
    require(
        len(names) > count and sum("wheel" in s for s in names) >= 4,
        "No wheel controls",
    )
    return f"car rig {count} -> {len(names)} bones (baking not tested)"


PROBES = {
    "LeoMoon LightStudio": studio,
    "Camera Shakify": shake,
    "Building Tools": plan,
    "Rigacar": car,
}


def svg():
    from studio_tools import svg_path
    from math import pi

    ob = svg_path("M 1 0 A 1 1 0 0 1 -1 0", scale=1, samples=48)
    length = ob.data.splines[0].calc_length()
    require(abs(length - pi) < 0.005, "Arc length")
    return f"Half circle, measured length {length:.5f} m"


def otio():
    from studio_tools import editorial
    import opentimelineio as otio

    data = editorial([("Wide", 48), ("Close", 24)])
    timeline = otio.adapters.read_from_string(
        data.as_string(), adapter_name="otio_json"
    )
    require(
        timeline.duration().value == 72
        and bpy.context.scene.timeline_markers["Close"].frame == 49,
        "Cut mismatch",
    )
    return "OTIO round trip 72 frames with second marker at frame 49"


PROBES.update({"svgpathtools": svg, "OpenTimelineIO": otio})
