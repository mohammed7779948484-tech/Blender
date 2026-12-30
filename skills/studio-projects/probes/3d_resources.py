from pathlib import Path
import os
import sys

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True

import yaml

paths = sorted((source / "data" / "01-assets").rglob("*.yml"))

rows = []
for path in paths:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    rows.extend(data.get("entries", []))

sample = "https://www.openvdb.org/download/"
hits = [
    r for r in rows
    if r.get("url") == sample
    and r.get("pricing") == "Free"
    and r.get("license") == "Free"
]
assert len(hits) == 1
print("STUDIO_OK", len(hits), "OpenVDB sample collection")
