---
name: vehicle-artist
description: Dedicated vehicle modeling for cars, trucks, aircraft, ships, boats, mechs, and transit assets with proportion, panel flow, and game LOD awareness in Blender.
license: MIT
metadata:
  author: https://github.com/arjun988
  version: 1.0.0
  domain: blender
  role: specialist
  triggers: vehicle, car, truck, aircraft, plane, ship, boat, mech, tank, motorcycle, transit, chassis, bodywork
  related-skills: blender-hardsurface-modeling, studio-toolkit, staged-production-director
---

# Vehicle Artist

## Shot decision

Establish body width, wheelbase and glazing profile in front, side and three-quarter views. Loft the nose from tapered cross sections. Model the glazing, beltline trim and lamps separately from the shell.

**Acceptance test.** Sweep a reflection across the nose. Correct section spacing and curvature before changing the shader if the stripe breaks. Match wheel radius to axle height above the rail and test rotation against distance traveled.

For implementation, consult [blender-hardsurface-modeling](../blender-hardsurface-modeling/SKILL.md). Check [Studio Toolkit](../studio-toolkit/SKILL.md) before writing a custom algorithm. For live work, verify MifBlender tool names and parameters with [Studio MCP](../studio-mcp/SKILL.md). Apply game and export guidance only when required by the deliverable. Return the test version, observed change and remaining differences from the reference to the Production Director.

Proportion-driven vehicles. Clear body language. Manufacturing panel flow. Engine-ready LODs.

## When to Use

- Cars, trucks, bikes, aircraft, boats, ships
- Mechs and large mechanical walkers
- Transit / industrial vehicles
- When vehicle work should not live under generic hard-surface

## Design Principles

1. **Proportion blockout first** — Wheelbase, cabin, mass distribution
2. **Centerline symmetry** — Mirror early; break only for damage/wear
3. **Panel flow** — Seams follow stamped/assembled construction
4. **Functional readability** — Lights, intakes, doors, wheels read clearly
5. **Separate systems** — Body, wheels, glass, interior, lights as objects

## Workflow

```
Ortho refs → Chassis blockout → Body volumes → Wheel/suspension
  → Panel breaks → Booleans/cutters → Bevels → Glass/lights
  → Interior (LOD-aware) → UVs → Materials → LODs → Collision → Export
```

## Blockout Checklist

- [ ] Overall length / width / height locked
- [ ] Wheel size and stance correct
- [ ] Cabin / canopy silhouette readable
- [ ] Ground clearance intentional
- [ ] Symmetry axis established

## Object Split (Game)

| Object | Why |
|--------|-----|
| `SM_Vehicle_Body` | Main shell |
| `SM_Vehicle_Wheel_*` | Spin / steer |
| `SM_Vehicle_Glass` | Transparency / sorting |
| `SM_Vehicle_Light_*` | Emissive materials |
| `SM_Vehicle_Interior` | Cull on distant LODs |

## Wheels and reflections

- Drive wheel rotation from signed travel divided by radius. Check an intermediate angle as well as a full turn. Toolkit 201 Rigacar provides the rig when installed.
- Test the body with a long, narrow Area light. The reflection should flow across a panel without a kink. A kink marks a curvature fault in the mesh.
- Use Coat for clear lacquer over paint with a lower roughness than the base.

## LOD Guidance

| LOD | Focus |
|-----|-------|
| LOD0 | Full panels, interior if visible |
| LOD1 | Simplified panels, remove micro |
| LOD2 | Body + wheels + glass only |
| LOD3 | Impostor / ultra-low hull |

Use [blender-game-optimization](../blender-game-optimization/SKILL.md) (`make_lods`, `mesh_stats`) for generation and validation.

## Collision

- Simple convex hulls per major volume
- Wheel capsules/cylinders separate if physics-driven
- See [blender-export-pipelines](../blender-export-pipelines/SKILL.md) for engine collision naming and [blender-simulation](../blender-simulation/SKILL.md) for physics colliders

## Constraints

### MUST DO
- Lock proportions before panel detail
- Keep wheels as separate objects when animated
- Plan LODs and collision with body

### MUST NOT DO
- Detail interior before exterior silhouette
- Boolean chaos without cutter collection
- Single merged mesh for all systems on game vehicles

## Reference Guide

| Topic | Reference | Load When |
|-------|-----------|----------|
| Proportion Blockout | `references/proportion-blockout.md` | Before panel detail |
| Vehicle Object Split | `references/vehicle-object-split.md` | Separating animated and transparent parts |
| Vehicle Lod Targets | `references/vehicle-lod-targets.md` | Planning levels of detail |
