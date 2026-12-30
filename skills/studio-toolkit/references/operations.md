# Run one operation or a recipe

Run commands from studio-toolkit with host Python. Set `BLENDER_EXE` if the executable is outside PATH. The runner opens Blender with automatic code execution disabled. A new project starts empty. With `--input`, operations are added to a derived copy of a saved file. Choose fresh paths for all outputs. The optional 16:9 Cycles preview applies temporary settings after saving.

~~~powershell
py -3 scripts/execute.py examples/metro.json --out D:\Shots\Orbit-v01.blend --preview D:\Shots\Orbit-v01.png --frame 72
py -3 scripts/execute.py examples/bottle.json --out D:\Shots\Verdant-v01.blend --preview D:\Shots\Verdant-v01.png --frame 84 --width 1152 --samples 220
py -3 scripts/execute.py examples/street.json --out D:\Shots\Street-v01.blend
py -3 scripts/execute.py examples/panel.json --input D:\Shots\Street-v01.blend --out D:\Shots\Street-v02.blend
~~~

The `panel.json` example requires a verified installation of row 210. In a JSON recipe, order operations by dependency. A new scene uses meters, scene-linear RGB values and 24 fps by default.

~~~json
[
  {"op":"window","args":{"name":"Lobby","panes":4,"width":2.4}},
  {"op":"paint","args":{"object_name":"Glass","name":"Smoked","color":[0.04,0.12,0.18],"roughness":0.18}},
  {"op":"area","args":{"power":440,"size":4}},
  {"op":"camera","args":{"location":[3,-6,2],"target":[0,0,1.5],"lens":45}}
]
~~~

## Operation contracts

| Operation | Inputs | Scope and check |
|---|---|---|
| window, street, skyline, platform | Window position, width and panes, street blocks, skyline seed or platform length | Procedural masses at realistic scale. Refine near-camera details separately. |
| coach, travel | Shared train name, length, location, distance and frames | Decelerated Y travel with independent wheels. Curved steering needs a separate solution. |
| plant, scatter | Plant location and height or object_name, count, seed, low, high and exclusions | Linked copies. Each [xmin,ymin,xmax,ymax] exclusion tests centers only. Check actual spacing. |
| paint | object_name, name, color, roughness, metallic, emission | Existing material names are reused. Choose a unique name for a new material. |
| area, daylight | Light position, target, power and size or an environment setup | daylight replaces the world and changes color display. Protect approved lighting. |
| bottle | name, height, radius, title, subtitle, tint, density, fill | Hollow glass with liquid, collar, stopper and a wrapped label. Dimensions are meters and density is per meter. Check that the title fits the label. |
| stone, sweep | Surface size, color and scale, then target, frames, distance and gray | Dark product set and a strip reflection that moves across the "Gloss" collection only. sweep replaces the world and changes color display. |
| camera | location, target, lens and optional end, end_target, frames, fstop | Makes a camera active and keys position and rotation separately. Inspect occlusions. |
| simulate | object_name, kind (ACTIVE, PASSIVE or CLOTH) and mass | Configures simulation. Verify geometry and bake separately. |
| asset | plan requires 202, tree 72, bolt 137, window, door, room, stairs, shelves and column 63 | Check registered add-on operations, new geometry, scale and placement. |
| svg_path, editorial | SVG path data and scale, or named cuts and frame durations | Row 208 builds a curve. Row 209 creates markers and internal OTIO text. Full SVG documents and media generation are outside scope. |
| panel | Row 210, intensity, new_rig | Creates a rig and panel and sets node intensity. Use false for an existing studio. |
| shake | Row 204 and an active camera | Adds a shake layer. Compare sampled motion before accepting. |
| car_rig | Row 201 | Creates a control rig. Bind the parts, align axes and test movement and baking. |

## Direct Blender Python

Add the trusted scripts directory to the import path and call the intended function. Use unique names. Avoid rerunning initialization on an accepted scene. If Blender is in Edit Mode or Pose Mode, preserve any work in progress and switch deliberately to Object Mode before creating objects. Keep `recipe_worker` out of the live session.

~~~python
import sys

sys.path.insert(0, r"C:\Studio\Blender-AI-Studio\skills\studio-toolkit\scripts")
import catalogue

catalogue.libs()
import studio_tools as st

bay = st.window(name="BayWest", width=2.2, height=1.6, panes=3)
assert len(bay.children) == 7
~~~

Inspect the implementation in `scripts/studio_tools/` for exact parameters. Test new reusable functions with a small deterministic example and measure the evaluated result. Keep probe setup separate from project code. The scripts under `scripts/probes/` use their own temporary scenes and may depend on the factory cube. Import production operations from `studio_tools` rather than reusing a test as an adapter.

## Recheck the examples

~~~powershell
& $env:BLENDER_EXE --factory-startup --disable-autoexec -b D:\Shots\Orbit-v01.blend --python-exit-code 1 -P tests/metro_check.py
& $env:BLENDER_EXE --factory-startup --disable-autoexec -b D:\Shots\Verdant-v01.blend --python-exit-code 1 -P tests/bottle_check.py
py -3 ../blender-core/scripts/run_in_blender.py --blend D:\Shots\Orbit-v01.blend --tool qa_check --require-pass -- --objects "Cab shell" "Wraparound glass" "Apron"
~~~

Review the [Orbit](../../staged-production-director/references/metro.md) and [Verdant](../../staged-production-director/references/product-shot.md) case studies to see which visual decisions the measurements support.
