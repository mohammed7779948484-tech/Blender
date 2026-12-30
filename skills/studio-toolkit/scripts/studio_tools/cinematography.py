import bpy
from mathutils import Vector
from .geometry import attach


def point(ob, target):
    delta = Vector(target) - ob.location
    if delta.length < 0.01:
        raise ValueError("Coincident target")
    ob.rotation_euler = delta.to_track_quat("-Z", "Y").to_euler()


def camera(
    location=(5.05, -8.5, 2.2),
    target=(0, 2.7, 2.16),
    lens=39,
    name="Arrival",
    end=None,
    end_target=None,
    frames=72,
    fstop=None,
):
    s = bpy.context.scene
    data = bpy.data.cameras.new(name)
    data.lens = lens
    data.clip_end = 2000
    ob = attach(name, data, location, "Camera")
    s.camera = ob
    point(ob, target)
    if fstop is not None:
        data.dof.use_dof = True
        data.dof.aperture_fstop = fstop
        data.dof.focus_distance = (Vector(target) - ob.location).length
    if end is not None:
        prev = ob.rotation_euler.copy()
        if not 2 <= frames <= 5000:
            raise ValueError("Invalid duration")
        for f in range(1, frames + 1):
            t = (f - 1) / (frames - 1)
            t = t * t * (3 - 2 * t)
            ob.location = Vector(location).lerp(Vector(end), t)
            point(ob, Vector(target).lerp(Vector(end_target or target), t))
            if f > 1:
                ob.rotation_euler.make_compatible(prev)
            prev = ob.rotation_euler.copy()
            if fstop is not None:
                aim = Vector(target).lerp(Vector(end_target or target), t)
                data.dof.focus_distance = (aim - ob.location).length
                data.dof.keyframe_insert(data_path="focus_distance", frame=f)
            for prop in ["location", "rotation_euler"]:
                ob.keyframe_insert(data_path=prop, frame=f)
        s.frame_end = frames
        s.frame_set(1)
    return ob


def area(
    name="Softbox",
    location=(1, -5, 6),
    target=(0, 1, 1.9),
    power=500,
    size=5,
    color=(1, 0.86, 0.68),
):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = power
    data.size = size
    data.color = color
    obj = attach(name, data, location, "Lighting")
    point(obj, target)
    return obj


def daylight():
    scene = bpy.context.scene
    scene.world = bpy.data.worlds.new("Morning")
    scene.world.use_nodes = True
    node = scene.world.node_tree.nodes.get("Background")
    node.inputs["Color"].default_value = (0.51, 0.72, 1, 1)
    node.inputs["Strength"].default_value = 0.65
    key = bpy.data.lights.new("Sun", "SUN")
    key.energy = 4
    key.angle = 0.08
    key.color = (1, 0.78, 0.51)
    sun = attach("Sun", key, (7, -9, 6), "Lighting")
    point(sun, (0, 0, 0))
    area("Sky strip", (-3, -3, 6), power=700, color=(0.62, 0.8, 1))
    area("Warm fill", (3, -4, 4), power=280)
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    return sun
