---
name: lookdev
description: Look development loop for Blender assets combining materials, lighting, camera, and screenshot comparison until shading reads correctly.
license: MIT
metadata:
  author: https://github.com/arjun988
  version: 1.0.0
  domain: blender
  role: specialist
  triggers: lookdev, look development, shading review, material lighting loop, turntable, asset presentation
  related-skills: blender-pbr-materials, studio-toolkit, staged-production-director
---

# Lookdev

## Shot decision

Lock the camera, AgX view transform and exposure. Compare two materials under neutral light, then under a grazing source. Vary roughness alone, then the scale of the surface detail. Introduce the shot lighting last.

**Acceptance test.** Move the light across the surface. If only the position of the highlight changes, inspect the source direction. If a highlight breaks at the same spot on the surface, check normals and curvature before changing the shader or tint.

For implementation, consult [blender-pbr-materials](../blender-pbr-materials/SKILL.md). Check [Studio Toolkit](../studio-toolkit/SKILL.md) before writing a custom algorithm. For live work, verify MifBlender tool names and parameters with [Studio MCP](../studio-mcp/SKILL.md). Apply game and export guidance only when required by the deliverable. Return the test version, observed change and remaining differences from the reference to the Production Director.

Use to finish an asset's shading, match a material reference or check a surface on a turntable. This skill connects [blender-pbr-materials](../blender-pbr-materials/SKILL.md) and [lighting](../lighting/SKILL.md).

## Order of work

1. Render a gray clay pass. Fix proportions, bevels and normals here. A roughness map cannot repair modeling.
2. Apply base values under a neutral rig. `turntable --objects Asset --backdrop` places three lights and an 18% gray backdrop. A gray card under this rig reads near 0.2 at exposure 0.
3. Check values with the `AgX - Greyscale` look, then restore the shot look.
4. Move to the shot lighting. List the gaps against the reference and stop after three to five passes if the list no longer shrinks.

Change **one variable per pass**: material, light or camera. Keep every preview with the setting that changed.

| Rig | Use |
|-----|-----|
| Neutral three-point | Evaluate materials fairly |
| Studio HDRI | Products and characters that need varied reflections |
| Shot lights | Final context |

## Checklist

- [ ] Values read in grayscale without pure black or white traps
- [ ] Roughness breaks up the highlight at the intended viewing size
- [ ] Edges catch light through bevels and normals
- [ ] Emission stays below the level that hides the surface shape
- [ ] Palette matches the reference under the same view transform
- [ ] Existing scene lights are hidden while judging the neutral rig. The tool lists them in `other_lights`

Keep the reusable rig in `COL_Lookdev_Lights` with cameras named `CAM_Lookdev_*`. Hand off to [blender-asset-qa](../blender-asset-qa/SKILL.md) before delivery.
