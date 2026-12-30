"""Verify the Cycles property required by the legacy snow operator."""

from pathlib import Path
import os
import bpy

source = Path(os.environ["STUDIO_SOURCE"])
assert "snow.cycles.use_adaptive_subdivision" in (source / "__snow_gen__.py").read_text(
    "utf-8"
)
if not hasattr(bpy.context.object.cycles, "use_adaptive_subdivision"):
    raise RuntimeError(
        "The snow operator requires CyclesObjectSettings.use_adaptive_subdivision"
    )
print("STUDIO_OK prerequisite only: Cycles subdivision property present")
