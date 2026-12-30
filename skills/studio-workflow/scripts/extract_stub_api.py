#!/usr/bin/env python3
"""Extract searchable Blender API dictionaries from fake-bpy-module 5.2 .pyi stubs."""

import argparse
import ast
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PINNED_REVISION = "eea267aaca080e05114e2b8158ae9831db274c52"

TARGETS = {
    "bmesh": [
        "bmesh-stubs/__init__.pyi",
        "bmesh-stubs/geometry/__init__.pyi",
        "bmesh-stubs/ops/__init__.pyi",
        "bmesh-stubs/types/__init__.pyi",
        "bmesh-stubs/utils/__init__.pyi",
    ],
    "mathutils": [
        "mathutils-stubs/__init__.pyi",
        "mathutils-stubs/geometry/__init__.pyi",
        "mathutils-stubs/bvhtree/__init__.pyi",
        "mathutils-stubs/kdtree/__init__.pyi",
    ],
}


def expression(node):
    return ast.unparse(node) if node is not None else None


def params(args):
    out = []
    positional = args.posonlyargs + args.args
    defaults = [None] * (len(positional) - len(args.defaults)) + list(args.defaults)
    for i, (arg, default) in enumerate(zip(positional, defaults)):
        out.append(
            {
                "name": arg.arg,
                "kind": "positional_only"
                if i < len(args.posonlyargs)
                else "positional_or_keyword",
                "type_hint": expression(arg.annotation),
                "default": expression(default),
            }
        )
    if args.vararg:
        out.append(
            {
                "name": args.vararg.arg,
                "kind": "var_positional",
                "type_hint": expression(args.vararg.annotation),
                "default": None,
            }
        )
    for arg, default in zip(args.kwonlyargs, args.kw_defaults):
        out.append(
            {
                "name": arg.arg,
                "kind": "keyword_only",
                "type_hint": expression(arg.annotation),
                "default": expression(default),
            }
        )
    if args.kwarg:
        out.append(
            {
                "name": args.kwarg.arg,
                "kind": "var_keyword",
                "type_hint": expression(args.kwarg.annotation),
                "default": None,
            }
        )
    return out


def signature(name, arguments, result):
    entries = params(arguments)
    rendered = []
    posonly_count = sum(p["kind"] == "positional_only" for p in entries)
    added_star = False
    for i, p in enumerate(entries):
        if p["kind"] == "keyword_only" and not added_star:
            rendered.append("*")
            added_star = True
        prefix = (
            "*"
            if p["kind"] == "var_positional"
            else "**"
            if p["kind"] == "var_keyword"
            else ""
        )
        part = prefix + p["name"]
        if p["type_hint"]:
            part += ": " + p["type_hint"]
        if p["default"] is not None:
            part += " = " + p["default"]
        rendered.append(part)
        if i + 1 == posonly_count:
            rendered.append("/")
        if p["kind"] == "var_positional":
            added_star = True
    text = f"{name}({', '.join(rendered)})"
    if result is not None:
        text += " -> " + expression(result)
    return text, entries


def attribute_nodes(body):
    attrs = {}
    for i, node in enumerate(body):
        if not isinstance(node, ast.AnnAssign) or not isinstance(node.target, ast.Name):
            continue
        doc = ""
        if (
            i + 1 < len(body)
            and isinstance(body[i + 1], ast.Expr)
            and isinstance(body[i + 1].value, ast.Constant)
            and isinstance(body[i + 1].value.value, str)
        ):
            doc = body[i + 1].value.value.strip()
        attrs[node.target.id] = {
            "type_hint": expression(node.annotation),
            "default": expression(node.value),
            "docstring": doc,
        }
    return attrs


def add_function(symbols, node, qualified, module, path, kind):
    sig, arguments = signature(node.name, node.args, node.returns)
    entry = symbols.setdefault(
        qualified,
        {
            "kind": kind,
            "module": module,
            "source": path,
            "line": node.lineno,
            "signatures": [],
        },
    )
    entry["signatures"].append(
        {
            "signature": sig,
            "parameters": arguments,
            "returns": expression(node.returns),
            "decorators": [expression(d) for d in node.decorator_list],
            "docstring": ast.get_docstring(node, clean=True) or "",
        }
    )


def process_file(source_root, relative, symbols):
    source = (source_root / relative).read_text(encoding="utf-8")
    # Some upstream stub docstrings contain invalid escape sequences; AST parsing
    # still succeeds, and these are not warnings about executable skill code.
    import warnings

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        tree = ast.parse(source, filename=relative)
    bits = Path(relative).parts
    module = bits[0].replace("-stubs", "") + (
        "." + ".".join(bits[1:-1]) if len(bits) > 2 else ""
    )
    if module.endswith(".__init__"):
        module = module.removesuffix(".__init__")
    # Only root Vector and Matrix are needed. Other mathutils submodules are explicit targets.
    root_mathutils = relative == "mathutils-stubs/__init__.pyi"
    for node in tree.body:
        if (
            isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            and not root_mathutils
        ):
            add_function(
                symbols, node, f"{module}.{node.name}", module, relative, "function"
            )
        elif isinstance(node, ast.ClassDef):
            if root_mathutils and node.name not in {"Vector", "Matrix"}:
                continue
            qualified = f"{module}.{node.name}"
            symbols[qualified] = {
                "kind": "class",
                "module": module,
                "source": relative,
                "line": node.lineno,
                "bases": [expression(b) for b in node.bases],
                "docstring": ast.get_docstring(node, clean=True) or "",
                "attributes": attribute_nodes(node.body),
            }
            for child in node.body:
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    add_function(
                        symbols,
                        child,
                        f"{qualified}.{child.name}",
                        module,
                        relative,
                        "method",
                    )
    return len(source.encode("utf-8"))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--stubs-root",
        type=Path,
        default=ROOT / "data/stubs/source",
        help="Bundled .pyi or extracted fake-bpy-module-5.2 wheel directory",
    )
    ap.add_argument("--output-dir", type=Path, default=ROOT / "data/stubs")
    ap.add_argument("--package-version", default="5.2-20260730")
    ap.add_argument(
        "--source-revision",
        default=PINNED_REVISION,
        help="fake-bpy-module Git revision",
    )
    ap.add_argument(
        "--check",
        action="store_true",
        help="Compare regenerated dictionaries with committed files without changing them",
    )
    args = ap.parse_args()
    if not args.check:
        args.output_dir.mkdir(parents=True, exist_ok=True)
    stale = False
    for domain, paths in TARGETS.items():
        symbols = {}
        sources = {}
        for relative in paths:
            file = args.stubs_root / relative
            if not file.is_file():
                ap.error(f"Missing .pyi: {file}")
            process_file(args.stubs_root, relative, symbols)
            sources[relative] = hashlib.sha256(file.read_bytes()).hexdigest()
        payload = {
            "meta": {
                "domain": domain,
                "blender_series": "5.2",
                "stub_package": "fake-bpy-module-5.2",
                "stub_package_version": args.package_version,
                "source_revision": args.source_revision,
                "symbol_count": len(symbols),
                "sources_sha256": sources,
                "note": "Generated stubs are an API lookup aid. Verify behavior against the installed Blender runtime.",
            },
            "symbols": dict(sorted(symbols.items())),
        }
        target = args.output_dir / f"{domain}.json"
        serialized = (
            json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n"
        )
        if args.check:
            matches = (
                target.is_file() and target.read_text(encoding="utf-8") == serialized
            )
            stale |= not matches
            print(
                f"{target}: {'up to date' if matches else 'STALE'} ({len(symbols)} symbols)"
            )
        else:
            target.write_text(serialized, encoding="utf-8")
            print(f"{target}: {len(symbols)} symbols, {target.stat().st_size} bytes")
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main())
