# Orbit train arrival

This Blender 5.2.6 exercise includes an [actual frame](../../studio-toolkit/examples/Orbit.png), [editable scene](../../studio-toolkit/examples/Orbit.blend) and [recipe](../../studio-toolkit/examples/metro.json). The original exercise checked 72 frames programmatically and inspected the final image visually. Full-motion quality needs playback review.

| Observation | Action | Acceptance evidence |
|---|---|---|
| Nose curvature defines the train | Loft graduated sections. Separate glazing and apron from the shell. | A continuous shoulder reflection and a distinct lamp edge |
| Paint and shell appeared to intersect | Adjust lower section widths and offset the end of the trim. | Check all three parts for overlap and inspect the resulting curve. |
| Empty background between posts | Add distant buildings in a separate module fixed to the environment. | Readable skyline without hiding the destination board |
| Wheels risk sliding | Use signed travel divided by radius for rotation. | Travel of 3 m, radius of 0.38 m and hub 0.38 m above the rail |
| Both camera and train move | Aim at an independent target and project four points per frame. | Points remain in frame. Inspect occlusions separately. |

## Example correction brief

> Open the version that passed the camera check. Lock camera position, platform and timing. In the vehicles module, adjust the front sections where the orange apron ends and separate the coincident rear face from the shell. Keep materials unchanged. Return a new scene, frame 72 from the same camera and a `qa_check` report for Cab shell, Wraparound glass and Apron. List remaining warnings.

## How to interpret the result

This brief illustrates the decision after a review. Use the actual observation from the current revision when writing the next assignment. The three-part check passed with a warning that the lowest selected point was at `z = 0.72 m`, above the default ground plane. This is expected for a cab suspended above its wheels. Preserve the approved shell height and inspect axle and wheel contact separately.

For the supplied Orbit scene, the nominal rail height is 0.17 m and the rolling radius is 0.38 m. The expected hub elevation is therefore 0.55 m. The [motion check](../../studio-toolkit/tests/metro_check.py) tests eight wheels over frames 1–72 against the nominal rail height and checks signed wheel travel, stopping distance and the camera projections of four cab points. If the track changes, measure the new rail geometry first.

The surface check covers Cab shell, Wraparound glass and Apron only. It cannot certify all 1,159 objects, visible occlusion, a complete rendered movie or export readiness for a game engine. Follow the [reproduction commands](../../studio-toolkit/references/operations.md) and review the delivered format separately.
