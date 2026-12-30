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

hits = [r for r in rows if "physics" in r.get("tags", []) and r.get("url")]

assert hits and hits[0]["url"].startswith("http")
print("STUDIO_OK", len(rows), len(hits))
