from pathlib import Path
import os
import sys

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True

import bpy

assert (source / "skills/blender-physics-simulation/SKILL.md").is_file()
obj = bpy.context.object
mod = obj.modifiers.new(name="Domain", type="FLUID")
mod.fluid_type = "DOMAIN"
bpy.context.view_layer.update()
domain = mod.domain_settings
domain.domain_type = "LIQUID"
domain.resolution_max = 32
domain.cache_directory = str(Path.cwd() / "cache")
assert domain.domain_type == "LIQUID" and domain.resolution_max == 32
print("STUDIO_OK", domain.domain_type, domain.resolution_max)
