import os
import sys
from pathlib import Path

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))

sys.path.insert(0, str(source / "src"))
import lighting

rig = lighting.build_lights()
lighting.update_caustics(rig, 0.25)
time_value = rig["sun_nodes"]["t_live"].outputs[0]
baseline = time_value.default_value
lighting.update_caustics(rig, 0.75)
assert time_value.default_value != baseline
nodes = rig["sun"].data.node_tree.nodes
assert len(nodes) > 10
print("STUDIO_OK", len(nodes), baseline, time_value.default_value)
