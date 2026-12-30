from pathlib import Path
import os
import sys

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True

import yaml

paths = sorted((source / "data" / "sections" / "add-ons").rglob("*.yaml"))

rows = []
for path in paths:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    rows.extend(data.get("entries", []))

approved = {
    "molecular": "https://github.com/u3dreal/molecular-plus",
    "cell-fracture": "https://extensions.blender.org/add-ons/cell-fracture/",
}
hits = {
    r["id"]: r["url"] for r in rows
    if r.get("id") in approved
    and r.get("url") == approved[r["id"]]
    and "physics" in r.get("tags", [])
    and not r.get("market")
}
assert hits == approved
print("STUDIO_OK", *sorted(hits))
