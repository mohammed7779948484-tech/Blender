"""Check the legacy builder API before loading any dependency installer."""

from pathlib import Path
import os
import bpy

source = Path(os.environ["STUDIO_SOURCE"])
gui = source / "kk_bullet_constraints_builder/gui_buttons.py"
assert "bpy.data.groups" in gui.read_text("utf-8")
if not hasattr(bpy.data, "groups"):
    raise RuntimeError("The legacy constraint builder requires bpy.data.groups")
print("STUDIO_OK prerequisite only: legacy group API present")
