from pathlib import Path
import os
import sys

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True

import bpy

import hashlib
from io import BytesIO
from zipfile import ZipFile

# Only the matching native core is required from the release. Use the reviewed
# Python source from the repository. Never install into Blender's own runtime.
digests = {
    "win32": "17b27f70f799ca446b62f89ef17773985efba091f71ea50cd1450087e3bac650",
    "linux": "6e4809257e78c1773b0ae59fe3d0d039776a895f6c59287851334fa6ae428716",
}
archive = Path(os.environ["STUDIO_MOLECULAR_ZIP"])
if sys.version_info[:2] != (3, 13) or sys.platform not in digests:
    raise RuntimeError(
        "The reviewed Molecular+ core requires Python 3.13 on x64 Windows or Linux."
    )
raw = archive.read_bytes()
if hashlib.sha256(raw).hexdigest() != digests[sys.platform]:
    raise RuntimeError("Unexpected Molecular+ release digest.")
import importlib.util

with ZipFile(BytesIO(raw)) as z:
    wheel = next(n for n in z.namelist() if n.endswith(".whl"))
    with ZipFile(BytesIO(z.read(wheel))) as core_wheel:
        core_wheel.extractall(Path.cwd() / "native")
sys.path.insert(0, str(Path.cwd() / "native"))
from molecular_core import core

spec = importlib.util.spec_from_file_location("molecularplus", source / "__init__.py")
addon = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = addon
spec.loader.exec_module(addon)
addon.register()
from molecularplus import simulate

ctx = bpy.context
scene = ctx.scene
cube = ctx.object
cube.location.z = 3
bpy.ops.object.particle_system_add()
settings = cube.particle_systems[0].settings
settings.count = 200
settings.frame_start = settings.frame_end = 1
settings.normal_factor = 0.0
settings.mol_active = True
settings.mol_links_active = True
scene.frame_set(1)
buf = scene.mol_exportdata
buf.clear()
buf.append([scene.render.fps, 0, 0, 0, 1])
simulate.pack_data(ctx, True)
count = core.init(buf)
try:
    assert count == settings.count
    heights = []
    for frame in range(1, 11):
        scene.frame_set(frame)
        buf.clear()
        simulate.pack_data(ctx, False)
        data = core.simulate(buf)
        obj = cube.evaluated_get(ctx.evaluated_depsgraph_get())
        particles = obj.particle_systems[0].particles
        particles.foreach_set("velocity", data[1][0])
        heights.append(sum(p.location.z for p in particles) / count)
    assert heights[-1] < heights[0]
finally:
    core.memfree()
print("STUDIO_OK", count, heights[0], heights[-1], data[4])
