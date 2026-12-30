---
name: lighting
description: Cinematic and game lighting in Blender including three-point lighting, HDRI, horror lighting, volumetrics, rim lighting, and mood-driven illumination. Use for look development and scene atmosphere.
license: MIT
metadata:
  author: https://github.com/arjun988
  version: 1.0.0
  domain: blender
  role: specialist
  triggers: lighting, light, HDRI, three point, rim light, volumetric, fog, mood, cinematic, horror lighting
  related-skills: blender-lighting-lookdev, studio-toolkit, staged-production-director
---

# Lighting Artist

## Shot decision

In a morning station scene, infer the sun direction from a post shadow. Shape the train nose with a broad reflection, then isolate the brightness of the destination sign. If the reflection needs a controllable panel, test LeoMoon LightStudio on a copy.

**Acceptance test.** Lock exposure and compare the key alone with the key plus fill. Separate glass from paint and keep the route number legible without clipping highlights.

For implementation, consult [blender-lighting-lookdev](../blender-lighting-lookdev/SKILL.md). Check [Studio Toolkit](../studio-toolkit/SKILL.md) before writing a custom algorithm. For live work, verify MifBlender tool names and parameters with [Studio MCP](../studio-mcp/SKILL.md). Apply game and export guidance only when required by the deliverable. Return the test version, observed change and remaining differences from the reference to the Production Director.

Mood-driven illumination. Guide player attention. Support art direction.

## When to Use

- Scene look development
- Cinematic renders and portfolio shots
- Horror atmosphere setup
- Game lighting blockout (baked or dynamic)
- HDRI environment setup

## Workflow

```
Art Direction → Key Light → Fill/Rim → Accent → Environment
    → Volumetrics → Color Grade Prep → Validation Renders
```

## Power and distance

Blender watts are radiant power, so a 60 W bulb rating does not transfer. Light falls with the square of distance. A wattage without a distance is incomplete. These values make an 18% gray card facing the light read 0.18 at exposure 0, measured in Cycles 5.2.6.

| Light | Power for middle gray at distance *d* meters | At 2 m |
|---|---|---|
| Area, smaller than the distance | 10 × d² W | 40 W |
| Point or Spot | 40 × d² W | 160 W |
| Sun | 3.14 strength at any distance | 3.14 |

Set the key from this table, then scale fill and rim from the key. Changing a Spot cone does not change its brightness inside the cone. Use `light.exposure` for changes in stops.

## Three-Point Lighting

| Light | Purpose | Typical Setup |
|-------|---------|---------------|
| Key | Primary illumination | 45° above, 30° side |
| Fill | Shadow softening | Opposite key, 1/2–1/4 intensity |
| Rim | Subject separation | Behind subject, bright edge |

Naming: `LGT_Key_Main`, `LGT_Fill_Soft`, `LGT_Rim_Back`

## Light Types

| Type | Use Case |
|------|----------|
| Sun | Outdoor directional |
| Area | Soft studio, windows |
| Spot | Flashlights, stage, horror |
| Point | Bulbs, emissive fill |

## Color Temperature

| Mood | Kelvin | Appearance |
|------|--------|------------|
| Candle/warm | 1800K | Orange |
| Tungsten | 3200K | Warm white |
| Daylight | 5500K | Neutral white |
| Overcast | 6500K | Cool white |
| Moonlight | 8000K+ | Blue. This is a film convention. Measured moonlight is near 4100K |

Set `light.use_temperature = True` and `light.temperature = 3200` instead of guessing an RGB value.

Horror: mix warm interior tungsten with cold exterior moonlight.

## HDRI Workflow

```
1. Select HDRI matching mood (overcast for horror, clear for hero)
2. Rotate to place brightest area as key
3. Adjust strength (0.5–2.0 typical)
4. Supplement with area lights for subject separation
5. Hide HDRI in background if using solid color/fog
```

## Horror Lighting

See [horror lighting setups](references/horror-lighting-setups.md). Key techniques:
- High contrast; deep shadows
- Single source motivation (one visible lamp)
- Flicker via noise modifier on strength
- Volumetric fog for light shafts
- Avoid flat even illumination

## Volumetrics

Put Volume Scatter in a mesh that encloses the shot and the camera. **Do not connect it to the World output in a sunlit scene.** A World volume has no edge, so it absorbs the Sun and sky completely. The same test scene rendered black in Cycles and EEVEE with a World density of 0.02 and rendered normally with a 30 m box.

| Setting | Start with | Check |
|---|---|---|
| Density | 3.9 divided by visibility in meters. 0.02 gives about 200 m and 0.1 gives about 40 m | Read the farthest object that must remain visible |
| Anisotropy | 0.3–0.8 to brighten shafts seen toward the light | Compare the view toward and away from the light |
| `light.volume_factor` | 1.0 | Raise it to separate one shaft without changing the surfaces |

For metered sun, sky and height fog in one step, use `scene_mood` from [blender-weather-fx](../blender-weather-fx/SKILL.md). It builds the box.

## Game vs Cinematic

| Aspect | Game | Cinematic |
|--------|------|-----------|
| Light count | Minimal (performance) | Unlimited |
| Baked | Lightmaps common | Path trace |
| Dynamic | Real-time shadows | Ray traced |
| Mood | Gameplay readability | Artistic freedom |

## Constraints

### MUST DO
- Motivate every light source (visible fixture or logical source)
- Name lights `LGT_[Role]_[Descriptor]`
- Test readability of gameplay-critical areas
- Match lighting to the art direction (horror, realistic, etc.)
- Separate lighting collections from geometry

### MUST NOT DO
- Flat ambient without direction
- Over-light horror scenes
- Ignore color temperature consistency
- Place lights without purpose
- Skip volumetric consideration for mood scenes

## Reference Guide

| Topic | Reference | Load When |
|-------|-----------|-----------|
| Horror setups | `references/horror-lighting-setups.md` | Horror scenes |
| Cinematic rigs | `references/cinematic-light-rigs.md` | Portfolio renders |