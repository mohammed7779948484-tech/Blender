import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(root / "scripts"))
from citycamera import safe_street_point

block = {"footprint": [(-1, -1), (-1, 1), (1, 1), (1, -1)]}
road = {"path": [(-6, 2), (6, 2)]}
scene = {"buildings": [block], "roads": [road]}
point, moved = safe_street_point(scene)
assert moved and point == (0, 2)
assert safe_street_point(scene, *point) == (point, False)
import bpy
import json
from tempfile import TemporaryDirectory
from blocks_build import build_from_scene

block.update(height=9, name="TestBlock", osm_id="fixture")
with TemporaryDirectory() as tmp:
    path = Path(tmp) / "scene.json"
    path.write_text(json.dumps(scene), encoding="utf-8")
    build_from_scene(str(path), tmp, "pilot")
    saved = next(Path(tmp).glob("*.blend"))
    assert bpy.ops.wm.open_mainfile(
        filepath=str(saved), load_ui=False, use_scripts=False
    ) == {"FINISHED"}
    buildings = list(bpy.data.collections["BLK_03_BUILDINGS"].all_objects)
    assert any(o.type == "MESH" and len(o.data.polygons) for o in buildings)
print("STUDIO_OK", point, len(buildings))
