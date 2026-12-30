import os
import sys
from pathlib import Path

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))

sys.path.insert(0, str(source / "blender"))
import noisemaker_blender as nm
from noisemaker_blender import api

nm.register()
program = api.compile("search synth\nnoise(seed: 1).write(o0)\nrender(o0)")
count = len(program.graph().passes)
assert count > 0
nm.unregister()
print("STUDIO_OK", count)
