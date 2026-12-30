import os
import sys
from pathlib import Path

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))
import bpy

import umodel_tools
from umodel_tools.materials import rules

umodel_tools.register()
generic = rules.load_rule_set(rules.default_rule_path("generic"))
assert generic.resolve("D", "T_Example_01").name == "diffuse"
assert "import_unreal_map" in dir(bpy.ops.umodel_tools)
umodel_tools.unregister()
print("STUDIO_OK", "diffuse")
