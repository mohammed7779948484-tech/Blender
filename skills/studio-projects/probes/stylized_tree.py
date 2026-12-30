import os
import sys
from pathlib import Path

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))

sys.path.insert(0, str(source / "blender"))
import tree_kit
import plant_kit

height = plant_kit.height(plant_kit.species("plane"))
crown = tree_kit.Spawn()
crown.clump((0, 0, height), radius=1.5, layers=3, angle=0.15)
crown.clump((0.2, 0, height), radius=1.5, layers=3, angle=0.25)
obj, removed = crown.finish("Plane")
assert len(obj.data.polygons) > 0 and removed > 0
print("STUDIO_OK", height, len(obj.data.polygons), removed)
