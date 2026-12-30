import os
import sys
from pathlib import Path

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))
import bpy

import fieldwork
from fieldwork import core

fieldwork.register()
groups = core.build()
assert len(groups) == 54
mat = bpy.data.materials.new("Stone")
mat.use_nodes = True
tree = mat.node_tree
group = tree.nodes.new("ShaderNodeGroup")
group.node_tree = next(x for x in groups if x.name.endswith("Marble"))
coords = tree.nodes.new("ShaderNodeTexCoord")
tree.links.new(coords.outputs["Generated"], group.inputs["Vector"])
tree.links.new(
    group.outputs["Color"], tree.nodes["Principled BSDF"].inputs["Base Color"]
)
assert group.outputs["Color"].is_linked
fieldwork.unregister()
import tempfile

bpy.data.objects["Cube"].data.materials.clear()
bpy.data.objects["Cube"].data.materials.append(mat)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 2
scene.cycles.use_denoising = False
scene.render.resolution_percentage = 100
scene.render.resolution_x = scene.render.resolution_y = 96
scene.render.image_settings.file_format = "PNG"
with tempfile.TemporaryDirectory() as work:
    path = Path(work) / "marble.png"
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    pixels = bpy.data.images.load(str(path)).pixels[:]
    assert len(pixels) == 96 * 96 * 4 and max(pixels[::4]) - min(pixels[::4]) > 0.1
    print("STUDIO_OK", len(groups), len(tree.links), path.stat().st_size)
