import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
import json

records = json.loads((root / "skills.json").read_text(encoding="utf-8"))
approved = {
    "https://github.com/arjun988/blender-skills",
    "https://github.com/HoldMyBeer-gg/blenderwright",
    "https://github.com/minihellboy/claude-blender",
}
matches = {
    r["links"]["On GitHub"] for r in records
    if "blender" in r["kind"].casefold()
    and r.get("name")
    and r["links"].get("On GitHub") in approved
}
assert matches == approved
print("STUDIO_OK", len(matches), "reviewed local references")
