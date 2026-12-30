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

Lock the camera, AgX view transform and exposure. Compare a neutral setup with a grazing source. Vary roughness first, then surface detail scale.

**Acceptance test.** Move the light across the surface. Distinguish a traveling highlight from a discontinuity fixed to a seam. Check normals before changing the shader.

For implementation, consult [blender-pbr-materials](../blender-pbr-materials/SKILL.md). Check [Studio Toolkit](../studio-toolkit/SKILL.md) before writing a custom algorithm. For live work, verify actual tool names with [Studio MCP](../studio-mcp/SKILL.md). Apply game and export guidance only when required by the deliverable. Return the test version, observed change and remaining differences to the Production Director.

Material + light + camera loop. Screenshot compare. Stop when it reads.

## When to Use

- Finalizing asset shading before export/portfolio
- Turntable / grey shader checks
- Matching material references
- Bridging `materials` and `lighting` intentionally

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
- Hand off to `qa-review` before ship

### MUST NOT DO
- Fix modeling problems only with roughness maps
- Infinite tweak loops without gap list

## Reference Guide

| Topic | Reference | Load When |
|-------|-----------|----------|
| Lookdev Rig | `references/lookdev-rig.md` | When needed |
| Lookdev Checklist | `references/lookdev-checklist.md` | When needed |