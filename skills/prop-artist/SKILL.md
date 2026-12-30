---
name: prop-artist
description: Everyday and hero prop modeling for furniture, tools, household objects, kitbash parts, and readable game props. Choose this skill for a grounded, everyday asset when ergonomics, construction and signs of use matter more than mechanical detailing.
license: MIT
metadata:
  author: https://github.com/arjun988
  version: 1.0.0
  domain: blender
  role: specialist
  triggers: prop, props, furniture, chair, table, bottle, tool, kitbash, household, everyday object, hero prop, set prop
  related-skills: blender-hardsurface-modeling, studio-toolkit, staged-production-director
---

# Prop Artist

## Shot decision

Start with dimensions dictated by use. For a platform bench, set seat height relative to the paving tiles and human scale. Build legs, supports and brace joints, then choose a realistic bevel radius.

**Acceptance test.** Check foot contact in profile and the shadow under the seat. Inspect the nearest joint and edge highlight at the closest camera position. Model fasteners only where they are visible.

For implementation, consult [blender-hardsurface-modeling](../blender-hardsurface-modeling/SKILL.md). Check [Studio Toolkit](../studio-toolkit/SKILL.md) before writing a custom algorithm. For live work, verify MifBlender tool names and parameters with [Studio MCP](../studio-mcp/SKILL.md). Apply game and export guidance only when required by the deliverable. Return the test version, observed change and remaining differences from the reference to the Production Director.

Grounded, readable props. Silhouette first. Real-world scale. Kitbash-friendly parts.

## When to Use

- Furniture, tools, containers, electronics, household objects
- Hero interactive props and background set dressing pieces
- Kitbash libraries (handles, brackets, panels, fasteners)
- When hard-surface sci-fi language would feel wrong

## Design Principles

1. **Real-world scale** — Measure against human (door 2.0–2.1m, chair seat ~0.45m)
2. **Silhouette readability** — Reads at game camera distance
3. **Wear hierarchy** — Contact edges dirty; protected faces cleaner
4. **Part logic** — Separate meshes where materials or LODs differ
5. **Pivot correctness** — Floor contact, grip, hinge, or socket as needed

## Workflow

```
Reference → Scale blockout → Primary volumes → Secondary forms
  → Edge bevels → Wear/damage → UVs → Materials → Optimize → Export
```

## Prop Tiers

| Tier | Tris (guide) | Detail | Use |
|------|--------------|--------|-----|
| Hero | 2k–8k | Full bevels, unique wear | Interactables, close-ups |
| Standard | 500–2k | Clean forms, shared mats | Midground |
| Background | 100–500 | Block forms, atlas mats | Far / dense dressing |

## Blender operations

- `apply_stack --objects Bench --preset midpoly --width 0.004` adds a non-destructive bevel and weighted normals.
- `qa_check --objects Bench --profile game` measures scale, open edges, overlaps and ground contact.
- `review_shots --objects Bench --out bench.png` renders the inspection views on one sheet.

## Kitbash Rules

- Name parts `SM_KB_[Category]_[Part]`
- Keep origins at logical attach points
- Prefer modular dimensions (0.05 / 0.1 / 0.25m grid)
- Collection: `COL_Kitbash_[Set]`

## Material Guidance

- Limit unique materials; atlas where possible
- Separate glass / emissive / opaque when needed for engine
- Wear via roughness/AO, not only albedo dirt

## Handoff

- UVs → [blender-retopology-uv](../blender-retopology-uv/SKILL.md)
- Look → [blender-pbr-materials](../blender-pbr-materials/SKILL.md) / [lookdev](../lookdev/SKILL.md)
- Placement → [set-dressing](../set-dressing/SKILL.md)
- Ship → [blender-game-optimization](../blender-game-optimization/SKILL.md) → [blender-export-pipelines](../blender-export-pipelines/SKILL.md)

## Constraints

### MUST DO
- Set real-world scale before detailing
- Place pivot intentionally
- Match prop tier to camera distance

### MUST NOT DO
- Over-greeble everyday objects
- Use sci-fi panel language on mundane props
- Skip collision planning for interactables

## Reference Guide

| Topic | Reference | Load When |
|-------|-----------|----------|
| Prop Tiers | `references/prop-tiers.md` | Budget, pivot or collision decision |
| Kitbash Library | `references/kitbash-library.md` | Building or extending a parts library |
| Everyday Prop Checklist | `references/everyday-prop-checklist.md` | Final check before delivery |
