---
name: scene-assembly
description: Large scene layout in Blender with collections, linking, overrides, streaming-friendly organization, and set assembly.
license: MIT
metadata:
  author: https://github.com/arjun988
  version: 1.0.0
  domain: blender
  role: specialist
  triggers: scene assembly, layout, linking, library override, collection instance, level layout, set assembly, outliner organization
  related-skills: blender-pipeline-automation, studio-toolkit, staged-production-director
---

# Scene Assembly

## Shot decision

Separate a repeatable platform module from the collection of platform instances. Keep the hero, lights and cameras in dedicated collections. Link the library and specify exactly what needs local customization before creating an override.

**Acceptance test.** Reopen a copy from the delivery folder and verify that libraries and materials resolve. Change a test chair in the source library and confirm the intended instances update while the independently overridden hero property stays intact.

For implementation, consult [blender-pipeline-automation](../blender-pipeline-automation/SKILL.md). Check [Studio Toolkit](../studio-toolkit/SKILL.md) before writing a custom algorithm. For live work, verify MifBlender tool names and parameters with [Studio MCP](../studio-mcp/SKILL.md). Apply game and export guidance only when required by the deliverable. Return the test version, observed change and remaining differences from the reference to the Production Director.

Layouts that scale. Clear collections. Linking/overrides for big sets.

## When to Use

- Levels, dioramas, cinematic sets
- Assembling modular kits into spaces
- Library linking / collection instances
- Outliner structure for team scenes

## Workflow

```
Block layout (greybox) → Modular assemble → Set dressing
  → Lighting volumes → Cameras → QA pass → Optimize visibility
```

## Collection Structure

```
COL_Layout
COL_Modular_Geo
COL_SetDressing
COL_Lights
COL_Cameras
COL_FX
COL_Collision
COL_Trash / COL_Ref
```

## Linking Strategy

| Approach | When |
|----------|------|
| Collection instance | Repeated modular pieces |
| Library link + override | Shared hero assets across scenes |
| Append | One-off ownership transfer |

Prefer non-destructive linking for repeated kits.

## Layout Rules

1. Greybox scale and navigation first
2. Snap to grid for modular kits
3. Hide heavy collections while dressing
4. Keep world origin meaningful (level zero)

## Performance Hygiene

- Instance repeated meshes
- Cull unseen interiors
- Separate streaming volumes if game-oriented
- Avoid unique high materials on every duplicate

## Handoff

- Dressing → [set-dressing](../set-dressing/SKILL.md)
- Mood → [lighting](../lighting/SKILL.md), with [realistic-style](../realistic-style/SKILL.md) or [blender-stylized-npr](../blender-stylized-npr/SKILL.md) for the chosen look
- Gate → [blender-asset-qa](../blender-asset-qa/SKILL.md)

## Constraints

### MUST DO
- Establish collection hierarchy early
- Greybox before final dressing
- Name cameras and light groups

### MUST NOT DO
- Dump everything in Scene Collection
- Apply library overrides casually without need
- Duplicate hero meshes instead of instancing

## Reference Guide

| Topic | Reference | Load When |
|-------|-----------|----------|
| Collection Template | `references/collection-template.md` | When needed |
| Linking Overrides | `references/linking-overrides.md` | When needed |