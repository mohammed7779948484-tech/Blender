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

Material + light + camera loop. Screenshot compare. Stop when it reads.

## When to Use

- Finalizing asset shading before export/portfolio
- Turntable / grey shader checks
- Matching material references
- Bridging [blender-pbr-materials](../blender-pbr-materials/SKILL.md) and [lighting](../lighting/SKILL.md) intentionally

## Workflow

```
Clay/grey pass → Base materials → Neutral light rig
  → Beauty light → Screenshot → Gap list → Iterate (≤3–5)
  → Optional grade → QA
```

## Standard Rigs

| Rig | Use |
|-----|-----|
| Neutral 3-point | Evaluate materials fairly |
| HDRI studio | Product / character |
| In-situ scene lights | Final context |

Keep a reusable `COL_Lookdev_Lights` + `CAM_Lookdev_*`.

## Checklist

- [ ] Values read in grayscale
- [ ] Specular roughness believable
- [ ] Edges catch light (bevels/normals)
- [ ] Emissive under control
- [ ] No pure black / pure white traps unless stylized
- [ ] Matches reference palette if provided

## Iteration Rule

Each pass: change one major variable (material OR light OR camera), then screenshot.

## Constraints

### MUST DO
- Grey pass before fancy textures when forms unsure
- Capture screenshots each iteration
- Hand off to [blender-asset-qa](../blender-asset-qa/SKILL.md) before ship

### MUST NOT DO
- Fix modeling problems only with roughness maps
- Infinite tweak loops without gap list

## Reference Guide

| Topic | Reference | Load When |
|-------|-----------|----------|
| Lookdev Rig | `references/lookdev-rig.md` | When needed |
| Lookdev Checklist | `references/lookdev-checklist.md` | When needed |