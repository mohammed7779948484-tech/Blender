import bpy


def material(name, color=(0.55, 0.55, 0.55), roughness=0.38, metallic=0, emission=0):
    """Linear RGB. Reuse an existing named swatch without changing approved assets."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    for key, value in [
        ("Base Color", (*color, 1)),
        ("Roughness", roughness),
        ("Metallic", metallic),
        ("Emission Color", (*color, 1)),
        ("Emission Strength", emission),
    ]:
        shader.inputs[key].default_value = value
    return mat


def paint(object_name, **kwargs):
    mat = material(**kwargs)
    ob = bpy.context.scene.objects[object_name]
    if ob.data.users > 1:
        ob.data = ob.data.copy()
    if ob.data.materials:
        ob.data.materials[0] = mat
    else:
        ob.data.materials.append(mat)
    return ob
