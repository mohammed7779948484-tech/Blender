# Worked production examples

Run from the studio root after [Windows setup](windows.md). Start with a new project directory. Examples deliberately refuse to replace existing deliverables. Check the exit status after each command and stop that workflow on failure. The project tests create temporary fixtures. These examples create persistent outputs for review.

~~~powershell
$skill = "skills/studio-projects"
$projects = "$skill/scripts/projects.py"
$work = Join-Path $HOME "BlenderProjects\ProjectStudies"
py -3 -B skills/studio-setup/scripts/project.py "$work"
$factory = @("-b", "-t", "1", "--factory-startup", "--disable-autoexec", "--offline-mode", "--python-exit-code", "1")
~~~

## An editable building from an existing kit

Choose P039 for a science-fiction tower. Use P042 for a floor-based building or P046 for an approved local map extract. The [building script](../examples/building.py) loads one group into a private copy and sets socket defaults by name. It saves an object library, reopens it and evaluates its geometry. Append `District building` from the library's Object section in the working scene. A Blender object library need not contain a scene.

~~~powershell
$kit = py -3 -B $projects prepare P039 --apply | ConvertFrom-Json
if ($LASTEXITCODE -ne 0) { throw $kit.error }
& $env:BLENDER_EXE @factory --python "$skill/examples/building.py" -- $kit.source "$work\assets\models\Tower.blend" --form 0 --lod 1 --seed 13
~~~

The reference run measured 39 × 38.625 × 145.8 Blender units and 1,577 faces. Verify scale against your own environment. Inspect ground contact, texture dependencies and silhouette before instancing. Credit Savannah for FI ShipKit, include [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and identify changes. Read upstream `CREDITS.md` and `LICENSE-ASSETS`.

## From particles to a reopened liquid surface

P063 supplies physics and P064 reconstructs a surface. The [liquid example](../examples/liquid.py) stores positions and velocities in synchronized metre-scale samples. The [surface example](../examples/surface.py) runs outside Blender. The [import check](../examples/import_surface.py) verifies mesh validity, non-manifold edge count and reopened geometry.

~~~powershell
$flip = py -3 -B $projects test P063 --apply --out "$work\reports\flip.json" | ConvertFrom-Json
if ($LASTEXITCODE -ne 0) { throw "Inspect the ST-FLIP test" }
$surf = py -3.12 -B $projects test P064 --with-deps --apply --out "$work\reports\surface.json" | ConvertFrom-Json
if ($LASTEXITCODE -ne 0) { throw "Inspect the surface test" }
$cache = "$work\cache\pour-v1"
& $env:BLENDER_EXE @factory --python "$skill/examples/liquid.py" -- $flip.source $cache --frames 12
if ($LASTEXITCODE -ne 0) { throw "Liquid cache failed" }
py -3.12 -I -B "$skill/examples/surface.py" $cache "$cache\surface-06.obj" --library $surf.library --frame 6 --radius 0.026
if ($LASTEXITCODE -ne 0) { throw "Reconstruction failed" }
& $env:BLENDER_EXE @factory --python "$skill/examples/import_surface.py" -- "$cache\surface-06.obj" "$work\scene\Water-06.blend"
~~~

The CPU run wrote 12 samples of 1,200 particles at 24 fps. With the example's 0.075 m grid spacing, a test radius of 0.026 m produced 21,804 vertices and 43,572 triangles at frame 6. The imported surface had zero non-manifold edges. Inspect adjacent frames for popping, coverage and plausible volume before extending this to an animation. Calibrate the radius for any new particle spacing. Pin the backend and use a fresh cache when changing inputs.

## A separate Genesis World simulation

Use the P079 probe for the low-cost contour test. To run the separate [rigid-body example](../examples/genesis_drop.py), select an isolated x64 Python 3.12 environment. Install a suitable PyTorch wheel using the [official instructions](https://pytorch.org/get-started/locally/) and `genesis-world==1.7.0`. Keep this environment separate from splashsurf and Blender because native dependencies and versions differ. The Linux CPU test used PyTorch 2.9.1+cpu. The initial compilation can take several minutes.

~~~powershell
$sim = "D:\Tools\Genesis\Scripts\python.exe"
& $sim -I -B "$skill/examples/genesis_drop.py"
& $sim -I -B "$skill/examples/genesis_drop.py" --cuda
~~~

Use the second command only in a compatible CUDA environment. The script enforces the requested backend. In the CPU reference test a sphere fell from z = 1.0 to 0.985285 in five steps. Before exchanging a full trajectory, record units and time steps and check how the coordinate axes map to Blender.
