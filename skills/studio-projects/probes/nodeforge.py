import os
import sys
from pathlib import Path

root = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
import importlib.util

spec = importlib.util.spec_from_file_location("nodeforge", root / "__init__.py")
pkg = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = pkg
spec.loader.exec_module(pkg)
from nodeforge.compiler import create_expression_group

group = create_expression_group(
    "def amplify(x: Float):\n    return x * 2.0", "StudioGain"
)
assert any(n.bl_idname == "ShaderNodeMath" for n in group.nodes)
assert len(group.links) >= 2
print("STUDIO_OK", len(group.nodes), len(group.links))
