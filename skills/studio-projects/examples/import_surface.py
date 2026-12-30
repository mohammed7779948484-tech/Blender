"""Import one Z-up metre-scale fluid surface into a fresh scene and reopen the saved file."""

from pathlib import Path
import sys
import bpy
import bmesh

source, dest = [Path(p).resolve() for p in sys.argv[sys.argv.index("--") + 1 :]]
if bpy.data.filepath or dest.exists() or dest.suffix.lower() != ".blend":
    raise ValueError("Use a new scene and a new .blend output")
bpy.ops.wm.read_factory_settings(use_empty=True)
result = bpy.ops.wm.obj_import(
    filepath=str(source), forward_axis="NEGATIVE_Y", up_axis="Z"
)
assert result == {"FINISHED"} and len(bpy.context.selected_objects) == 1
obj = bpy.context.selected_objects[0]
mesh = obj.data
assert not mesh.validate() and len(mesh.polygons) > 0
bm = bmesh.new()
bm.from_mesh(mesh)
open_edges = sum(not edge.is_manifold for edge in bm.edges)
bm.free()
assert open_edges == 0, (
    f"{open_edges} non-manifold edges. Inspect the cache and radius."
)
obj.name = "Reconstructed liquid"
for face in mesh.polygons:
    face.use_smooth = True
counts = len(mesh.vertices), len(mesh.polygons)
dest.parent.mkdir(exist_ok=True, parents=True)
bpy.ops.wm.save_as_mainfile(filepath=str(dest))
bpy.ops.wm.open_mainfile(filepath=str(dest), use_scripts=False)
obj = bpy.data.objects["Reconstructed liquid"]
assert counts == (len(obj.data.vertices), len(obj.data.polygons))
print("STUDIO_IMPORT", counts, open_edges, list(obj.dimensions))
