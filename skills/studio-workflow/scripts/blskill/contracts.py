"""Narrow recursive JSON Schema validator shared by spec, draft and output plan."""

import math
import re
from .common import read, error


def validate(value, schema_path):
    schema = read(schema_path)
    issues = []

    def visit(v, rule, path):
        label = path or "document"
        kind = rule.get("type")
        valid = {
            "object": lambda x: isinstance(x, dict),
            "array": lambda x: isinstance(x, list),
            "string": lambda x: isinstance(x, str),
            "number": lambda x: (
                isinstance(x, (int, float))
                and not isinstance(x, bool)
                and math.isfinite(x)
            ),
            "integer": lambda x: isinstance(x, int) and not isinstance(x, bool),
        }
        if kind and not valid[kind](v):
            issues.append(error("SCHEMA_TYPE", f"Expected {kind}", label))
            return
        if "const" in rule and v != rule["const"]:
            issues.append(error("SCHEMA_CONST", f"Expected {rule['const']!r}", label))
        if "enum" in rule and v not in rule["enum"]:
            issues.append(error("SCHEMA_ENUM", f"Allowed: {rule['enum']}", label))
        if kind in ("number", "integer"):
            for k, comparison in (
                ("exclusiveMinimum", lambda a, b: a > b),
                ("minimum", lambda a, b: a >= b),
                ("maximum", lambda a, b: a <= b),
            ):
                if k in rule and not comparison(v, rule[k]):
                    issues.append(error("SCHEMA_BOUND", f"{k}: {rule[k]}", label))
        if kind == "string" and len(v) < rule.get("minLength", 0):
            issues.append(error("SCHEMA_STRING", "Empty string", label))
        if (
            kind == "string"
            and "pattern" in rule
            and not re.fullmatch(rule["pattern"], v)
        ):
            issues.append(error("SCHEMA_PATTERN", "Invalid identifier format", label))
        if kind == "object":
            props = rule.get("properties", {})
            for name in rule.get("required", []):
                if name not in v:
                    issues.append(
                        error(
                            "SCHEMA_REQUIRED",
                            "Missing required field",
                            f"{label}.{name}",
                        )
                    )
            for name, item in v.items():
                if name in props:
                    visit(item, props[name], f"{label}.{name}")
                elif rule.get("additionalProperties") is False:
                    issues.append(
                        error("SCHEMA_UNKNOWN", "Unknown field", f"{label}.{name}")
                    )
                elif isinstance(rule.get("additionalProperties"), dict):
                    visit(item, rule["additionalProperties"], f"{label}.{name}")
        if kind == "array":
            if len(v) < rule.get("minItems", 0):
                issues.append(error("SCHEMA_MIN_ITEMS", "Too few items", label))
            for i, item in enumerate(v):
                visit(item, rule["items"], f"{label}[{i}]")

    visit(value, schema, "")
    return issues
