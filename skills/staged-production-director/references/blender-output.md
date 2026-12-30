# Blender checks, rendering and delivery

## Separate the checks

1. **Integrity.** Open a copy in a clean session. Check material images, fonts, external libraries loaded through Link, movies, caches and UDIM tiles. Verify what Pack Resources actually included. If portability is required, copy the package to another location and reopen it there with the original paths unavailable.
2. **Geometry.** Measure dimensions, contact, intersections and evaluated transforms. Include mirrors, projecting trim and other extremities in clearance checks. Inspect turns and short overlaps between sampled frames.
3. **Framing.** Check the required subject parts over the intended range. Inspect occlusion visually.
4. **Image and timing.** Compare one full-resolution image from every main state with the reference. Watch the complete preview at project speed. Check a continuous sequence across the hardest transition at delivery settings. Keep low-cost preview overrides separate from production settings.
5. **Distribution.** Decode the delivered file independently and compare it with the requested format.

## Optional framing audit

These Bash examples run from the project root using fresh `proofs/`, `frames/` and `delivery/` directories. In a Studio workspace use `reports/` for JSON, `previews/` for review images and `renders/` for the frame sequence. Update both the Blender and FFmpeg paths together. Set BLENDER to the executable, SKILL to the director directory and SHOT to a saved working copy. Replace Label, frames 24–90 and the report path. Omit object options for a general camera and scene report.

```bash
"$BLENDER" --factory-startup --disable-autoexec -b "$SHOT" --python-exit-code 1 \
  -P "$SKILL/scripts/shot_audit.py" -- --object "Label" --start 24 --end 90 \
  --margin 0.03 --out proofs/label.json
```

- The audit projects evaluated bounds after transforms and constraints in the active View Layer, through the active camera. Use exact geometry object names and repeat `--object` for parts visible over the same interval. Check individual collection members and critical extremities separately. Choose a new report filename on each run. The audit leaves the saved scene unchanged.
- Inspect `flagged_frames` and `edge_distance` in left, bottom, right, top order, as fractions of the frame. Negative margins indicate an overshoot for objects in front of the camera. Investigate `depth_clip` first. The default `--step` is 1. The end frame is included.
- Inspect `assets.unresolved`, `assets.manual` and `scene_step`. The audit covers standard perspective and orthographic cameras without Render Border or Multi-View. Conservative bounds may overreport. Check occlusion, transparency, cache dependencies, collection visibility, distortion and composite edges yourself. Inspect panoramic and cropped renders directly.

## Sample before scheduling

Replace frame 145 with a demanding frame from your shot. The example sets each image dimension to 50% and uses three samples in a temporary Cycles process. Use it to judge composition only. Review File Output nodes so the test cannot overwrite existing passes.

```bash
"$BLENDER" --factory-startup --disable-autoexec -b "$SHOT" --python-exit-code 1 \
  --python-expr 'import bpy; s=bpy.context.scene; s.render.resolution_percentage=50; s.cycles.samples=3' \
  -F PNG -o "$PWD/proofs/test_####" -f 145
```

Follow the [review guide](review.md). Measure time and noise at the requested settings before predicting delivery cost. For a quick Adaptive Sampling preview, compare a Noise Threshold of 0.03–0.05 with a lower value while keeping the maximum sample count fixed. Evaluate denoising with albedo and normal data where supported. Try Persistent Data for stable assets if memory permits. Compare memory, post-warm-up render time and detail in motion. Check available storage before scheduling.

## Resumable rendering

Confirm frame range, frame step, camera, passes, color settings, free space and output path. Use PNG for finished display frames or EXR for scene-linear compositing. Save final settings in the working copy. Use an empty folder for each attempt and keep lighting and timing versions separate. The example uses one camera. For a multilayer composite, retain the intended EXR settings instead of forcing PNG.

```bash
"$BLENDER" --factory-startup --disable-autoexec -b "$SHOT" \
  -F PNG -o "$PWD/frames/frame_####" -a
```

Blender processes options in order. Put file-specific settings after the project path. Place `-a` or `-f 42,86..90` last. Inspect the first images before committing to the long run. After an interruption decode the existing images and identify missing, corrupt or undersized frames. Preserve the originals, rerender only the affected ranges and verify sequence continuity.

## Encode and verify

For a 192-frame display-ready PNG sequence starting at 1 at 24 fps, use even output dimensions for YUV 4:2:0. Replace the starting number, frame count and rate with the actual values. Preserve fractional rates such as `24000/1001` when applicable. Check that PNGs already carry the desired display transform. Apply that transform once to linear EXR frames before display encoding. This example produces a silent review copy.

```bash
ffmpeg -n -v error -framerate 24 -start_number 1 -i frames/frame_%04d.png \
  -frames:v 192 -c:v libx264 -pix_fmt yuv420p -crf 16 -movflags +faststart delivery/shot.mp4
ffprobe -v error -count_frames -select_streams v:0 \
  -show_entries stream=codec_name,width,height,avg_frame_rate,nb_read_frames,duration,pix_fmt delivery/shot.mp4
ffmpeg -v error -xerror -i delivery/shot.mp4 -f null -
```

Compare decoded frame count, dimensions, duration and color appearance with the brief even after a successful encoder exit. Watch the full result at normal speed and inspect the opening, fastest passage, reveal and ending. If FFmpeg is unavailable, import the sequence into the Video Sequencer in a separate project, set the exact rate and color transform and verify the exported movie. When audio is requested, mix the authorized source in the Video Sequencer or FFmpeg and verify synchronization, duration and channel layout.

For transparency use Film Transparent and PNG RGBA. Check the edges over a light and a dark background, including the receiving application’s alpha interpretation. If a movie with alpha is required, test a suitable MOV path such as `-c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le` with the destination player. The H.264 example drops alpha.
