"""One catalogue of audited capabilities. Archive observations do not imply local availability."""

import json, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def state():
    return Path(
        os.environ.get(
            "STUDIO_HOME",
            Path(os.environ.get("LOCALAPPDATA", Path.home() / ".local/share"))
            / "BlenderAIStudio",
        )
    )


def rows():
    return sorted(
        [
            entry
            for path in sorted((ROOT / "catalog").glob("*.json"))
            for entry in json.loads(path.read_text(encoding="utf-8"))
            if entry.get("access") == "no-charge"
        ],
        key=lambda t: t["row"],
    )


def pick(key):
    found = [
        t
        for t in rows()
        if str(t["row"]) == str(key) or t["name"].casefold() == str(key).casefold()
    ]
    if len(found) != 1:
        raise ValueError(f"No unique entry for {key!r}")
    return found[0]


def output(value):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(value, ensure_ascii=False, indent=2))


def libs():
    path = os.getenv("STUDIO_LIBS")
    if not path:
        import bpy

        path = state() / (
            "libs-%s.%s-py%s%s" % (*bpy.app.version[:2], *sys.version_info[:2])
        )
    if Path(path).is_dir() and str(path) not in sys.path:
        sys.path.append(str(path))
    return Path(path)
