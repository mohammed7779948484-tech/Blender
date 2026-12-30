---
name: set-dressing
description: Set dressing and environmental storytelling placement for interiors and exteriors using prop density, narrative clusters, and readability rules.
license: MIT
metadata:
  author: https://github.com/arjun988
  version: 1.0.0
  domain: blender
  role: specialist
  triggers: set dressing, dressing, storytelling props, interior dressing, clutter, narrative placement, set decals
  related-skills: blender-environment-kits, studio-toolkit, staged-production-director
---

# Set Dressing

## Shot decision

Place large objects first. Group a seat, sign and planter around a plausible waiting area. Keep pedestrian routes and the subject's negative space open. Use linked data and a fixed seed for distant repeats.

**Acceptance test.** Read the scene at thumbnail size. Reposition or remove anything merging with the hero outline. Check the nearest camera pass for repetition, collisions and blocked signs. Explain the function of each cluster.

For implementation, consult [blender-environment-kits](../blender-environment-kits/SKILL.md). Check [Studio Toolkit](../studio-toolkit/SKILL.md) before writing a custom algorithm. For live work, verify MifBlender tool names and parameters with [Studio MCP](../studio-mcp/SKILL.md). Apply game and export guidance only when required by the deliverable. Return the test version, observed change and remaining differences from the reference to the Production Director.

Use after the layout works, for interior and exterior dressing, narrative prop clusters and spaces that feel empty or overfilled.

## Build a cluster

1. Name one story beat, such as a rushed exit or a workbench in use.
2. Place three to seven props that show it. Examples include an abandoned meal, a tipped chair, an open drawer or a single shoe.
3. Add one or two wear marks or decals that the action would leave.
4. Stop. Leave the surrounding surface quiet so the cluster reads.

| Zone | Density |
|------|---------|
| Hero or interaction zone | High intent, low noise |
| Midground | Supporting clusters |
| Background | Sparse silhouettes |
| Path of the camera or player | Clear, with room for the near clip and motion |

## Blender operations

- Duplicate with linked data so one mesh edit updates every copy. Vary Z rotation fully and scale by 5–10%.
- Use `scatter` with `--min-distance`, `--seed` and `--mask` for litter, gravel or leaves. Place story props by hand.
- Run `qa_check --profile render` on the dressed set. Read `floating` and `zfighting` before judging the composition.

Use [prop-artist](../prop-artist/SKILL.md) for unique pieces and modular libraries for filler. For horror or sparse scenes use fewer props with more negative space and coordinate with [horror lighting setups](../lighting/references/horror-lighting-setups.md).

Avoid uniform clutter and blocked doors or windows that the story does not explain.
