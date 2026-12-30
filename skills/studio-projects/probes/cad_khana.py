import os
import sys
from pathlib import Path

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))

sys.path.insert(0, str(source / "src"))
from build123d import Box, Pos
from cad_khana.mechanism.assertions import NoInterference

claim = NoInterference(a="left", b="right", name="clear")


def test(offset):
    return claim.evaluate(
        {"left": Box(2, 2, 2), "right": Pos(offset, 0, 0) * Box(2, 2, 2)}
    )


assert test(3).passed
collision = test(1)
assert not collision.passed
print("STUDIO_OK", collision)
