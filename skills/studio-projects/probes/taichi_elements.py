from pathlib import Path
import os
import sys

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True

import taichi as ti
import numpy as np

sys.path.insert(0, str(source))
from engine.mpm_solver import MPMSolver

backend = os.getenv("STUDIO_BACKEND", "cpu")
arch = {"cpu": ti.cpu, "cuda": ti.cuda}[backend]
ti.init(arch=arch, cpu_max_num_threads=1, offline_cache=False, enable_fallback=False)
assert ti.lang.impl.current_cfg().arch == arch
sim = MPMSolver(res=(24, 24), max_num_particles=4096)
sim.add_cube(
    lower_corner=[0.35, 0.65], cube_size=[0.25, 0.18], material=MPMSolver.material_sand
)
initial = sim.particle_info()["position"]
for _ in range(3):
    sim.step(0.008)
final = sim.particle_info()["position"]
assert len(initial) == len(final) > 0
assert np.isfinite(final).all() and final[:, 1].mean() < initial[:, 1].mean()
print("STUDIO_OK", len(final), initial[:, 1].mean(), final[:, 1].mean())
