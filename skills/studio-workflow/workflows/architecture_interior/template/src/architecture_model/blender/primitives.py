"""Blender data API primitives and explicit, stage-owned collections."""

import bpy
import bmesh
from mathutils import Matrix

_active_stage = None


def begin(stage):
    global _active_stage
    _active_stage = stage
    name = "Stage_" + stage
    existing = bpy.data.collections.get(name)
    if existing:
        raise ValueError("Collection name already taken: " + name)
    root = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(root)
    return root


def collection(name):
    if not _active_stage:
        raise RuntimeError("Stage ownership is required before building objects")
    parent = bpy.data.collections["Stage_" + _active_stage]
    col = bpy.data.collections.new(name)
    parent.children.link(col)
    return col


def box(name, size, center, material=None, collection=None):
    sx, sy, sz = map(float, size)
    if min(sx, sy, sz) <= 0:
        raise ValueError("Nonpositive size for " + name)
    bm = bmesh.new()
    try:
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((sx, sy, sz, 1)))
        mesh = bpy.data.meshes.new(name + "_mesh")
        bm.to_mesh(mesh)
        mesh.update()
    finally:
        bm.free()
    obj = bpy.data.objects.new(name, mesh)
    (collection or bpy.data.collections["Stage_" + _active_stage]).objects.link(obj)
    obj.location = center
    obj["component"] = name.split("_")[0]
    obj["blskill_stage"] = _active_stage
    if material:
        mesh.materials.append(material)
    return obj
