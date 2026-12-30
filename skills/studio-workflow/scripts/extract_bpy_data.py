#!/usr/bin/env python3
"""Index architectural bpy.data collection methods from an installed fake-bpy-module-5.2 wheel."""

import argparse
import ast
import copy
import hashlib
import importlib.metadata
import json
from pathlib import Path
import sys
import warnings

from extract_stub_api import signature

ROOT = Path(__file__).resolve().parents[1]
COLLECTIONS = {
    "collections": "BlendDataCollections",
    "libraries": "BlendDataLibraries",
    "materials": "BlendDataMaterials",
    "meshes": "BlendDataMeshes",
    "node_groups": "BlendDataNodeTrees",
    "objects": "BlendDataObjects",
}
SOURCE = "bpy-stubs/types/__init__.pyi"


def build(stub_file, package_version):
    source = stub_file.read_text(encoding="utf-8")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        module = ast.parse(source, filename=SOURCE)
    classes = {
        node.name: node for node in module.body if isinstance(node, ast.ClassDef)
    }
    data = classes["BlendData"]
    symbols = {}
    for attr in data.body:
        if (
            isinstance(attr, ast.AnnAssign)
            and isinstance(attr.target, ast.Name)
            and attr.target.id in COLLECTIONS
        ):
            collection = attr.target.id
            name = f"bpy.data.{collection}"
            symbols[name] = {
                "kind": "collection",
                "type_hint": ast.unparse(attr.annotation),
                "source": SOURCE,
                "line": attr.lineno,
                "description": ast.get_docstring(data) or "",
            }
    for collection, class_name in COLLECTIONS.items():
        node = classes[class_name]
        for child in node.body:
            if not isinstance(
                child, (ast.FunctionDef, ast.AsyncFunctionDef)
            ) or child.name not in {"new", "new_from_object", "load", "remove"}:
                continue
            label = f"bpy.data.{collection}.{child.name}"
            arguments = copy.copy(child.args)
            arguments.args = (
                arguments.args[1:]
                if arguments.args and arguments.args[0].arg == "self"
                else arguments.args
            )
            rendered, parameters = signature(child.name, arguments, child.returns)
            symbols[label] = {
                "kind": "method",
                "class": f"bpy.types.{class_name}",
                "source": SOURCE,
                "line": child.lineno,
                "signature": rendered,
                "parameters": parameters,
                "returns": ast.unparse(child.returns) if child.returns else None,
                "docstring": ast.get_docstring(child, clean=True) or "",
            }
    if len(symbols) < 17:
        raise ValueError(
            "Expected Blender data collection methods are missing from this stub version"
        )
    symbols["bpy.data.libraries.load"]["runtime_caveat"] = (
        "Blender 5.2.2 returns a context manager for use with 'with', "
        "despite this version of the stub declaring -> None; checked in background mode."
    )
    return {
        "meta": {
            "domain": "bpy_data",
            "blender_series": "5.2",
            "stub_package": "fake-bpy-module-5.2",
            "stub_package_version": package_version,
            "source": SOURCE,
            "source_sha256": hashlib.sha256(stub_file.read_bytes()).hexdigest(),
            "symbol_count": len(symbols),
            "note": "Stub declarations; verify calls in Blender 5.2 runtime.",
        },
        "symbols": dict(sorted(symbols.items())),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--stubs-root",
        type=Path,
        help="Optional wheel extraction root; otherwise use installed pip package",
    )
    parser.add_argument(
        "--package-version",
        help="Version of an extracted wheel when --stubs-root is provided",
    )
    parser.add_argument(
        "--output", type=Path, default=ROOT / "data/stubs/bpy_data.json"
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Compare with saved dictionary without writing",
    )
    args = parser.parse_args()
    try:
        distribution = importlib.metadata.distribution("fake-bpy-module-5.2")
    except importlib.metadata.PackageNotFoundError:
        if not args.stubs_root:
            parser.error("Install fake-bpy-module-5.2 with pip or pass --stubs-root")
        distribution = None
    stub_file = (
        (args.stubs_root / SOURCE)
        if args.stubs_root
        else Path(distribution.locate_file(SOURCE))
    )
    if not stub_file.is_file():
        parser.error(f"Missing stub: {stub_file}")
    package_version = args.package_version or (
        distribution.version if distribution else "unknown"
    )
    content = (
        json.dumps(
            build(stub_file, package_version), ensure_ascii=False, separators=(",", ":")
        )
        + "\n"
    )
    if args.check:
        matches = (
            args.output.is_file() and args.output.read_text(encoding="utf-8") == content
        )
        print(f"{args.output}: {'up to date' if matches else 'STALE'}")
        return 0 if matches else 1
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(content, encoding="utf-8")
    print(f"{args.output}: {len(json.loads(content)['symbols'])} symbols")
    return 0


if __name__ == "__main__":
    sys.exit(main())
