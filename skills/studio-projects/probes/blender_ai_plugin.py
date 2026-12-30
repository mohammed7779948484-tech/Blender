import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
import runpy

script = root / "skills/blender-mcp-workflow/scripts/validate_asset.py"
result = runpy.run_path(
    str(script), init_globals={"ARGS": {"objects": ["Cube"], "tri_budget": 4}}
)["result"]
assert result["objects"]["Cube"]["tris"] == 12
assert result["objects"]["Cube"]["checks"]["tri_budget"]["status"] == "FAIL"
assert result["verdict"] == "FAIL"
print("STUDIO_OK", result["objects"]["Cube"]["tris"])
