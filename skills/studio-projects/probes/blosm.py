import os
import sys
from pathlib import Path

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))
import bpy

import tempfile
import shutil
import addon_utils

with tempfile.TemporaryDirectory() as work:
    package = Path(work) / "blosm"
    shutil.copytree(
        source, package, ignore=shutil.ignore_patterns(".git", "__pycache__")
    )
    sys.path.insert(0, work)
    module = addon_utils.enable("blosm", default_set=True)
    assert module is not None
    bpy.context.preferences.addons["blosm"].preferences.dataDir = work
    osm = Path(work) / "fixture.osm"
    osm.write_text(
        """<osm version="0.6">
<node id="1" lat="50.0" lon="4.0"/>
<node id="2" lat="50.0" lon="4.0002"/>
<node id="3" lat="50.0001" lon="4.0002"/>
<node id="4" lat="50.0001" lon="4.0"/>
<way id="5"><nd ref="1"/><nd ref="2"/><nd ref="3"/><nd ref="4"/><nd ref="1"/>
<tag k="building" v="yes"/><tag k="height" v="12"/></way></osm>""",
        encoding="utf-8",
    )
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    scene = bpy.context.scene
    cfg = scene.blosm
    cfg.progressiveImport = False
    cfg.dataType = "osm"
    cfg.osmSource = "file"
    cfg.osmFilepath = str(osm)
    cfg.mode = "3Dsimple"
    cfg.loadMissingMembers = False
    cfg.buildings = True
    cfg.water = cfg.forests = cfg.vegetation = cfg.highways = cfg.railways = False
    module.gui.addDefaultLevels()
    assert bpy.ops.blosm.import_data() == {"FINISHED"}
    bpy.context.view_layer.update()
    buildings = [
        obj for obj in scene.objects if obj.type == "MESH" and obj.data.polygons
    ]
    assert buildings and abs(buildings[0].dimensions.z - 12) < 0.01
    print("STUDIO_OK", len(buildings), list(buildings[0].dimensions))
