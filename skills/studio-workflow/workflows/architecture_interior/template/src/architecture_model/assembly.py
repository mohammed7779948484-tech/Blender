"""Dispatch design-specific components owned by each stage."""

from importlib import import_module
from architecture_model.blender.primitives import begin


def build_stage(plan, stage):
    begin(stage["id"])
    spec = plan["spec"]
    indexed = {c["id"]: c for c in plan["components"]}
    for cid in stage["components"]:
        module = import_module("architecture_model.components." + cid)
        module.build(spec, indexed[cid])
    return list(stage["components"])
