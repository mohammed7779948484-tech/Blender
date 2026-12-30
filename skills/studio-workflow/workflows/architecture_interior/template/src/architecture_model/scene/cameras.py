"""Data-block camera and light helpers; project component chooses composition."""

import bpy
from mathutils import Vector
from architecture_model.blender.primitives import collection


def camera(spec, location, target, lens=26):
    c = collection("Presentation")
    data = bpy.data.cameras.new("PresentationCameraData")
    obj = bpy.data.objects.new("Camera_Interior", data)
    c.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (
        (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()
    )
    data.lens = lens
    data.clip_end = 200
    bpy.context.scene.camera = obj
    return obj


def area_light(name, location, target, power, size=3):
    c = bpy.data.collections.get("Presentation") or collection("Presentation")
    data = bpy.data.lights.new(name, "AREA")
    data.energy = power
    data.shape = "DISK"
    data.size = size
    obj = bpy.data.objects.new(name, data)
    c.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (
        (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()
    )
    return obj
