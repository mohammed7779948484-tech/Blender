"""One compact lookup over existing verified schemas, with semantic tool routing."""

from functools import lru_cache
from .common import ROOT, read, response, error
from .matching import coverage, tokens

SOURCES = {
    k: ROOT / v["path"]
    for k, v in read(ROOT / "data/provenance.json")["indices"].items()
}
TOOL_IDS = {
    "extra_objects": 131,
    "extra_curves": 132,
    "boltfactory": 137,
    "bool_tool": 58,
    "cad_sketcher": 55,
    "measureit": 138,
}
EXTRA_TAGS = {
    "bpy.ops.object.light_add": "مصباح إضاءة lamp light source",
    "bpy.types.Camera.lens": "البعد البؤري عدسة كاميرا focal length",
    "bpy.ops.mesh.primitive_uv_sphere_add": "كرة uv sphere",
    "bpy.ops.mesh.primitive_torus_add": "حلقة torus",
    "bpy.data.meshes.new": "wall opening solid cube procedural mesh floor slab",
    "bmesh.ops.bridge_loops": "bridge mesh loops join profile opening edge",
    "bpy.types.GeometryNodeInstanceOnPoints": "instance objects on points repeat scatter assets",
    "object.boolean_auto_difference": "cut opening in wall boolean subtract mesh",
    "bpy.types.BooleanModifier.operation": "cut opening in wall boolean difference modifier native mesh",
    "bpy.types.BooleanModifier.solver": "boolean cutter accurate exact geometry intersection",
    "bpy.data.curves.new": "curve sweep molding profile trim skirting",
    "mesh.wall_add": "architectural wall generator",
}


@lru_cache(maxsize=1)
def semantic():
    data = read(ROOT / "workflows/architecture_interior/capabilities.json")
    for item in data["capabilities"]:
        item["workflow"] = data["workflow"]
    for item in read(ROOT / "workflows/scene/capabilities.json")["capabilities"]:
        data["capabilities"].append(dict(item, workflow="scene"))
    return data


@lru_cache(maxsize=1)
def indexed():
    import hashlib

    manifest = read(ROOT / "data/provenance.json")["indices"]
    for name, path in SOURCES.items():
        if hashlib.sha256(path.read_bytes()).hexdigest() != manifest[name]["sha256"]:
            raise ValueError("Index hash mismatch: " + name)
    return {name: read(path) for name, path in SOURCES.items()}


def _records(sources):
    for source in sources:
        data = indexed()[source]
        for symbol, item in data.get("symbols", data.get("operators", {})).items():
            yield source, symbol, item


def _source_filter(source, addon):
    if source and source not in SOURCES:
        return None, error("SOURCE_UNKNOWN", "Available: " + ", ".join(SOURCES), source)
    if addon:
        suffix = addon.rsplit(".", 1)[-1].lower()
        aliases = {
            "add_mesh_extra_objects": "extra_objects",
            "add_curve_extra_objects": "extra_curves",
            "cad_sketcher": "cad_sketcher",
            "bool_tool": "bool_tool",
        }
        addon_source = aliases.get(suffix, suffix)
        if addon_source not in SOURCES:
            return None, error("ADDON_UNKNOWN", "No indexed add-on by this name", addon)
        if source and source != addon_source:
            return None, error(
                "FILTER_CONFLICT", "Source and add-on filters disagree", addon
            )
        source = addon_source
    return ([source] if source else list(SOURCES)), None


def api(
    symbol=None,
    search=None,
    limit=8,
    source=None,
    kind=None,
    addon=None,
    parameter=None,
    all_details=False,
):
    if parameter and not symbol:
        return response(
            diagnostics=[
                error("PARAMETER_REQUIRES_SYMBOL", "Use --symbol with --parameter")
            ]
        )
    alias = (
        symbol[len("bpy.ops.") :] if symbol and symbol.startswith("bpy.ops.") else None
    )
    selected, problem = _source_filter(source, addon)
    if problem:
        return response(diagnostics=[problem])
    if symbol:
        provenance = read(ROOT / "data/provenance.json")["indices"]
        found = []
        for origin, key, item in _records(selected):
            if (
                key != symbol
                and key != alias
                or kind
                and item.get("kind", "operator") != kind
            ):
                continue
            # Exact query may return full parameters; semantic searches return summaries only.
            fields = (
                "kind",
                "signatures",
                "signature",
                "docstring",
                "description",
                "parameters",
                "inputs",
                "outputs",
                "runtime_caveat",
                "bl_label",
                "name",
                "node_idname",
                "python_syntax",
                "type",
                "subtype",
                "unit",
                "default",
                "min",
                "max",
                "soft_min",
                "soft_max",
                "enum_items",
                "required",
                "is_output",
            )
            details = {k: item[k] for k in fields if k in item}
            if parameter:
                params = item.get("parameters", {})
                if not isinstance(params, dict) or parameter not in params:
                    continue
                details = {"parameter": parameter, "property": params[parameter]}
            elif not all_details and isinstance(item.get("parameters"), dict):
                params = item["parameters"]
                details.pop("parameters", None)
                details["parameter_count"] = len(params)
                details["parameter_names"] = list(params)
                details["parameters_sample"] = {
                    name: {
                        k: value
                        for k, value in prop.items()
                        if k in ("type", "subtype", "unit", "default")
                    }
                    for name, prop in list(params.items())[:6]
                }
            meta = indexed()[origin]["meta"]
            found.append(
                {
                    "symbol": key,
                    "source": origin,
                    "kind": item.get("kind", "operator"),
                    "details": details,
                    "provenance": {
                        "index_sha256": provenance[origin]["sha256"],
                        "blender_version": meta.get(
                            "blender_version", meta.get("blender_series")
                        ),
                        "source_revision": meta.get("source_revision"),
                        "toolkit_row": TOOL_IDS.get(origin),
                        "origin": (
                            "Blender 5.2.6 runtime"
                            if origin in ("bpy_core", "geometry_nodes")
                            else "Archived add-on schema. Verify before use"
                        )
                        if origin
                        in (
                            "bpy_core",
                            "geometry_nodes",
                            "extra_objects",
                            "extra_curves",
                            "bool_tool",
                            "measureit",
                            "cad_sketcher",
                            "boltfactory",
                        )
                        else "fake-bpy 5.2 static stubs; consult runtime_caveat if present",
                    },
                }
            )
        if not found:
            return response(
                diagnostics=[
                    error("API_NOT_FOUND", "Symbol absent in indexed schemas", symbol)
                ]
            )
        return response({"matches": found, "total": len(found)})
    matches = []
    caps = semantic()["capabilities"]
    relevant = [
        c
        for c in caps
        if coverage(
            search,
            [(x, 5) for x in c["terms"] + c.get("aliases", [])],
            c.get("aliases", []),
            c.get("priority", 0),
        )[0]
        >= 5
    ]
    context_words = " ".join(" ".join(c.get("tags", c["terms"])) for c in relevant[:3])
    for origin, key, item in _records(selected):
        item_kind = item.get("kind", "operator")
        if kind and kind != item_kind:
            continue
        label = item.get("bl_label", item.get("name", item.get("node_idname", "")))
        snippets = []
        for sig in item.get("signatures", [])[:2]:
            snippets.extend(
                (
                    str(p.get("name") or "") + " " + str(p.get("type_hint") or "")
                    for p in sig.get("parameters", [])
                )
            )
            snippets.append((sig.get("docstring") or "")[:340])
        params = item.get("parameters", {})
        if isinstance(params, dict):
            snippets.extend(
                k + " " + str(v.get("description") or "")
                for k, v in list(params.items())[:30]
            )
        sockets = item.get("inputs", []) + item.get("outputs", [])
        snippets.extend(
            str(s.get("name") or "") + " " + str(s.get("socket_type") or "")
            for s in sockets
        )
        fields = [
            (key, 9),
            (label, 4),
            (item.get("description", ""), 2),
            (EXTRA_TAGS.get(key, ""), 4),
            (item_kind + " " + origin, 2),
            (" ".join(snippets), 1),
        ]
        score, hits = coverage(search, fields)
        # Alias expansion discovers synonyms, but direct coverage prevents an unrelated
        # text editor "cut" from outranking a wall opening/Boolean modifier.
        original = set(tokens(search))
        direct = set(tokens(" ".join(str(value) for value, _ in fields)))
        if original:
            score *= 0.30 + 0.70 * len(original & direct) / len(original)
        if relevant and key in {s for c in relevant[:3] for s in c["symbols"]}:
            score += 5
        # Semantic expansion is restrained to symbols relevant to a capability.
        if context_words and any(
            word in EXTRA_TAGS.get(key, "") for word in context_words.split()[:8]
        ):
            score += 0.5
        if score <= 0:
            continue
        matches.append(
            {
                "symbol": key,
                "source": origin,
                "kind": item_kind,
                "label": label or key,
                "score": round(score, 2),
                "matched": hits[:5],
                "toolkit_row": TOOL_IDS.get(origin),
            }
        )
    matches.sort(key=lambda x: (-x["score"], x["source"], x["symbol"]))
    return response(
        {
            "matches": matches[:limit],
            "total": len(matches),
            "truncated": len(matches) > limit,
            "query": search,
        },
        next_actions=["blskill api --symbol <exact-symbol>"] if matches else [],
    )


def guide(intent):
    data = semantic()
    ranked = []
    for c in data["capabilities"]:
        score, hits = coverage(
            intent,
            [(x, 5) for x in c["terms"]] + [(x, 7) for x in c.get("aliases", [])],
            c.get("aliases", []),
            c.get("priority", 0),
        )
        if hits and score >= 5:
            ranked.append((score, c, hits))
    ranked.sort(key=lambda x: (-x[0], x[1]["id"]))
    chosen = ranked[:2]
    if not chosen:
        return response(
            {"intent": intent, "workflow": None, "recommendations": []},
            [
                {
                    "severity": "warning",
                    "code": "UNKNOWN_INTENT",
                    "message": "Try a specific component, studio-toolkit search, or api --search.",
                }
            ],
        )
    relevant = {c["id"] for _, c, _ in chosen}
    addons = [
        {
            **{k: a[k] for k in ("id", "provides", "native_alternative", "policy")},
            "historical_headless": a["headless"],
            "toolkit_row": TOOL_IDS.get(a["id"]),
        }
        for a in data["addons"]
        if relevant.intersection(a["capabilities"])
    ]
    return response(
        {
            "intent": intent,
            "workflow": chosen[0][1]["workflow"],
            "recommendations": [
                {
                    **{
                        k: c[k]
                        for k in (
                            "id",
                            "workflow",
                            "method",
                            "reason",
                            "alternatives",
                            "symbols",
                        )
                    },
                    "matched": hits,
                }
                for _, c, hits in chosen
            ],
            "addon_options": addons[:3],
        },
        next_actions=[
            "blskill api --search <task wording>",
            "blskill resolve --component <planned-id>",
        ],
    )


def resolve(root, component):
    plan = read(root / ".blskill/plan.json")
    found = next((c for c in plan["components"] if c["id"] == component), None)
    if found is None:
        return response(
            diagnostics=[
                error(
                    "COMPONENT_NOT_PLANNED",
                    "Use a component from plan/status",
                    component,
                )
            ]
        )
    cap = next(
        (c for c in semantic()["capabilities"] if c["id"] == found["capability"]), None
    )
    addons = [
        {
            "id": a["id"],
            "toolkit_row": TOOL_IDS.get(a["id"]),
            "policy": a["policy"],
            "native_alternative": a["native_alternative"],
        }
        for a in semantic()["addons"]
        if cap and cap["id"] in a["capabilities"]
    ]
    return response(
        {
            "component": found["id"],
            "stage": found["stage"],
            "depends_on": found["depends_on"],
            "selected_method": found["method"],
            "why": cap["reason"]
            if cap
            else "Project-specific capability authored by the agent",
            "alternatives": cap["alternatives"] if cap else [],
            "symbols": cap["symbols"] if cap else [],
            "optional_addons": addons,
        },
        next_actions=[
            "blskill api --symbol <unfamiliar-symbol>",
            "blskill component sync",
        ],
    )
