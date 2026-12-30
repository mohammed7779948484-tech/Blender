# Verdant perfume shot

This Blender 5.2.6 exercise carries out the brief in the [README](../../../README.md). A strip of light crosses a green glass bottle on dark stone while the label stays legible. Open an [actual frame](../../studio-toolkit/examples/Verdant.png), the [editable scene](../../studio-toolkit/examples/Verdant.blend) or the [recipe](../../studio-toolkit/examples/bottle.json).

## What each review changed

| Observation in the preview | Cause | Action | Evidence |
|---|---|---|---|
| Glass read as solid white above the liquid | The panel behind the bottle was small and intense | Make the panel five times larger while only doubling its metered exposure. Raise the liquid level | Color varies from top to base and the glass rim stays dark |
| A hard white rectangle covered the stone | The stone mirrored the same panel at a grazing angle | Restrict the panel to the product with light linking | The rectangle disappeared while the liquid stayed lit |
| The sweep was almost invisible | Glass reflects about 4% of the light, and more power would have washed out the label | Link the strip only to glass, liquid, collar and stopper, then raise it to four times the exposure | A clear band crosses the bottle and the label does not change |
| The stopper was cropped | The camera was framed on the glass body alone | Move back and project every mesh into the frame | All seven meshes stay inside a 3% margin for 144 frames |
| Stone looked like water | Mineral noise was too large for a 10 cm subject | Raise the noise frequency from 26 to 70 | Texture reads as honed stone at the delivery size |

## Decisions worth reusing

- **Model wall thickness.** Clear glass needs an outer and an inner surface. The liquid overlaps the inner wall by a tenth of the wall thickness. A gap would create a layer of air and a bright false edge.
- **Color belongs in volume.** Absorption makes thick areas darker than thin ones. Density is per meter, so divide it when the bottle grows.
- **Separate legibility from the effect.** Put the label and the reflective parts under different lights. Then either can change without the other.
- **Meter lights from distance.** `sweep` converts an intended gray-card reading into watts with the rule in [lighting](../../lighting/SKILL.md#power-and-distance).

## Scope

The [scene check](../../studio-toolkit/tests/bottle_check.py) covers framing, sweep direction, label isolation and closed meshes. The published still is frame 84 in Cycles on a CPU. The bottle, name and label are original to this example. EEVEE, caustics and a full-resolution movie were not evaluated. Reproduce the shot with the [toolkit commands](../../studio-toolkit/references/operations.md).
