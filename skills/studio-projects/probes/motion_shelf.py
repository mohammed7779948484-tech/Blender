import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
import json

records = json.loads((root / "skills.json").read_text(encoding="utf-8"))
matches = [entry for entry in records if "blender" in entry["kind"].casefold()]
assert matches and all(item["name"] and item["links"] for item in matches)
print("STUDIO_OK", len(records), len(matches))
