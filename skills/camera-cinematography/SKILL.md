---
name: camera-cinematography
description: Cinematic camera work in Blender including framing, lenses, composition, camera animation, and shot language beyond basic rendering setup.
license: MIT
metadata:
  author: https://github.com/arjun988
  version: 1.0.0
  domain: blender
  role: specialist
  triggers: camera, cinematography, lens, framing, composition, shot, dolly, orbit, focal length, depth of field, camera animation
  related-skills: blender-camera-framing, studio-toolkit, staged-production-director
---

# Camera Cinematography

## Shot decision

Choose the camera position for what it reveals. On a descent from above a street to lamp height, test a fixed focal length first. Change focal length only if framing needs adjustment after the perspective is established.

**Acceptance test.** Inspect the opening, the closest pass beside the poles and the final composition. Play the entire move at delivery speed. Check for sudden turns, broken sightlines, inconsistent screen direction, poor clearance or a mistimed reveal.

For implementation, consult [blender-camera-framing](../blender-camera-framing/SKILL.md). Check [Studio Toolkit](../studio-toolkit/SKILL.md) before writing a custom algorithm. For live work, verify MifBlender tool names and parameters with [Studio MCP](../studio-mcp/SKILL.md). Apply game and export guidance only when required by the deliverable. Return the test version, observed change and remaining differences from the reference to the Production Director.

Use for stills with intent, animated moves, matching a reference lens and shot layout.

## Lens

| Intent | Full-frame focal length | Watch for |
|------|------------------|-------|
| Wide establishing | 18–28 mm | Stretched objects near the edges |
| Story or product | 35–50 mm | A default choice without a reason |
| Portrait or hero | 85–135 mm | Background compression |
| Surveillance or long view | 150 mm+ | Flattened depth |

Perspective comes from camera distance. Choose the position first, then the focal length that frames it. These numbers assume a 36 mm sensor width, so check `camera.data.sensor_width` and `sensor_fit` before matching a reference.

## Composition

- Subject reads in silhouette with no tangent at its edges
- Headroom and lead room are intentional
- Horizon is level unless the story motivates a tilt
- Foreground, midground and background separate in value

## Movement

| Move | Use | Tip |
|------|-----|-----|
| Orbit | Product or character showcase | Aim at a target empty |
| Slow dolly in | Focus, tension or a reveal | Ease both ends |
| Crane | Scale or establishing | Start with the view partly covered |
| Handheld | Documentary or unease | Low amplitude. Toolkit 204 applies recorded shake |
| Locked off | Architecture or product | Exactly level |

Animate the camera and its target separately. Change focal length during a move only for a motivated effect.

## Depth of field

- Set `camera.data.dof.focus_object` to an empty on the subject. It takes precedence over `focus_distance`.
- Blur depends on real scale. A bottle modeled at 10 m will not blur like a 10 cm bottle at the same f-stop. Fix scale before changing `aperture_fstop`.
- Use shallow focus for a hero and deeper focus for environments. Confirm the final blur in the delivery engine and avoid focus changes that lack a cue.

## Measure

Run `camera_frame --objects Hero --frames 1,36,72 --safe 0.05 0.05 0.95 0.95` from [blender-camera-framing](../blender-camera-framing/SKILL.md). Read `failures` for each frame. Match the render aspect ratio to the delivery before framing.

Name cameras `CAM_[Shot]_[Angle]`, targets `EMPTY_CamTarget_[Shot]` and the collection `COL_Cameras`.
