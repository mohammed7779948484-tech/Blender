---
name: archviz
description: Architectural visualization in Blender for interiors/exteriors with real-world scale, camera composition, PBR materials, and still/animation delivery.
license: MIT
metadata:
  author: https://github.com/arjun988
  version: 1.0.0
  domain: blender
  role: specialist
  triggers: archviz, architectural visualization, interior render, exterior render, real estate render, architecture viz
  related-skills: blender-scene-setup, studio-toolkit, staged-production-director
---

# Archviz

## Shot decision

Measure door height and tile width against a human reference. Lock the horizon. For a level architectural view, try vertical lens shift before tilting the camera.

**Acceptance test.** Compare a central column with one near the edge and check the legibility of material joints. During a deliberate aerial descent, document the intended convergence of verticals.

For implementation, consult [blender-scene-setup](../blender-scene-setup/SKILL.md). Check [Studio Toolkit](../studio-toolkit/SKILL.md) before writing a custom algorithm. For live work, verify MifBlender tool names and parameters with [Studio MCP](../studio-mcp/SKILL.md). Apply game and export guidance only when required by the deliverable. Return the test version, observed change and remaining differences from the reference to the Production Director.

Use for interior and exterior presentations, real estate stills and simple walkthroughs.

## Camera

- Set the eye height to 1.5–1.7 m unless the brief asks for a dramatic view. Interiors usually need 24–35 mm.
- Keep the camera level with `rotation_euler.x` at 90°. Recompose with `camera.data.shift_y`. Tilting makes verticals converge, while shift keeps them parallel.
- Consult [camera-cinematography](../camera-cinematography/SKILL.md) for the move and [blender-camera-framing](../blender-camera-framing/SKILL.md) to measure the crop.

## Modeling and materials

- Work from the specified dimensions to the millimeter where they exist. Run `scene_audit` for unit and unapplied scale errors before placing furniture.
- Bevel edges the camera can see. A perfectly sharp corner has no highlight and reads as a model.
- Keep glass, frames and furniture in separate collections. Give window glass real thickness or use a thin-surface material. Avoid a single plane with refraction.
- Vary tile and board joints by a small measured amount. Keep saturation below that of the reference swatch until the light is approved.

## Light

- Start with the sky or HDRI and the sun direction from the site. Add practical lamps after daylight works.
- For a room lit through windows in Cycles, fit an Area light to each opening and enable `light.data.cycles.is_portal`. A portal guides sampling toward the opening and adds no light. Compare noise at equal render time.
- Balance interior and exterior with exposure and the lamps. Keep a hard key only when direct sun explains it.

## Delivery

- Lock the cameras before grading. Render still masters as EXR with depth or mist when compositing needs them, then use [blender-compositing](../blender-compositing/SKILL.md) for exposure.
- Avoid low-poly shortcuts on objects near the camera.
