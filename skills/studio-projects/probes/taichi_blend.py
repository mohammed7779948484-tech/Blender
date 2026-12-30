"""Diagnose registration prerequisites without activating an obsolete bundle."""

from pathlib import Path
import importlib.util
import os
import sys

source = Path(os.environ["STUDIO_SOURCE"])
sys.path.insert(0, str(source))
assert "ptina" in (source / "taichi_blend/select_addons.py").read_text("utf-8")
if not importlib.util.find_spec("ptina"):
    raise ModuleNotFoundError("The Taichi Blend selector requires ptina")
print("STUDIO_OK prerequisite only: ptina import specification present")
