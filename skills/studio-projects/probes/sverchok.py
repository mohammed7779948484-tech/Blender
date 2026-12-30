import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
import tempfile
import shutil
import bpy
import addon_utils

with tempfile.TemporaryDirectory() as tmp:
    shutil.copytree(root, Path(tmp) / "sverchok", ignore=shutil.ignore_patterns(".git"))
    sys.path.insert(0, tmp)
    addon = addon_utils.enable("sverchok", default_set=True)
    assert addon is not None
    from sverchok.utils.geom import circle_by_three_points

    arc = circle_by_three_points((3, 0, 0), (0, 3, 0), (-3, 0, 0))
    assert abs(arc.radius - 3.0) < 1e-5
    assert max(abs(c) for c in arc.center) < 1e-5
    tree = bpy.data.node_groups.new("StudioBox", "SverchCustomTreeType")
    node = tree.nodes.new("SvBoxNodeMk2")
    sockets = [socket.name for socket in node.outputs]
    assert sockets == ["Vers", "Edgs", "Pols"]
    bpy.data.node_groups.remove(tree)
    addon_utils.disable("sverchok", default_set=True)
    print("STUDIO_OK", arc.radius, sockets)
