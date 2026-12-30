from pathlib import Path
import os
import sys

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True

sys.path.insert(0, str(source / "src"))
from quincaillerie.cli import main
from pxr import Usd

main(["generate", "nut", "M10", "--nominal"])
files = list(Path.cwd().rglob("*.usd*"))
assert files
stage = Usd.Stage.Open(str(files[0]))
assert stage and stage.GetDefaultPrim()
print("STUDIO_OK", files[0].name, len(list(stage.Traverse())))
