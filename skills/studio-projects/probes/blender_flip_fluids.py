from pathlib import Path
import os
import sys

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True

import struct
from itertools import product
from ffengine.fluidsimulation import FluidSimulation

sim = FluidSimulation(16, 16, 16, 0.1)
sim.max_thread_count = 1
points = list(product((0.6, 0.65, 0.7, 0.75), repeat=3))
raw = b"".join(struct.pack("fff", *xyz) for xyz in points)
sim.load_marker_particle_data(len(points), raw, bytes(len(raw)))
sim.add_body_force(0, 0, -9.81)
sim.initialize()
assert sim.is_initialized() and sim.get_num_marker_particles() == len(points)
for _ in range(3):
    sim.update(1 / 24)
xyz = sim.get_marker_particle_positions()
mean_z = sum(p.z for p in xyz) / len(xyz)
assert sim.get_current_frame() == 3 and mean_z < 0.675
print("STUDIO_OK", len(xyz), sim.get_current_frame(), mean_z)
