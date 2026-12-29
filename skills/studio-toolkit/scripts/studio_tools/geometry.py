"""Small data API constructors. Dimensions in metres, Z up, +Y along the track."""

import bpy, bmesh, math
from mathutils import Vector


def collection(name):
    if name not in bpy.context.scene.collection.children:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
        return c
    return bpy.context.scene.collection.children[name]


def attach(name, data, location, group, parent=None, mat=None):
    ob = bpy.data.objects.new(name, data)
    collection(group).objects.link(ob)
    ob.parent = parent
    ob.location = location
    if mat:
        ob.data.materials.append(mat)
    return ob


def mesh(name, verts, faces, mat, group, parent=None, soft=False):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(data)
    bm.free()
    if soft:
        for f in data.polygons:
            f.use_smooth = True
    return attach(name, data, (0, 0, 0), group, parent, mat)


def box(name, xyz, size, mat, group="Architecture", radius=0.015, parent=None):
    if min(size) <= 0:
        raise ValueError(size)
    data = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=Vector(size), verts=list(bm.verts))
    bm.to_mesh(data)
    bm.free()
    ob = attach(name, data, xyz, group, parent, mat)
    if radius > 0:
        m = ob.modifiers.new("Edge break", "BEVEL")
        m.width = min(radius, min(size) * 0.49)
        m.segments = 4
        m.harden_normals = True
        ob.modifiers.new("Surface normals", "WEIGHTED_NORMAL")
    return ob


def cylinder(name, xyz, r, h, mat, group="Props", parent=None, axis="Z"):
    data = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=r, radius2=r, depth=h)
    bm.to_mesh(data)
    bm.free()
    ob = attach(name, data, xyz, group, parent, mat)
    if axis == "X":
        ob.rotation_euler.y = math.pi / 2
    if axis == "Y":
        ob.rotation_euler.x = math.pi / 2
    for f in data.polygons:
        f.use_smooth = len(f.vertices) == 4
    return ob


def label(text, xyz, size, mat, parent=None, group="Signs", side=False):
    font = bpy.data.curves.new("Lettering", "FONT")
    font.body = text
    font.align_x = "CENTER"
    font.align_y = "CENTER"
    font.size = size
    font.extrude = 0.002
    o = attach("Sign " + text, font, xyz, group, parent, mat)
    o.rotation_euler = (math.pi / 2, 0, math.pi / 2 if side else 0)
    return o
