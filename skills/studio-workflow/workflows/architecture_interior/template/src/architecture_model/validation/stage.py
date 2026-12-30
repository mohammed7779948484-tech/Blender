"""Fast architectural checkpoint checks plus project-specific assertions."""

import math
import bpy
from mathutils import Vector


def bounds(obj):
    pts = [obj.matrix_world @ Vector(p) for p in obj.bound_box]
    return [(min(p[i] for p in pts), max(p[i] for p in pts)) for i in range(3)]


def run(plan, stage_name):
    from architecture_model.validation.project_rules import run as custom

    stage = next(s for s in plan["stages"] if s["id"] == stage_name)
    scene = bpy.context.scene
    issues = []

    def flag(code, subject, message):
        issues.append(
            {"severity": "error", "code": code, "subject": subject, "message": message}
        )

    if not bpy.data.filepath:
        flag("CHECKPOINT", "blend", "Unsaved checkpoint")
    if (
        scene.unit_settings.system != "METRIC"
        or scene.unit_settings.length_unit != "METERS"
    ):
        flag("UNITS", "scene", "Expected metric meters")
    owned = bpy.data.collections.get(stage["owner"])
    if not owned:
        flag("OWNERSHIP", stage_name, "Owned collection absent")
    for dep in stage["depends_on"]:
        if not bpy.data.collections.get("Stage_" + dep):
            flag("DEPENDENCY", dep, "Upstream collection absent")
    for name in stage["expected_objects"]:
        if not scene.objects.get(name):
            flag("MISSING_OBJECT", name, "Expected object absent")
    for obj in scene.objects:
        if any(not math.isfinite(v) for row in obj.matrix_world for v in row):
            flag("TRANSFORM", obj.name, "Nonfinite transform")
        if obj.type != "MESH":
            continue
        if any(not math.isfinite(c) for v in obj.data.vertices for c in v.co):
            flag("VERTEX", obj.name, "Nonfinite vertex")
        if min(obj.dimensions) < 0.001:
            flag("DIMENSION", obj.name, "Degenerate dimensions")
        if obj.get("qa_hide") and obj.hide_render:
            flag("PERSISTENT_QA_HIDE", obj.name, "Temporary QA hide persisted in blend")
        copy = obj.data.copy()
        try:
            if copy.validate(clean_customdata=False):
                flag("INVALID_MESH", obj.name, "mesh.validate repaired copy")
        finally:
            bpy.data.meshes.remove(copy)
    issues.extend(custom(plan, stage_name))
    return {
        "ok": not issues,
        "diagnostics": issues,
        "stage": stage_name,
        "objects": len(scene.objects),
        "checked": [
            "saved_checkpoint",
            "units",
            "ownership",
            "dependencies",
            "expected_objects",
            "finite_geometry",
            "mesh_validate_copy",
            "project_rules",
        ],
    }
