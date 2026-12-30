import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
import bpy

base = root / "skills/dcc/blender"
sys.path.insert(0, str(base / "scenario-blender-lighting-rendering/scripts"))
import bx_light

obj = bpy.context.active_object
bx_light.three_point(obj, cam=bpy.context.scene.camera)
lamps = [
    o
    for o in bpy.context.scene.objects
    if o.type == "LIGHT" and o.name.startswith("BX_")
]
assert len(lamps) == 3 and all(o.data.energy > 0 for o in lamps)
report = bx_light.light_report(target=obj, lights=lamps)
assert {row["name"] for row in report["lights"]} == {lamp.name for lamp in lamps}
print("STUDIO_OK", [o.name for o in lamps])
