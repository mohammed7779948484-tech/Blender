"""Per-project wheel directories. Leave the host and Blender environments intact."""

import hashlib
import json
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile

from snapshots import cache, digest, verify


def dependencies(item, python=None):
    wheels = item.get("wheels")
    if not wheels or not all(
        re.fullmatch(r"[a-zA-Z0-9._-]+==[a-zA-Z0-9.+_-]+", s) for s in wheels
    ):
        raise ValueError(
            "No compatible pinned wheel plan. Follow the documented setup."
        )
    if item["runtime"] == "blender":
        abi = "3.13"
    elif python:
        abi = subprocess.check_output(
            [
                str(python.absolute()),
                "-I",
                "-c",
                "import sys; print('%d.%d' % sys.version_info[:2])",
            ],
            text=True,
            timeout=10,
        ).strip()
    else:
        abi = "%d.%d" % sys.version_info[:2]
    version = hashlib.sha256(json.dumps(wheels).encode()).hexdigest()[:12]
    base = (
        cache().parent
        / "wheels"
        / item["id"]
        / f"{sys.platform}-{platform.machine()}-{abi}-{version}"
    )
    lib = base / "modules"
    if base.exists():
        return verify(json.loads((base / "receipt.json").read_text("utf-8")), lib)
    uv = shutil.which("uv")
    if not uv:
        raise ValueError("Install uv or supply an isolated --library directory")
    base.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=base.parent) as temp:
        target = Path(temp) / "build"
        modules = target / "modules"
        cmd = [
            uv,
            "--no-config",
            "pip",
            "install",
            "--target",
            str(modules),
            "--link-mode",
            "copy",
            "--only-binary",
            ":all:",
            "--python-version",
            abi,
            *wheels,
        ]
        result = subprocess.run(
            cmd, capture_output=True, text=True, errors="replace", timeout=600
        )
        if result.returncode:
            raise ValueError("Wheel resolution failed. " + result.stderr[-1100:])
        (target / "receipt.json").write_text(
            json.dumps(digest(modules)), encoding="utf-8"
        )
        target.rename(base)
    return lib
