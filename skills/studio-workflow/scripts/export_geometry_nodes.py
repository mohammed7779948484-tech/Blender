"""Index geometry node sockets from the running Blender build in background mode.

blender -b --factory-startup --python-exit-code 1 --python export_geometry_nodes.py -- [--output FILE|--check]
"""

import argparse
import json
from pathlib import Path
import sys


def main():
    import bpy

    if not bpy.app.background:
        raise RuntimeError("Run in background mode (-b)")
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(description=__doc__)
    version = "_".join(map(str, bpy.app.version))
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parents[1]
        / f"data/runtime/geometry_nodes_{version}.json",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Fail if the saved index differs from the live Blender build",
    )
    options = parser.parse_args(argv)
    tree = bpy.data.node_groups.new("__architecture_socket_scan__", "GeometryNodeTree")
    symbols = {}
    skipped = []
    try:
        for name in sorted(dir(bpy.types)):
            if not name.startswith("GeometryNode"):
                continue
            try:
                node = tree.nodes.new(name)
            except (RuntimeError, TypeError, ValueError):
                skipped.append(name)
                continue
            try:
                symbols[f"bpy.types.{name}"] = {
                    "kind": "geometry_node",
                    "node_idname": node.bl_idname,
                    "inputs": [
                        {
                            "index": i,
                            "name": s.name,
                            "identifier": s.identifier,
                            "socket_type": s.bl_idname,
                            "enabled": bool(s.enabled),
                        }
                        for i, s in enumerate(node.inputs)
                    ],
                    "outputs": [
                        {
                            "index": i,
                            "name": s.name,
                            "identifier": s.identifier,
                            "socket_type": s.bl_idname,
                            "enabled": bool(s.enabled),
                        }
                        for i, s in enumerate(node.outputs)
                    ],
                }
            finally:
                tree.nodes.remove(node)
    finally:
        bpy.data.node_groups.remove(tree)
    payload = {
        "meta": {
            "domain": "geometry_nodes",
            "blender_version": bpy.app.version_string,
            "node_count": len(symbols),
            "skipped": skipped,
            "note": "Sockets observed in default node configuration only; enum settings can change sockets.",
        },
        "symbols": symbols,
    }
    content = (
        json.dumps(payload, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        + "\n"
    )
    if options.check:
        matches = (
            options.output.is_file()
            and options.output.read_text(encoding="utf-8") == content
        )
        print(
            f"{options.output}: {'up to date' if matches else 'STALE'} ({len(symbols)} nodes)"
        )
        return 0 if matches else 1
    options.output.parent.mkdir(parents=True, exist_ok=True)
    options.output.write_text(content, encoding="utf-8")
    print(f"{options.output}: {len(symbols)} nodes; {len(skipped)} unavailable classes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
