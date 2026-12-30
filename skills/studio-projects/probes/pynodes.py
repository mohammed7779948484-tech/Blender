import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(root))
import pynodes

assert Path(pynodes.__file__).resolve().is_relative_to(root.resolve())
print("STUDIO_OK", pynodes.__name__)
