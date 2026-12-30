"""Maintenance-only one-time Blender 5.2 core RNA and method extraction."""

import bpy, json, pathlib, math, sys, argparse

if not bpy.app.background:
    raise RuntimeError("Background Blender required")
ROOT = pathlib.Path(__file__).resolve().parents[1]


def safe(x):
    if isinstance(x, float) and not math.isfinite(x):
        return str(x)
    if isinstance(x, (str, int, float, bool)) or x is None:
        return x
    if isinstance(x, (tuple, list)):
        return [safe(v) for v in x]
    try:
        return [safe(v) for v in x]
    except (TypeError, ValueError):
        pass
    return str(x)


def prop(p):
    d = {
        "type": p.type,
        "description": p.description or "",
        "subtype": getattr(p, "subtype", "NONE"),
        "unit": getattr(p, "unit", "NONE"),
        "required": bool(getattr(p, "is_required", False)),
        "is_output": bool(getattr(p, "is_output", False)),
    }
    try:
        d["default"] = safe(p.default_array if p.is_array else p.default)
    except Exception:
        pass
    for key in ("min", "max", "soft_min", "soft_max"):
        try:
            if p.type in ("INT", "FLOAT"):
                d[key] = safe(getattr(p, key))
        except Exception:
            pass
    try:
        if p.type == "ENUM":
            d["enum_items"] = [
                {
                    "identifier": i.identifier,
                    "name": i.name,
                    "description": i.description,
                    "value": i.value,
                }
                for i in p.enum_items
            ]
    except Exception:
        pass
    return d


out = {
    "meta": {
        "blender_version": bpy.app.version_string,
        "method": "Blender background RNA + C-function docstrings",
    },
    "symbols": {},
}
for category in dir(bpy.ops):
    if category.startswith("_"):
        continue
    mod = getattr(bpy.ops, category)
    for name in dir(mod):
        if name.startswith("_"):
            continue
        try:
            op = getattr(mod, name)
            rna = op.get_rna_type()
            key = f"bpy.ops.{category}.{name}"
            out["symbols"][key] = {
                "kind": "operator",
                "name": rna.name or name,
                "description": rna.description or "",
                "parameters": {
                    p.identifier: prop(p)
                    for p in rna.properties
                    if p.identifier != "rna_type"
                },
            }
        except Exception:
            continue
TYPES = (
    "Object",
    "Mesh",
    "Material",
    "Collection",
    "Scene",
    "Camera",
    "Light",
    "Curve",
    "Modifier",
    "BooleanModifier",
    "ArrayModifier",
    "BevelModifier",
    "SolidifyModifier",
    "NodesModifier",
    "NodeTree",
    "Node",
    "MeshVertex",
    "MeshPolygon",
    "MeshEdge",
    "Image",
    "World",
    "Armature",
    "Depsgraph",
    "ViewLayer",
    "Text",
    "RenderSettings",
    "ID",
    "BlendData",
    "BlendDataLibraries",
    "BlendDataObjects",
    "BlendDataMeshes",
    "BlendDataMaterials",
)
for typ in TYPES:
    cls = getattr(bpy.types, typ, None)
    if cls is None:
        continue
    try:
        props = cls.bl_rna.properties
    except Exception:
        props = []
    for p in props:
        if p.identifier == "rna_type":
            continue
        out["symbols"][f"bpy.types.{typ}.{p.identifier}"] = {
            "kind": "rna_property",
            "name": p.name,
            "description": p.description or "",
            **prop(p),
        }
    try:
        functions = cls.bl_rna.functions
    except Exception:
        functions = []
    for fn in functions:
        params = {p.identifier: prop(p) for p in fn.parameters}
        out["symbols"][f"bpy.types.{typ}.{fn.identifier}"] = {
            "kind": "method",
            "name": fn.identifier,
            "description": fn.description or "",
            "signature": f"{typ}.{fn.identifier}("
            + ", ".join(
                p.identifier
                for p in fn.parameters
                if not getattr(p, "is_output", False)
            )
            + ")",
            "parameters": params,
        }
    for attr in dir(cls):
        if attr.startswith("_"):
            continue
        try:
            value = getattr(cls, attr)
        except Exception:
            continue
        if not callable(value):
            continue
        if f"bpy.types.{typ}.{attr}" in out["symbols"]:
            continue
        doc = getattr(value, "__doc__", None)
        if not doc:
            continue
        out["symbols"][f"bpy.types.{typ}.{attr}"] = {
            "kind": "method",
            "name": attr,
            "signature": doc.splitlines()[0][:400],
            "description": doc[:1300],
        }
parser = argparse.ArgumentParser()
parser.add_argument("--output", type=pathlib.Path, required=True)
path = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :]).output
path.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
print("CORE_RECORDS", len(out["symbols"]), "BYTES", path.stat().st_size)
