from pathlib import Path
import os
import sys

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True


import importlib.util

spec = importlib.util.spec_from_file_location("st_flip", source / "__init__.py")
addon = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = addon
spec.loader.exec_module(addon)
addon.register()

from st_flip import stflip
import numpy as np

params = stflip.Params(
    resolution=(10, 10, 10),
    dx=0.1,
    gravity=(0, 0, -2),
    frame_dt=1 / 24,
    particles_per_cell=2,
    seed=103,
)
backend = os.getenv("STUDIO_BACKEND", "cpu")
assert backend in {"cpu", "cuda"}
solver = stflip.STFLIPSolver(params, backend)
assert solver.be.is_gpu == (backend == "cuda")
block = np.zeros(params.resolution, dtype=bool)
block[2:6, 3:7, 5:8] = True
count = solver.add_liquid_mask(block)
start = solver.get_render_particles()[0][:, 2].mean()
for _ in range(4):
    solver.step_frame()
positions, speeds = solver.get_render_particles()
end = positions[:, 2].mean()
assert count == len(positions) == 96
assert np.isfinite(positions).all() and end < start
addon.unregister()
print("STUDIO_OK", count, start, end)
