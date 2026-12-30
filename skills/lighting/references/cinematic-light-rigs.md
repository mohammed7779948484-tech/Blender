# Cinematic Light Rigs

Power values assume the stated distance. For another distance, multiply by the square of the ratio. See [power and distance](../SKILL.md#power-and-distance).

## Three-Point Studio

```
Distance: 3m for every light
LGT_Key: Area 1m², 45° elevation, 30° azimuth, 5500K, 90W
LGT_Fill: Area 2m², opposite side, 5500K, 30W (one third of key)
LGT_Rim: Spot, behind subject 135°, 3200K warm, 360W (equal to key)
```

## Product Hero Shot

```
LGT_Key: Large area softbox simulation (2m²)
LGT_Rim: Two spots L/R behind for edge definition
Backdrop: Gradient world or seamless curve
Camera: 85mm, f/2.8 DOF on hero detail
```

## Environment Golden Hour

```
Sun: 3000K, angle 5° above horizon
Fill: Sky HDRI warm, strength 0.3
Volumetrics: Volume Scatter in a box around the shot, density 0.01 (about 400m visibility)
```

## Turntable Asset Preview

```
LGT_Key: Area, fixed relative to camera (parent to camera)
LGT_Fill: World HDRI studio neutral
LGT_Rim: Behind asset, subtle
Camera: Orbit empty 360° / 120 frames
Background: Mid-gray for PBR accuracy
```

## Render Settings Pairing

Cycles 256+ samples, Denoise ON, AgX view transform, `AgX - Medium High Contrast` look. Judge exposure with the look set to None first.
