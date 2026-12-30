import genesis as gs
from importlib.metadata import version

assert version("genesis-world") == "1.7.0"
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--cuda", action="store_true")
gpu = parser.parse_args().cuda
if gpu:
    import torch

    assert torch.cuda.is_available()
gs.init(backend=gs.cuda if gpu else gs.cpu, logging_level="error", seed=3)
try:
    assert gs.backend == (gs.cuda if gpu else gs.cpu)
    scene = gs.Scene(show_viewer=False)
    ball = scene.add_entity(gs.morphs.Sphere(pos=(0, 0, 1.0), radius=0.1))
    scene.build()
    before = float(ball.get_pos()[-1])
    for _ in range(5):
        scene.step()
    after = float(ball.get_pos()[-1])
    assert 0 < after < before
    print("STUDIO_OK", gs.backend, before, after)
finally:
    gs.destroy()
