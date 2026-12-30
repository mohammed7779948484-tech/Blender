"""Single-use background worker. Only run via the workflow CLI on trusted project code."""

import sys, json, traceback, math, os
from importlib import import_module
from pathlib import Path
import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
if not bpy.app.background or os.environ.get("STUDIO_WORKER") != "5":
    raise RuntimeError("Use blskill_cli.py")
config = json.loads(sys.argv[sys.argv.index("--") + 1])
root = Path(config["project"])
dest = Path(config["dest"])
sys.path[:0] = [
    str(Path(__file__).resolve().parents[3] / "studio-toolkit/scripts"),
    str(root / "src"),
]
import catalogue

catalogue.libs()
plan = json.loads((root / ".blskill/plan.json").read_text(encoding="utf-8"))
arch = plan["workflow"] == "architecture_interior"
scene = bpy.context.scene
stage = next((s for s in plan["stages"] if s["id"] == config.get("stage")), None)


def build():
    first = not stage["depends_on"]
    if first and not config["base"]:
        if bpy.data.filepath:
            raise RuntimeError("Refusing to clear a loaded project")
        for ob in tuple(scene.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        scene.unit_settings.system = "METRIC"
        scene.unit_settings.length_unit = "METERS"
        scene.render.fps = 24
        if arch:
            scene.render.engine = "CYCLES"
            scene.cycles.samples = 12
            scene.render.resolution_x = 600
            scene.render.resolution_y = 400
            if not scene.world:
                scene.world = bpy.data.worlds.new("World")
            scene.world.use_nodes = True
            bg = scene.world.node_tree.nodes.get("Background")
            bg.inputs["Color"].default_value = (0.5, 0.56, 0.63, 1)
            bg.inputs["Strength"].default_value = 0.6
    if bpy.data.collections.get(stage["owner"]):
        raise RuntimeError("Stage collection already present in input")
    before = set(scene.objects)
    if arch:
        from architecture_model.assembly import build_stage

        build_stage(plan, stage)
    else:
        collection = bpy.data.collections.new(stage["owner"])
        scene.collection.children.link(collection)
        for name in stage["components"]:
            c = next(c for c in plan["components"] if c["id"] == name)
            import_module("scene_model.components." + name).build(plan["spec"], c)
            bpy.context.view_layer.update()
        for ob in set(scene.objects) - before:
            if ob.name not in collection.objects:
                collection.objects.link(ob)
    bpy.context.view_layer.update()
    owned = bpy.data.collections[stage["owner"]]
    for ob in set(scene.objects) - before:
        if ob.name not in owned.all_objects:
            raise RuntimeError("Unowned new object: " + ob.name)
        ob["blskill_stage"] = stage["id"]
    bpy.context.preferences.filepaths.save_version = 0
    # Keep relative references valid across checkpoints, then promote via a save-as copy.
    if bpy.ops.wm.save_as_mainfile(
        filepath=str(dest), relative_remap=True, check_existing=False
    ) != {"FINISHED"}:
        raise RuntimeError("Checkpoint failed")
    return dict(
        objects=len(scene.objects),
        created=len(set(scene.objects) - before),
        components=stage["components"],
    )


def validate():
    if not bpy.data.filepath:
        raise RuntimeError("Saved file required")
    if arch:
        if stage:
            from architecture_model.validation.stage import run

            return run(plan, stage["id"])
        from architecture_model.validation.scene import run

        result = run(plan)
        samples = result.pop("mesh_samples")
    else:
        from scene_model.validation.project_rules import run

        issues = []
        samples = []

        def flag(code, msg, subject):
            issues.append(
                dict(code=code, message=msg, subject=subject, severity="error")
            )

        for s in plan["stages"]:
            if not bpy.data.collections.get(s["owner"]):
                flag("OWNER", "Stage collection missing", s["id"])
            for name in s["expected_objects"]:
                if name not in scene.objects:
                    flag("EXPECTED", "Missing object", name)
            issues.extend(run(plan, s["id"]))
            if s == stage:
                break
        if not stage:
            issues.extend(run(plan, None))
            if not scene.camera:
                flag("CAMERA", "Active camera required for final QA", "scene")
        if not scene.objects:
            flag("EMPTY_SCENE", "No objects", "scene")
        meshes = 0
        for ob in scene.objects:
            if not all(math.isfinite(v) for row in ob.matrix_world for v in row):
                flag("TRANSFORM", "Nonfinite transform", ob.name)
            if ob.type != "MESH":
                continue
            meshes += 1
            mesh = ob.data
            if not all(math.isfinite(v) for vert in mesh.vertices for v in vert.co):
                flag("VERTEX", "Nonfinite vertex", ob.name)
            check = mesh.copy()
            try:
                if check.validate(clean_customdata=False):
                    flag("MESH", "mesh.validate repaired a copy", ob.name)
            finally:
                bpy.data.meshes.remove(check)
            if not stage and 0 < len(mesh.polygons) < 10000 and len(samples) < 80:
                mesh.calc_loop_triangles()
                samples.append(
                    dict(
                        name=ob.name,
                        vertices=[list(ob.matrix_world @ v.co) for v in mesh.vertices],
                        faces=[list(t.vertices) for t in mesh.loop_triangles],
                    )
                )
        result = dict(
            ok=not issues,
            diagnostics=issues,
            objects=len(scene.objects),
            mesh_count=meshes,
        )
    if not stage:
        dest.write_text(json.dumps(samples, allow_nan=False), encoding="utf-8")
        result["sampled_meshes"] = len(samples)
    return result


def render():
    # QA changes only exist in this process and are never saved to the checkpoint.
    for obj in scene.objects:
        if obj.get("qa_hide"):
            obj.hide_render = True
    hero = scene.camera
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 4 if stage else 8
    scene.cycles.use_denoising = True
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = 480 if stage else 600
    scene.render.resolution_y = 320 if stage else 400
    scene.render.pixel_aspect_x = scene.render.pixel_aspect_y = 1
    scene.render.image_settings.file_format = "PNG"
    scene.render.use_compositing = False
    scene.render.use_sequencer = False
    scene.render.use_border = False
    if stage and not any(o.type == "LIGHT" for o in scene.objects):
        lamp = bpy.data.lights.new("QA_Sun", "SUN")
        lamp.energy = 2.25
        sun = bpy.data.objects.new("QA_Sun", lamp)
        scene.collection.objects.link(sun)
        sun.rotation_euler = (0.45, -0.5, -0.35)
    data = bpy.data.cameras.new("Inspection")
    cam = bpy.data.objects.new("Inspection", data)
    scene.collection.objects.link(cam)
    bpy.context.view_layer.update()
    points = [
        ob.matrix_world @ Vector(p)
        for ob in scene.objects
        if ob.type in ("MESH", "CURVE", "FONT", "SURFACE", "VOLUME")
        and not ob.hide_render
        for p in ob.bound_box
    ]
    if not points and not hero:
        raise RuntimeError("Cannot frame this stage. Add a proxy or camera.")
    if not points:
        points = [Vector((0, 0, 0))]
    low = Vector([min(p[i] for p in points) for i in range(3)])
    high = Vector([max(p[i] for p in points) for i in range(3)])
    center = (high + low) / 2
    distance = max(1.0, (high - low).length) * 2

    def frame(view):
        if view in ("hero", "clay"):
            if not hero:
                raise RuntimeError("Set an active camera for the hero view")
            scene.camera = hero
            return
        scene.camera = cam
        axis = {"top": (0, 0, 1), "front": (0, -1, 0), "perspective": (1, -1, 1.15)}[
            view
        ]
        cam.location = center + Vector(axis).normalized() * distance
        rotation = (center - cam.location).to_track_quat("-Z", "Y")
        cam.rotation_euler = rotation.to_euler()
        local = [rotation.inverted() @ (v - center) for v in points]
        data.type = "ORTHO"
        data.clip_end = distance * 4
        data.ortho_scale = max(
            0.2, max(max(abs(v.x), abs(v.y) * 1.5) for v in local) * 2.22
        )

    views = [stage["preview"]] if stage else ["hero", "top", "front", "clay"]
    for view in views:
        frame(view)
        if view == "clay":
            clay = bpy.data.materials.new("Clay check")
            clay.diffuse_color = (0.65, 0.65, 0.65, 1)
            bpy.context.view_layer.material_override = clay
        path = dest if stage else dest / (view + ".png")
        scene.render.filepath = str(path)
        if (
            bpy.ops.render.render(write_still=True) != {"FINISHED"}
            or not path.is_file()
            or path.stat().st_size < 500
        ):
            raise RuntimeError("Image not rendered: " + view)
    return dict(views=views, frame=scene.frame_current)


def promote():
    bpy.context.preferences.filepaths.save_version = 0
    if bpy.ops.wm.save_as_mainfile(
        filepath=str(dest), relative_remap=True, check_existing=False
    ) != {"FINISHED"}:
        raise RuntimeError("Final save failed")
    return dict(objects=len(scene.objects))


try:
    result = {
        "build": build,
        "validate": validate,
        "preview": render,
        "qa": render,
        "promote": promote,
    }[config["action"]]()
    result.setdefault("ok", True)
    result.setdefault("diagnostics", [])
    result["blender"] = bpy.app.version_string
except Exception as exc:
    traceback.print_exc()
    result = dict(
        ok=False,
        diagnostics=[
            dict(
                severity="error",
                code="BLENDER_WORKER",
                message=str(exc),
                subject=config["action"],
            )
        ],
    )
Path(config["receipt"]).write_text(
    json.dumps(result, ensure_ascii=False, allow_nan=False), encoding="utf-8"
)
