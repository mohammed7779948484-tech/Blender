import bpy, sys, json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalogue

catalogue.libs()
from studio_tools import OPERATIONS

if not bpy.app.background:
    raise RuntimeError("Use execute.py")
args = json.loads(sys.argv[sys.argv.index("--") + 1])
steps = json.loads(Path(args["recipe"]).read_text("utf-8-sig"))
if not steps or not all(
    set(s) <= {"op", "args"} and s["op"] in OPERATIONS for s in steps
):
    raise ValueError("Unknown or empty recipe")
s = bpy.context.scene
if args["fresh"]:
    if bpy.data.filepath:
        raise RuntimeError("Expected new session")
    for o in list(s.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    s.unit_settings.system = "METRIC"
    s.render.fps = 24
for step in steps:
    ob = OPERATIONS[step["op"]](**step.get("args", {}))
    bpy.context.view_layer.update()
    print("STUDIO", step["op"], getattr(ob, "name", ""), len(s.objects))
s.frame_set(args["frame"])
if Path(args["out"]).exists():
    raise FileExistsError(args["out"])
if bpy.ops.wm.save_as_mainfile(filepath=args["out"], compress=True) != {"FINISHED"}:
    raise RuntimeError("Saving failed")
if args["preview"]:
    if not s.camera:
        raise RuntimeError("Preview needs a camera")
    s.render.engine = "CYCLES"
    s.cycles.samples = args["samples"]
    s.cycles.use_denoising = True
    s.render.resolution_x = args["width"]
    s.render.resolution_y = round(args["width"] * 9 / 16)
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = "PNG"
    s.render.filepath = args["preview"]
    s.render.use_compositing = False
    s.render.use_sequencer = False
    bpy.ops.render.render(write_still=True)
