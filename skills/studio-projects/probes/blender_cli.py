import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
import subprocess
import json
import bpy

output = subprocess.check_output(
    [
        "node",
        str(root / "blender-cli"),
        "doctor",
        "--blender",
        bpy.app.binary_path,
        "--factory-startup",
    ],
    timeout=45,
)
data = json.loads(output)
assert data and ".".join(map(str, bpy.app.version)) in output.decode("utf-8")
assert data["ok"] and data["headless_ok"] and data["factory_startup"]
print("STUDIO_OK", list(data))
