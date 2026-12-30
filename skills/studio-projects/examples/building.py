"""Create and reopen a single editable FI Building in a new library file."""

import argparse
import json
from pathlib import Path
import sys
import bpy

parser = argparse.ArgumentParser()
parser.add_argument("source", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument("--seed", type=int, default=13)
parser.add_argument("--form", type=int, choices=range(4), default=0)
parser.add_argument("--lod", type=int, choices=range(3), default=1)
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
if args.output.suffix.lower() != ".blend" or args.output.exists() or bpy.data.filepath:
    raise ValueError("Start a factory session and choose a new .blend output")
source = args.source.resolve()
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from projects import catalogue, select
from snapshots import verify

record = select(catalogue(), "P039")
verify(record, source)
name = "FI_Building"
with bpy.data.libraries.load(str(source / "FI_BuildingKit.blend"), link=False) as (
    available,
    selected,
):
    if name not in available.node_groups:
        raise ValueError("Missing FI_Building generator")
    selected.node_groups = [name]

obj = bpy.data.objects.new("District building", bpy.data.meshes.new("Footprint"))
bpy.context.scene.collection.objects.link(obj)
mod = obj.modifiers.new("Building", "NODES")
group = selected.node_groups[0]
ports = {
    s.name: s
    for s in group.interface.items_tree
    if s.item_type == "SOCKET" and s.in_out == "INPUT"
}
# Set defaults on this local copy before creating the first modifier instance.
for key, value in {"Form": args.form, "Seed": args.seed, "LOD": args.lod}.items():
    ports[key].default_value = value
mod.node_group = group
obj["credit"] = (
    "Adapted from FI ShipKit by Savannah (CC BY 4.0). See CREDITS.md and LICENSE-ASSETS."
)
obj["source"] = f"https://github.com/{record['repo']}/tree/{record['rev']}"
bpy.context.view_layer.update()
for image in bpy.data.images:
    if (
        image.source == "FILE"
        and image.filepath
        and not image.packed_file
        and image.users
    ):
        image.pack()
out = args.output.resolve()
out.parent.mkdir(parents=True, exist_ok=True)
bpy.data.libraries.write(str(out), {obj}, fake_user=True, compress=True)
# Reopen the library in a fresh scene and evaluate the actual saved modifier.
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(str(out), link=False) as (_, data):
    data.objects = ["District building"]
building = data.objects[0]
bpy.context.scene.collection.objects.link(building)
evaluated = building.evaluated_get(bpy.context.evaluated_depsgraph_get())
mesh = evaluated.data
assert len(mesh.polygons) > 10 and min(evaluated.dimensions) > 0
assert abs(min(v.co.z for v in mesh.vertices)) < 0.01
print(
    "STUDIO_BUILDING",
    json.dumps(
        dict(
            output=str(out),
            faces=len(mesh.polygons),
            dimensions=list(evaluated.dimensions),
            seed=args.seed,
            form=args.form,
            lod=args.lod,
        )
    ),
)
