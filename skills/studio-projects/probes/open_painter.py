import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(root / "src"))
import bpy
import open_painter
from open_painter import api
from open_painter.core import texture_set_manager
from open_painter.evaluation.evaluator import LayerEvaluator

open_painter.register()
try:
    scene = bpy.context.scene
    textures = texture_set_manager.create(scene, "Enamel", 512)
    texture_set_manager.assign(scene, textures, bpy.context.active_object)
    textures.preview_backend = "CPU"
    recipe = {
        "name": "Enamel",
        "layers": [
            {
                "name": "Pigment",
                "color": [0.2, 0.1, 0.6],
                "roughness": 0.4,
                "metallic": 0.0,
                "scale": 7,
                "detail": 0.2,
            }
        ],
    }
    api.apply_recipe(textures, recipe)
    LayerEvaluator(scene).evaluate_texture_set(textures.id)
    assert any(layer.name == "Pigment" for layer in textures.layers)
    count = len(textures.layers)
    try:
        api.apply_recipe(textures, dict(recipe, invalid=True))
    except ValueError:
        pass
    else:
        raise AssertionError("Unexpected recipe field accepted")
    assert len(textures.layers) == count
finally:
    open_painter.unregister()
print("STUDIO_OK", count)
