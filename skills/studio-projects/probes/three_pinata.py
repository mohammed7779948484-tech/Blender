from pathlib import Path
import os
import sys

source = Path(os.environ["STUDIO_SOURCE"])
sys.dont_write_bytecode = True

import subprocess
import shutil

node = shutil.which("node")
if not node:
    raise RuntimeError("Install Node.js and the project dependencies first.")
# Bundle the local TypeScript entry point with the already installed toolchain.
# Use a separate dependency directory to keep the source tree unchanged.
modules = Path(os.environ.get("STUDIO_NODE_MODULES", source / "node_modules"))
js = """
const path = require('node:path');
const [root, modules] = process.argv.slice(1);
const esbuild = require(path.join(modules, 'esbuild'));
const THREE = require(path.join(modules, 'three'));
esbuild.buildSync({entryPoints:[path.join(root, 'lib/src/index.ts')],
    bundle:true, platform:'node', format:'cjs', outfile:'probe.cjs',
    nodePaths:[modules]});
const {DestructibleMesh, FractureOptions} = require('./probe.cjs');
const mesh = new DestructibleMesh(new THREE.BoxGeometry(1,1,1),
    new THREE.MeshBasicMaterial(), new THREE.MeshBasicMaterial());
const pieces = mesh.fracture(new FractureOptions({fractureMethod:'voronoi',
    fragmentCount:4, seed:7, voronoiOptions:{mode:'3D'}}));
if (pieces.some(m => !m.geometry.attributes.position.count)) throw Error('Empty shard');
console.log(pieces.length);
"""
count = int(
    subprocess.check_output(
        [node, "-e", js, str(source), str(modules)], text=True
    ).splitlines()[-1]
)
assert count == 4
print("STUDIO_OK", count)
