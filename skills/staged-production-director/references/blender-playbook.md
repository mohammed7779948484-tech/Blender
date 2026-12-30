# Building a shot in Blender

Use the shot brief to pick an entry point. The director shares only the relevant assignment with the implementer.

| Starting point | First action | Continue when |
|---|---|---|
| Saved scene | Open a copy with the original camera and lights. Locate hero, colliders and missing surfaces. | A matched frame establishes the baseline and protected work. |
| New shot | Set scale, color, dimensions and time. Add a camera, blocks and one light. | The idea reads in a clay preview. |
| Supplied asset | Inspect one asset and its dependencies before integrating it. | Scale, axes, joints and materials survive the nearest view. |
| UI or infographic | Build the longest text and largest value at target size. | Text clears safe margins and the scale is honest. |
| Blender unavailable | Provide an authorized plan or runnable source and identify pending checks. | Report exactly what ran. A script alone cannot establish render success. |

Compare `blender --version` with `bpy.app.version_string` in the session. The executable on PATH may differ from the editor. Verify file compatibility. Use short connector operations and inspect each response. Run long renders separately when possible and monitor logs.

## Protect the source

Save a derived working file early and keep a recovery version. Respect the project's existing folders. Resolve paths from a single project root.

| Purpose | Studio workspace | Standalone shot layout used in older examples |
|---|---|---|
| Editable scene | `scene/` or `shots/` | A separate working file in the shot root |
| Source and assets | `src/` and `assets/` | `src/` and `assets/` |
| Checks and measurements | `src/validation/` and `reports/` | `checks/` and `proofs/` |
| Review images and frame sequence | `previews/` and `renders/` | `proofs/` and `frames/` |
| Verified output | `delivery/` | `delivery/` |

- Rebuild from a clean input or update only the collection your module owns. Run assembly twice. Compare object counts, names, data links and transforms to detect accidental duplicates.
- Organize the Outliner into functional collections such as Environment, Vehicles, Camera, Lighting and FX. Keep collision meshes and measurement guides out of the render. Inspect actual visibility and exclusions in the active View Layer.
- Record camera names, focal lengths, `scale_length`, forward axis and ground elevation. Measure a familiar world-space dimension before changing scene units. Changing display units alone cannot resize geometry. Use relative paths for portable assets.

For a new eight-second test at 24 fps, adapt these settings to the brief. Set an active camera before rendering. Preserve settings in an existing shot. The sample uses the standalone folder layout. Blender resolves `//` relative to the saved file, so for a file directly under `scene/` use `//../renders/frame_` to target the project renders directory.

```python
import bpy
s = bpy.context.scene
s.unit_settings.system = 'METRIC'
s.unit_settings.scale_length = 1.0
r = s.render
r.engine = 'CYCLES'
r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100
r.fps, r.fps_base = 24, 1.0
s.frame_start, s.frame_end, s.frame_step = 1, 192, 1
r.image_settings.file_format = 'PNG'
r.image_settings.color_mode = 'RGB'
r.filepath = '//frames/frame_'
s.cycles.use_adaptive_sampling = True
s.cycles.use_denoising = True
```

The effective frame rate is `fps/fps_base`. Frames 1–192 encode eight seconds at 24 fps. The first and last sample times are 191/24 seconds apart. Use the 191/24 interval when deriving average velocity from the endpoint positions. Check pixel aspect as well as output dimensions. Recompose for portrait delivery and reserve space for platform controls. Prefer scene-linear EXR for grading or extra passes. See the output guide for alpha handling.

## Inspect imported data

- Choose Append for a local copy or Link for a managed dependency. With `bpy.data.libraries.load`, load only required data and link the imported collection once. Preserve parent-child relationships, local transforms and library dependencies. Check FBX and GLB axis, unit and material conversion.
- Inspect Face Orientation, overlapping surfaces, missing textures, negative scale, transforms and origin placement. Open the materials and check image and node references. Relink missing sources and record temporary substitutes. Preserve rigged hierarchies during inspection. Match dimensions before rigging. Keep an unmodified source.
- Inspect the Armature, weights, rest pose and Shape Keys. Resolve an unintended T-pose and test a deformed pose before committing to character motion. For a single mesh, test separation or rigging on a copy first. Use a lightweight variant for the background.
- Check the simplified hero from the front, back and closest viewing position. A rooftop descent also exposes roofs and rear faces that a street-level still may never show.

## Build for the camera

1. **Layout.** Place the camera and major masses. Establish perspective with camera distance before refining lens coverage. Use Material Override in a separate review layer for the clay comparison. Protect transparent areas where an opaque override would hide the interior. Check the horizon, scale and clearances against the reference.
2. **Previs.** Animate proxies through the route and extreme poses. Inspect both a plan view and the shot camera. Lock passing distances before decorating. Use projected size in the closest view to decide which proxies need replacement.
3. **Modeling.** Build primary forms, seams and thickness before fine detail. Keep modifiers editable. Test Mirror with center merging before Bevel. Compare the reflection with and without Weighted Normal on flat hard-surface panels. Inspect the evaluated mesh from an oblique angle for intersections and wall thickness.
4. **Dressing.** Distribute related asset families. In Geometry Nodes, keep point generation, exclusion masks and Instance on Points separate. Use stable IDs and a repeatable seed for variation. Exclude paths and openings. Check the count when quantity carries meaning. Use Realize Instances only when downstream operations need independent geometry.
5. **Look development (lookdev).** Test one hero material under fixed light and then in the shot. Use the correct color space for albedo. Read normal and height data as Non-Color. Feed Normal Map into the Bump node's Normal input, height into Height and the result into Principled BSDF. Check that the two maps do not exaggerate the same relief twice. For actual displacement, inspect engine support, displacement method and subdivision density.
6. **Lighting.** Start with the key alone, then the environment, then any required fill and rim. Give each source a job and save a comparison. Revisit a material when the lighting reveals an error. See the [craft guide](blender-craft.md).
7. **Animation.** Use an Empty for the root and a second one for a local joint where appropriate. Block key poses on the Timeline. Check timing in the Dope Sheet, then interpolation, acceleration and drift in the Graph Editor. Separate camera travel and rotation from the focal length in Camera Data. Add markers for reveal, pass and exit.
8. **Simulation.** On a safe copy, verify scale, Collision Shape, margins, substeps and start time. Solve a short segment first. After motion is stable, bake the full range including preroll. Record the cache path and scene version. Reopen the result. Recompute affected caches when inputs change. If an editable simulation is required, obtain agreement before substituting hand animation.
9. **Finishing.** Isolate each pass before blending. Lock the view transform and compare actual output at display size. Reopen the saved shot in a clean process and confirm constraints, materials, fonts and timing before a long render. Inspect demanding frames and a continuous sequence.

## Version-sensitive operations

| Area | Inspect before editing |
|---|---|
| Principled BSDF | Read `[i.name for i in node.inputs]`. Verify names such as Transmission Weight, Coat Weight and Emission Color. |
| Animation | Call `keyframe_insert` on the property owner. Inspect the active Action Slot and Channelbag before editing curves. Avoid assuming `action.fcurves` exists or targets the right slot. When an Action is shared, edit only the channels belonging to the intended owner. |
| Compositor | Check `hasattr(s, "compositing_node_group")`. On the group API verify the image interface and Render Layers to Group Output connection. On older builds inspect `s.node_tree` and Composite. Preserve the existing graph and other outputs. |
| Renderer | Verify installed engine identifiers and device selection. Render a sample on the intended device. Check the selected and enabled compute device and scene memory in Cycles. Reassess glass, shadows, reflections and volume response when moving to EEVEE. Document the effect of an engine change. |

Finish with [render and delivery checks](blender-output.md). If a test fails, revisit the nearest decision that explains it and preserve unrelated approvals.
