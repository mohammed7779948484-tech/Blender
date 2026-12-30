from pathlib import Path
import os
import sys

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True

import bpy

base = source / "claude_blender"
sys.path.insert(0, str(base / "blender_addon" / "core"))
sys.path.insert(0, str(base / "claude_blender_mcp"))
from scene_utils import SceneSerializer
from snapshots import diff_states

scene = bpy.context.scene
reader = SceneSerializer()
before = reader.scene_state()
bpy.data.objects["Cube"].location.y = 5
scene.render.resolution_y = 600
bpy.ops.mesh.primitive_cone_add()
after = reader.scene_state()
diff = diff_states(before, after)
assert "Cone" in diff["added"] and "Cube" in diff["changed"] and diff["scene"]
print("STUDIO_OK", diff)
