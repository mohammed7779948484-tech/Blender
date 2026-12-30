"""Look up Blender calls locally. No scene, project, add-on import or network access."""

import argparse
import hashlib
import json
from pathlib import Path
from api_terms import expanded, tokens
from catalogue import output, pick

DATA = Path(__file__).resolve().parents[1] / "references/api"
INDEX = json.loads((DATA / "provenance.json").read_text(encoding="utf-8"))["indices"]
LINKS = {
    "extra_objects": 131,
    "extra_curves": 132,
    "boltfactory": 137,
    "bool_tool": 58,
    "cad_sketcher": 55,
    "measureit": 138,
}
TERMS = {
    "bpy.ops.object.light_add": "مصباح إضاءة lamp light source",
    "bpy.types.Camera.lens": "البعد البؤري عدسة كاميرا focal length",
    "bpy.ops.mesh.primitive_cube_add": "مكعب cube",
    "bpy.ops.mesh.primitive_uv_sphere_add": "كرة sphere",
    "bpy.ops.mesh.primitive_torus_add": "حلقة torus",
    "bpy.types.GeometryNodeInstanceOnPoints": "توزيع عناصر على نقاط instance objects on points",
    "object.boolean_auto_difference": "فتحة جدار cut opening in wall boolean difference",
    "bpy.types.BooleanModifier.operation": "فتحة جدار wall opening boolean",
    "bmesh.ops.bevel": "شطف حواف edge bevel",
}


def records(source):
    entry = INDEX[source]
    blob = (DATA / entry["path"]).read_bytes()
    if hashlib.sha256(blob).hexdigest() != entry["sha256"]:
        raise ValueError(f"Index integrity check failed for {source}")
    db = json.loads(blob)
    items = db.get("symbols", db.get("operators"))
    if len(items) != entry["count"]:
        raise ValueError(f"Incomplete index for {source}")
    return items


def origin(src):
    if src in LINKS:
        row = pick(LINKS[src])
        return dict(
            version="5.2.2 historical registration",
            toolkit_row=row["row"],
            tool=row["name"],
            route=row["route"],
            local="unknown",
        )
    if src in ("bpy_core", "geometry_nodes"):
        return dict(version="5.2.6 LTS runtime")
    return dict(version="fake-bpy-module 5.2 static declarations")


def lookup(a):
    sources = [a.source] if a.source else INDEX
    if a.check:
        return {s: len(records(s)) for s in sources}
    if a.symbol:
        for src in sources:
            table = records(src)
            key = a.symbol.removeprefix("bpy.ops.") if src in LINKS else a.symbol
            if key not in table:
                continue
            item = table[key]
            if a.parameter:
                params = item.get("parameters", {})
                if not isinstance(params, dict) or a.parameter not in params:
                    raise ValueError(
                        "Parameter not indexed for this symbol. Check the full signature."
                    )
                item = {"parameter": a.parameter, "property": params[a.parameter]}
            return {"symbol": key, "source": src, **origin(src), "details": item}
        raise ValueError(
            "Symbol absent from the selected index. Check the installed Blender build."
        )
    words = expanded(a.search)
    if not words:
        raise ValueError("Provide specific terms or an exact symbol")
    result = []
    actual = set(tokens(a.search))
    for src in sources:
        for key, item in records(src).items():
            text = " ".join(
                (
                    key,
                    str(item.get("bl_label") or item.get("name") or ""),
                    TERMS.get(key, ""),
                )
            )
            direct = set(tokens(text))
            matched = direct & words
            if not matched:
                continue
            score = (
                len(actual & direct) * 5
                + len(matched)
                + int(a.search.casefold() in text.casefold()) * 6
            )
            result.append((-score, len(direct), key, src))
    return [
        dict(symbol=key, source=src, **origin(src))
        for _, _, key, src in sorted(result)[: a.limit]
    ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    q = parser.add_mutually_exclusive_group(required=True)
    q.add_argument("--check", action="store_true")
    q.add_argument("--symbol")
    q.add_argument("--search")
    parser.add_argument("--source", choices=INDEX)
    parser.add_argument("--parameter")
    parser.add_argument("--limit", type=int, default=5, choices=range(1, 26))
    a = parser.parse_args()
    if a.parameter and not a.symbol:
        parser.error("--parameter needs --symbol")
    try:
        output(lookup(a))
    except (ValueError, OSError) as exc:
        output({"error": str(exc)})
        raise SystemExit(1)
