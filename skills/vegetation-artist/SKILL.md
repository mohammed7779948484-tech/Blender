---
name: vegetation-artist
description: Vegetation and foliage authoring for Blender including trees, plants, grass cards, canopy LODs, and game-friendly leaf atlases.
license: MIT
metadata:
  author: https://github.com/arjun988
  version: 1.0.0
  domain: blender
  role: specialist
  triggers: vegetation, foliage, tree, plant, grass, bush, leaf cards, canopy, ivy, forest
  related-skills: blender-geometry-nodes, studio-toolkit, staged-production-director
---

# Vegetation Artist

## Shot decision

Establish a single tree with a clear silhouette at real scale in meters. Lock the seed, exclude tracks and walkways and reserve modeled branches for near views. Use linked instances in the distance.

**Acceptance test.** Check shadows and root contact from ground level. Inspect the plan view for repeated patterns. Follow the camera through the shot to catch floating roots, canopy conflicts and obscured signs.

For implementation, consult [blender-geometry-nodes](../blender-geometry-nodes/SKILL.md). Check [Studio Toolkit](../studio-toolkit/SKILL.md) before writing a custom algorithm. For live work, verify MifBlender tool names and parameters with [Studio MCP](../studio-mcp/SKILL.md). Apply game and export guidance only when required by the deliverable. Return the test version, observed change and remaining differences from the reference to the Production Director.

Use for trees, bushes, grass, ivy, flowers and forest kits.

## Choose the construction

| Shot | Construction | Generator |
|---|---|---|
| Hero tree near the camera | Modeled branches with leaf cards or meshes | Toolkit 72 Sapling or 98 Modular Tree |
| Midground | Simplified branches and card clusters | Same generator with fewer levels |
| Distant forest | Instances or billboards | `scatter` with a fixed seed |
| Grass field | Blade meshes or cards, instanced | Geometry Nodes |

Confirm that the generator is installed before planning around it. See [studio-toolkit](../studio-toolkit/SKILL.md).

## Build

1. Block the trunk and main branches at real height. Judge the silhouette against the sky.
2. Add branch levels until the closest view holds. Then place leaves.
3. Put the origin at the ground contact. Scatter tools align and scale from that point.
4. Instance with `scatter --max-slope`, `--height-min` and `--min-distance`. Keep instances unrealized. A realized forest multiplies memory by the number of trees.

**Leaf materials.** Thin leaves need light from behind. Mix Translucent BSDF with the surface and compare a backlit leaf with a photograph. Pack species variants in one atlas with the pivot at the stem. Use alpha clip or dither for engines.

## Game levels of detail

| LOD | Contents |
|---|---|
| 0 | Trunk, branches and leaf cards |
| 1 | Fewer cards, merged twigs |
| 2 | Crown clusters |
| 3 | Billboard impostor |

Preserve the canopy silhouette at every level. For wind, store a `VC_Wind` color attribute from 0 at the trunk to 1 at the tips and document what the engine shader expects.
