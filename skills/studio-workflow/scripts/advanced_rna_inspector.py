#!/usr/bin/env python3
"""Headless Blender RNA introspection; run with blender -b --python ... -- [options]."""

import argparse
import datetime as _dt
import json
import math
import os
import inspect
import importlib
import sys
import traceback


def _safe(value):
    """Convert Blender/native values to strict JSON-compatible values."""
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if isinstance(value, dict):
        return {str(k): _safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_safe(v) for v in value]
    try:
        return [_safe(v) for v in value]
    except Exception:
        try:
            return str(value)
        except Exception:
            return None


def _prop_value(prop, owner=None):
    """Read a default without constructing Pointer/Collection RNA values."""
    try:
        if getattr(prop, "is_array", False):
            return _safe(getattr(prop, "default_array", None))
        if getattr(prop, "type", None) in {"POINTER", "COLLECTION", "ENUM"}:
            return None
        return _safe(getattr(prop, "default", None))
    except Exception:
        return None


def _property(prop, owner=None):
    d = {}
    for key, attr in (
        ("identifier", "identifier"),
        ("name", "name"),
        ("description", "description"),
        ("type", "type"),
        ("subtype", "subtype"),
        ("unit", "unit"),
    ):
        try:
            d[key] = _safe(getattr(prop, attr, None))
        except Exception:
            d[key] = None
    d["default"] = _prop_value(prop, owner)
    for key in ("min", "max", "soft_min", "soft_max", "step", "precision"):
        try:
            val = getattr(prop, key)
            if val is not None:
                d[key] = _safe(val)
        except Exception:
            pass
    try:
        d["array_dimensions"] = _safe(list(prop.array_dimensions))
        d["array_length"] = int(prop.array_length)
    except Exception:
        d["array_dimensions"] = []
        d["array_length"] = 0
    for key in ("is_readonly", "is_required", "is_hidden", "is_animatable"):
        try:
            d[key] = bool(getattr(prop, key))
        except Exception:
            d[key] = False
    if d.get("type") == "ENUM":
        items = []
        try:
            for item in prop.enum_items:
                items.append(
                    {
                        "identifier": _safe(item.identifier),
                        "name": _safe(item.name),
                        "description": _safe(item.description),
                        "value": _safe(item.value),
                        "icon": _safe(getattr(item, "icon", None)),
                        "is_default": _safe(getattr(item, "is_default", None)),
                    }
                )
        except Exception:
            pass
        d["enum_items"] = items
    try:
        if getattr(prop, "type", None) in {"POINTER", "COLLECTION"}:
            d["fixed_type"] = _safe(
                getattr(getattr(prop, "fixed_type", None), "identifier", None)
            )
    except Exception:
        pass
    return d


def _properties(rna, owner=None):
    out = {}
    try:
        props = list(rna.properties)
    except Exception:
        return out
    for p in props:
        try:
            if p.identifier == "rna_type":
                continue
            out[p.identifier] = _property(p, owner)
        except Exception:
            continue
    return out


def snapshot_operators(bpy):
    """Return public bpy.ops names currently registered, e.g. mesh.bolt_add."""
    ops = set()
    for category in dir(bpy.ops):
        if category.startswith("_"):
            continue
        try:
            module = getattr(bpy.ops, category)
        except Exception:
            continue
        for operator in dir(module):
            if operator.startswith("_"):
                continue
            try:
                candidate = getattr(module, operator)
                candidate.get_rna_type()
            except Exception:
                continue
            ops.add(f"{category}.{operator}")
    return ops


def _operator_inventory(bpy, operator_names):
    found = {}
    errors = []
    for public_name in sorted(operator_names):
        try:
            category, name = public_name.split(".", 1)
            child = getattr(getattr(bpy.ops, category), name)
            rna = child.get_rna_type()
            rna_ident = getattr(rna, "identifier", "")
            if not rna_ident:
                continue
            props = _properties(rna)
            label = getattr(rna, "name", "") or rna_ident
            desc = getattr(rna, "description", "") or ""
            found[public_name] = {
                "bl_idname": public_name,
                "rna_identifier": rna_ident,
                "bl_label": _safe(label),
                "description": _safe(desc),
                "python_syntax": f"bpy.ops.{public_name}(...)",
                "parameters": props,
            }
        except Exception as e:
            errors.append(f"{public_name}: {type(e).__name__}: {e}")
    return found, errors


def _addon_module_names(addon_name):
    """Resolve regular add-on or extension module names without assuming a UI."""
    import addon_utils

    names = {addon_name}
    try:
        for mod in addon_utils.modules(refresh=True):
            module_name = getattr(mod, "__name__", "")
            if module_name == addon_name or module_name.endswith("." + addon_name):
                names.add(module_name)
    except Exception:
        pass
    return names


def _module_origin_operator_names(bpy, addon_name):
    """Fallback: collect registered Operator classes defined inside the add-on."""
    candidates = set()
    module_names = _addon_module_names(addon_name)
    for module_name in module_names:
        try:
            root_module = importlib.import_module(module_name)
        except Exception:
            continue
        root_file = os.path.realpath(getattr(root_module, "__file__", "") or "")
        root_dir = os.path.dirname(root_file)
        if not root_dir:
            continue
        for loaded_name, module in list(sys.modules.items()):
            if not (
                loaded_name == module_name or loaded_name.startswith(module_name + ".")
            ):
                continue
            try:
                members = inspect.getmembers(module, inspect.isclass)
            except Exception:
                continue
            for _, cls in members:
                try:
                    source = os.path.realpath(inspect.getfile(cls))
                    if os.path.commonpath((root_dir, source)) != root_dir:
                        continue
                    if (
                        not issubclass(cls, bpy.types.Operator)
                        or cls is bpy.types.Operator
                    ):
                        continue
                    public_name = str(getattr(cls, "bl_idname", ""))
                    if "." in public_name:
                        candidates.add(public_name)
                except Exception:
                    continue
    return candidates


def _rna_types(bpy):
    out = {}
    # Walking every attribute of bpy.types can touch lazy RNA proxies that
    # crash some Blender builds. Inspect a curated stable set of core data
    # types and common datablock types; callers can extend this list.
    names = (
        "Struct",
        "PropertyGroup",
        "Operator",
        "Panel",
        "Menu",
        "AddonPreferences",
        "ID",
        "Object",
        "Mesh",
        "Curve",
        "Curves",
        "PointCloud",
        "Volume",
        "Collection",
        "Scene",
        "ViewLayer",
        "Material",
        "NodeTree",
        "Node",
        "Image",
        "Texture",
        "World",
        "Camera",
        "Light",
        "Armature",
        "Bone",
        "Action",
        "FCurve",
        "Key",
        "GreasePencil",
        "Text",
        "Font",
        "Lattice",
        "MetaBall",
        "Sound",
        "MovieClip",
        "Sequence",
        "Preferences",
        "WindowManager",
    )
    members = [(name, getattr(bpy.types, name, None)) for name in names]
    for name, cls in members:
        try:
            if cls is None:
                continue
            rna = getattr(cls, "bl_rna", None)
            if rna is None or not hasattr(rna, "properties"):
                continue
            ident = getattr(rna, "identifier", name)
            out[ident] = {
                "identifier": ident,
                "name": _safe(getattr(rna, "name", name)),
                "description": _safe(getattr(rna, "description", "")),
                "properties": _properties(rna),
            }
        except Exception:
            continue
    return out


def _load_addon(name):
    result = {"requested": name, "loaded": False, "method": None, "error": None}
    if not name:
        return result
    try:
        import addon_utils

        # Portable installations do not always include user add-on folders on
        # sys.path. Include conventional bundled locations when present.
        import bpy

        for base in (
            bpy.utils.resource_path("LOCAL"),
            bpy.utils.resource_path("USER"),
            os.path.dirname(bpy.app.binary_path),
        ):
            if base:
                for candidate in (
                    os.path.join(base, "scripts", "addons"),
                    os.path.join(base, "5.2", "scripts", "addons"),
                ):
                    if os.path.isdir(candidate) and candidate not in sys.path:
                        sys.path.append(candidate)
        addon_utils.enable(
            name, default_set=name.startswith("bl_ext."), persistent=False
        )
        loaded, enabled = addon_utils.check(name)
        if loaded or enabled:
            result.update(loaded=True, method="addon_utils.enable")
            return result
        result["error"] = f"addon_utils.enable did not register module {name}"
    except Exception as e:
        result["error"] = f"addon_utils.enable: {type(e).__name__}: {e}"
    # Extension modules use package IDs under bl_ext.<repo>.<module>.
    try:
        import addon_utils

        for mod in addon_utils.modules(refresh=True):
            module_name = getattr(mod, "__name__", "")
            if module_name == name or module_name.endswith("." + name):
                addon_utils.enable(
                    module_name,
                    default_set=module_name.startswith("bl_ext."),
                    persistent=False,
                )
                result.update(
                    loaded=True,
                    method="addon_utils extension module",
                    module=module_name,
                    error=None,
                )
                return result
    except Exception as e:
        result["error"] = (
            result["error"] or ""
        ) + f"; extension lookup: {type(e).__name__}: {e}"
    return result


def _enable_addon(name):
    """Disable to establish a clean baseline, then enable and snapshot delta."""
    import addon_utils

    info = {
        "requested": name,
        "loaded": False,
        "method": "addon_utils.enable",
        "error": None,
        "baseline_count": 0,
        "active_count": 0,
        "diff_count": 0,
        "isolation": "state_diff",
    }
    module_names = _addon_module_names(name)
    # Disable an already enabled regular module/extension before taking baseline.
    try:
        for module_name in module_names:
            try:
                loaded, enabled = addon_utils.check(module_name)
            except Exception:
                loaded = enabled = False
            if loaded or enabled:
                addon_utils.disable(module_name, default_set=False)
    except Exception as e:
        info["error"] = f"disable: {type(e).__name__}: {e}"
    import bpy

    baseline = snapshot_operators(bpy)
    try:
        _load_addon(name)
        # Some extension IDs need their resolved qualified module name.
        for module_name in module_names:
            loaded, enabled = addon_utils.check(module_name)
            if loaded or enabled:
                break
        else:
            for module_name in module_names:
                addon_utils.enable(
                    module_name,
                    default_set=module_name.startswith("bl_ext."),
                    persistent=False,
                )
                loaded, enabled = addon_utils.check(module_name)
                if loaded or enabled:
                    break
        active = snapshot_operators(bpy)
        delta = active - baseline
        info.update(
            loaded=any(
                addon_utils.check(m)[0] or addon_utils.check(m)[1] for m in module_names
            ),
            baseline_count=len(baseline),
            active_count=len(active),
            diff_count=len(delta),
        )
        if delta:
            return delta, info
        # If disable/enable could not yield a delta (e.g. baked-in registration),
        # restrict to operator classes physically defined in the add-on module.
        fallback = _module_origin_operator_names(bpy, name) & active
        info["isolation"] = "module_origin_fallback"
        info["diff_count"] = len(fallback)
        if not fallback:
            info["error"] = (
                info["error"] or "No operators attributed to the target add-on"
            )
        return fallback, info
    except Exception as e:
        info["error"] = f"enable/snapshot: {type(e).__name__}: {e}"
        active = snapshot_operators(bpy)
        fallback = _module_origin_operator_names(bpy, name) & active
        info["isolation"] = "module_origin_fallback"
        info["diff_count"] = len(fallback)
        return fallback, info


def _args():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--addon", default="", help="Add-on or extension module identifier to enable"
    )
    p.add_argument("--output", default="rna_schema.json")
    p.add_argument(
        "--include-rna-types",
        action="store_true",
        help="Also serialize the curated core bpy.types RNA inventory",
    )
    p.add_argument(
        "--pretty", action="store_true", help="Indent JSON output for easier reading"
    )
    return p.parse_args(argv)


def main():
    import bpy

    args = _args()
    if args.addon:
        operator_names, load_info = _enable_addon(args.addon)
    else:
        operator_names = snapshot_operators(bpy)
        load_info = {
            "requested": "all",
            "loaded": True,
            "method": "global_snapshot",
            "baseline_count": 0,
            "active_count": len(operator_names),
            "diff_count": len(operator_names),
            "isolation": "all",
        }
    operators, walk_errors = _operator_inventory(bpy, operator_names)
    types = _rna_types(bpy) if args.include_rna_types else {}
    version = ".".join(str(x) for x in bpy.app.version)
    payload = {
        "meta": {
            "blender_version": version,
            "blender_version_string": bpy.app.version_string,
            "addon_name": args.addon or "all",
            "addon_load": load_info,
            "export_timestamp": _dt.datetime.now(_dt.timezone.utc).isoformat(),
            "total_operators": len(operators),
            "total_rna_types": len(types),
            "notes": [
                "With --addon, operators are isolated using a before/after registration diff; module-source attribution is the fallback.",
                "Pointer and collection defaults are null because RNA defaults are not instantiated values.",
            ],
        },
        "operators": operators,
        "diagnostics": {"operator_walk_errors": walk_errors[:100]},
    }
    if args.include_rna_types:
        payload["rna_types"] = types
    target = os.path.abspath(args.output)
    os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
    with open(target, "w", encoding="utf-8") as f:
        json.dump(
            payload,
            f,
            ensure_ascii=False,
            indent=2 if args.pretty else None,
            separators=None if args.pretty else (",", ":"),
            allow_nan=False,
        )
        f.write("\n")
    print(
        f"RNA export: {target}; operators={len(operators)}; types={len(types)}; addon_loaded={load_info['loaded']}"
    )


if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
        raise
