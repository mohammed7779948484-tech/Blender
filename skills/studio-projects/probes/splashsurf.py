from pathlib import Path
import os
import sys

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True

import numpy as np
import pysplashsurf as surf

particles = np.indices((7, 7, 7)).reshape(3, -1).T.copy().astype(np.float32) * 0.05
data, _ = surf.reconstruction_pipeline(
    particles,
    particle_radius=0.025,
    rest_density=1000.0,
    smoothing_length=2.0,
    cube_size=0.5,
    iso_surface_threshold=0.6,
)
mesh = data.mesh
assert data.nvertices > 0 and data.ncells > 0
assert np.isfinite(mesh.vertices).all() and mesh.triangles.max() < data.nvertices
print("STUDIO_OK", len(particles), data.nvertices, data.ncells)
