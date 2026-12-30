import os
import sys
from pathlib import Path

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))

sys.path.insert(0, str(source / "src"))
from shader_agent.dsl.graph import ShaderGraph

text = """node body ShaderNodeBsdfPrincipled
in Roughness = 0.4
node out ShaderNodeOutputMaterial
link body.BSDF -> out.Surface"""
graph = ShaderGraph.from_dsl(text)
assert not graph.errors and len(graph.links) == 1
assert ShaderGraph.from_dsl(graph.to_dsl()).to_dsl() == graph.to_dsl()
assert ShaderGraph.from_dsl(text.replace("body.BSDF", "unknown.BSDF")).errors
print("STUDIO_OK", len(graph.nodes), len(graph.links))
