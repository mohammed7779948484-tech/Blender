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

Use the project's existing folders and preserve a recovery version. Separate source, assets, checks, evidence, frames and delivery. Keep scene changes in named Outliner collections such as Environment, Vehicles, Camera, Lighting and FX. Check view layer exclusions. Use relative paths for portable assets. Measure a familiar object before changing `scale_length`. Unit display alone does not resize geometry.

For a new eight-second test at 24 fps, adapt these settings to the brief. Never apply example defaults blindly to an existing shot.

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

The effective frame rate is `fps/fps_base`. Frames 1–192 encode eight seconds at 24 fps. The first and last sample times are 191/24 seconds apart. Preserve the distinction when computing velocity. Use EXR when the composite requires scene-linear data or extra passes.

## Inspect imported data

- Choose Append for a local copy or Link for a managed dependency. With `bpy.data.libraries.load`, load only required data and link objects or collections into the scene. Check FBX and GLB axis, unit and material conversion.
- Inspect Face Orientation, overlapping surfaces, missing textures, transforms and origin placement. Match dimensions before rigging. Keep an unmodified source.
- Test armature, shape keys and animation in a sample pose. Inspect rest position and deformation. Static placement can hide a broken rig.

## Build for the camera

1. **Layout.** Compare a clay material override to the reference. Check horizon, perspective and clearances.
2. **Previs.** Test travel and extreme poses with proxies. Determine the nearest view before detailing.
3. **Modeling.** Preserve editable modifiers. Compare Mirror, Bevel and Weighted Normal results in stack order. Check actual evaluated geometry.
4. **Dressing.** Use Geometry Nodes and Instance on Points with repeatable seeds and exclusions. Realize Instances only when downstream operations need unique geometry.
5. **Look development.** Use the correct color space for albedo. Read normal and height data as Non-Color. Feed Normal Map into the Bump node's Normal input, height into Height and the result into Principled BSDF. Compare under two lights.
6. **Lighting.** Establish the dominant direction before fill and accent sources. Test each contribution using the [craft guide](blender-craft.md).
7. **Animation.** Separate travel controls, orientation and camera data. Use the Timeline, Dope Sheet and Graph Editor to inspect timing, interpolation and drift.
8. **Simulation.** Test collision shape, scale, solver accuracy and cache range on a short segment. Bake after motion is stable. Reopen the result.
9. **Finishing.** Compare the composite against the original at display size. Inspect demanding frames and a continuous sequence.

## Version-sensitive operations

| Area | Inspect before editing |
|---|---|
| Principled BSDF | Read `[i.name for i in node.inputs]`. Verify names such as Transmission Weight, Coat Weight and Emission Color. |
| Animation | Prefer `keyframe_insert`. Inspect the active Action Slot and Channelbag before editing curves. Avoid assuming `action.fcurves` exists or targets the right slot. |
| Compositor | Check `hasattr(s, "compositing_node_group")`. On the group API verify the image interface and Render Layers to Group Output connection. On older builds inspect `s.node_tree` and Composite. |
| Renderer | Verify installed engine identifiers and device selection. Check reflection, transparency and volume behavior in the chosen Cycles or EEVEE version. |

Finish with [render and delivery checks](blender-output.md).
