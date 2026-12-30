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

Use for levels, dioramas and film sets, for assembling modular kits and for organizing shared scenes.

## Collections

```
COL_Layout  COL_Modular_Geo  COL_SetDressing  COL_Vegetation
COL_Lights  COL_Cameras      COL_FX           COL_Collision
COL_Ref     COL_Trash
```

Greybox scale and navigation first. Snap modules to the kit grid, keep the world origin at ground level and hide heavy collections while dressing. Leave nothing important loose in the Scene Collection.

## Choose the data relationship

| Method | Use when | Consequence |
|---|---|---|
| Collection instance | A module repeats in this file | One edit updates every copy |
| Library link | Several files share an asset | The source file remains the only place to edit |
| Library override | One linked property must differ here | Override only that asset's hierarchy. Resync after structural changes to the source |
| Append | This file takes ownership | Later source fixes no longer arrive |

## Blender operations

- Run `scene_audit` for missing files, absolute paths and objects in the root collection. `--fix paths` changes paths on a saved copy.
- Link with relative paths, then move the whole delivery folder and reopen it. This exposes a hidden absolute path.
- Give each writer a separate file. Assemble by linking.

## Handoff

- Dressing → [set-dressing](../set-dressing/SKILL.md)
- Mood → [lighting](../lighting/SKILL.md), with [realistic-style](../realistic-style/SKILL.md) or [blender-stylized-npr](../blender-stylized-npr/SKILL.md) for the chosen look
- Gate → [blender-asset-qa](../blender-asset-qa/SKILL.md)
