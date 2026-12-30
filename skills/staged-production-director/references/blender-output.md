# Blender checks, rendering and delivery

## Separate the checks

1. **Integrity.** Reopen a copy and resolve libraries, caches, UDIM tiles, fonts and other external assets. Verify what Pack Resources actually included.
2. **Geometry.** Measure dimensions, contact, intersections and evaluated transforms.
3. **Framing.** Check the required subject parts over the intended range. Inspect occlusion visually.
4. **Image and timing.** Inspect representative full-resolution frames and continuous playback.
5. **Distribution.** Decode the delivered file independently and compare it with the requested format.

## Optional framing audit

These Bash examples assume a working directory with fresh output folders. Set BLENDER to the executable, SKILL to the director directory and SHOT to a saved working copy. Replace Label, frames 24–90 and the report path. Omit object options for a general camera and scene report.

```bash
"$BLENDER" --factory-startup --disable-autoexec -b "$SHOT" --python-exit-code 1 \
  -P "$SKILL/scripts/shot_audit.py" -- --object "Label" --start 24 --end 90 \
  --margin 0.03 --out proofs/label.json
```

- Use exact object names and repeat `--object` for additional parts. Check critical extremities individually. The audit leaves the saved scene unchanged.
- Inspect `flagged_frames` and `edge_distance` in left, bottom, right, top order, as fractions of the frame. Negative margins indicate an overshoot for objects in front of the camera. Investigate `depth_clip` first. The default `--step` is 1. The end frame is included.
- Inspect `assets.unresolved`, `assets.manual` and `scene_step`. The audit covers standard perspective and orthographic cameras without Render Border or Multi-View. Conservative bounds may overreport. Check occlusion, transparency, cache dependencies, collection visibility, distortion and composite edges yourself. Inspect panoramic and cropped renders directly.

## Sample before scheduling

Adapt frame 145 to an actual demanding frame. This quick Cycles preview measures composition. Review File Output nodes so the test cannot overwrite existing passes.

```bash
"$BLENDER" --factory-startup --disable-autoexec -b "$SHOT" --python-exit-code 1 \
  --python-expr 'import bpy; s=bpy.context.scene; s.render.resolution_percentage=50; s.cycles.samples=3' \
  -F PNG -o "$PWD/proofs/test_####" -f 145
```

Follow the [review guide](review.md). Measure time and noise at the requested settings before predicting delivery cost. For an initial adaptive sampling comparison, test 0.03–0.05 and inspect detail. Evaluate denoising with albedo and normal data. Compare memory use when testing Persistent Data.

## Resumable rendering

Confirm frame range, frame step, camera, passes, color settings, free space and output path. Use PNG for finished display frames or EXR for scene-linear compositing. Keep each render version separate.

```bash
"$BLENDER" --factory-startup --disable-autoexec -b "$SHOT" \
  -F PNG -o "$PWD/frames/frame_####" -a
```

Blender processes options in order. Place `-a` or `-f 42,86..90` last. Check the first files, then identify missing, corrupt or undersized frames. Rerender missing ranges and verify sequence continuity.

## Encode and verify

For a 192-frame display-ready PNG sequence starting at 1 at 24 fps, use even output dimensions for YUV 4:2:0. Apply the intended display conversion to linear EXR frames first. This example produces a silent review copy.

```bash
ffmpeg -n -v error -framerate 24 -start_number 1 -i frames/frame_%04d.png \
  -frames:v 192 -c:v libx264 -pix_fmt yuv420p -crf 16 -movflags +faststart delivery/shot.mp4
ffprobe -v error -count_frames -select_streams v:0 \
  -show_entries stream=codec_name,width,height,avg_frame_rate,nb_read_frames,duration,pix_fmt delivery/shot.mp4
ffmpeg -v error -xerror -i delivery/shot.mp4 -f null -
```

Confirm video dimensions, duration, decoded frame count and color appearance. Watch the beginning, fastest passage, reveal and ending at normal speed. When audio is requested, mix the authorized source in the Video Sequencer or FFmpeg and verify synchronization, duration and channel layout.

For transparency use Film Transparent and PNG RGBA. If a movie with alpha is required, test a suitable MOV path such as `-c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le` with the destination player. The H.264 example drops alpha.
