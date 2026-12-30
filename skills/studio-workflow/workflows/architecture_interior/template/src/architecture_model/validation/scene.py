"""Fresh-process full architectural validation; report exactly what is checked."""

import bpy
import bmesh
from architecture_model.validation.stage import run as quick
from architecture_model.validation.project_rules import run as custom


def run(plan):
    scene = bpy.context.scene
    issues = []
    for stage in plan["stages"]:
        issues.extend(quick(plan, stage["id"])["diagnostics"])
    issues.extend(custom(plan, None))
    if not scene.camera:
        issues.append(
            {
                "severity": "error",
                "code": "CAMERA",
                "message": "No active camera",
                "subject": "scene",
            }
        )
    if not any(o.type == "LIGHT" for o in scene.objects):
        issues.append(
            {
                "severity": "error",
                "code": "LIGHT",
                "message": "No light",
                "subject": "scene",
            }
        )
    samples = []
    nonmanifold = []
    meshes = [o for o in scene.objects if o.type == "MESH"]
    for obj in meshes:
        if not obj.data.materials:
            issues.append(
                {
                    "severity": "error",
                    "code": "MATERIAL",
                    "message": "No assigned material",
                    "subject": obj.name,
                }
            )
        bm = bmesh.new()
        try:
            bm.from_mesh(obj.data)
            if any(not edge.is_manifold for edge in bm.edges):
                nonmanifold.append(obj.name)
        finally:
            bm.free()
        if len(obj.data.polygons) < 10000:
            obj.data.calc_loop_triangles()
            samples.append(
                {
                    "name": obj.name,
                    "vertices": [
                        list(obj.matrix_world @ v.co) for v in obj.data.vertices
                    ],
                    "faces": [list(tri.vertices) for tri in obj.data.loop_triangles],
                }
            )
    return {
        "ok": not issues,
        "diagnostics": issues,
        "objects": len(scene.objects),
        "mesh_count": len(meshes),
        "nonmanifold": nonmanifold,
        "mesh_samples": samples,
        "blender_version": bpy.app.version_string,
        "checked": [
            "fresh_reopen",
            "all_stage_rules",
            "project_rules",
            "materials",
            "camera",
            "light",
            "manifold_report",
            "trimesh_evidence",
        ],
    }
