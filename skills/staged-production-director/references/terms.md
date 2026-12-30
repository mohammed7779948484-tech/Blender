# Realism techniques in context

Start from an observation, propose a cause, choose the smallest intervention that can test it and inspect the result. For a first reading, follow the sequence. During production, go straight to the decision at risk. The measurements below are examples. Use the actual scene dimensions in a brief. The [production glossary](production-language.md) covers planning, geometry, compositing and delivery.

## A connected example with twelve techniques

The hero car crosses a wet road beside a fabric canopy. This example connects 12 techniques across six decisions. Establish the reference, blockout and rough motion first. These twelve techniques are options. The number of assignments depends on the shot. One wheel may need several corrections, while a complete shot may need no simulation.

1. **Establish the contact surface.** Work on a short road section. Use **Noise Displacement** for a bump that changes the geometry. Match the collision surface to the displacement that affects the tires. Keep fine asphalt grain in the shader. Verify the evaluated road profile before solving contact.
2. **Calibrate the surface response.** Set up **PBR Materials**, then add **Normal Maps** on the accepted geometry. Inspect reflected streetlights at a low angle. If a level puddle loses an off-screen reflection, test **Planar Reflections** where supported. In Cycles, inspect the material and ray paths first.
3. **Repeat a proven asset.** Approve one lamp before populating the street. In Blender, use linked data or Geometry Nodes and lock exclusion zones. Test **GPU Instancing** where the engine supports it. Verify the rendering backend before attributing a performance gain to GPU instancing.
4. **Solve connected motion.** Use **Raycast Suspension** if the road profile warrants it. Once the wheel and steering controls are stable, use **Inverse Kinematics** to keep a visible driver's hands on the steering wheel. A suspension change requires another check of steering and hand contact.
5. **Time secondary effects.** Establish wind direction, attachment points, gravity and collision geometry for the canopy before **Cloth Simulation**. Derive spray emission from the frame and position of tire contact with water. Use **GPU Particles** when the system supports them. If hardware acceleration is optional, a verified alternative can meet the same visual goal.
6. **Respect the event sequence.** If the sky drives the lighting, bring a low-cost **Volumetric Clouds** test forward, before locking exposure and light direction. Resolve the final volume once the lighting works. Reserve **Fractal Lightning** for a scripted discharge. Use **Voronoi Fracture** if an impact breaks glass. Prepare fragments and internal faces before the collision solve, activate them at impact and synchronize dependent debris and particles.

**Dependency check.** Replacing true displacement on a flat road with a normal map leaves the wheel height unchanged. If spray appears before contact, inspect the emitter position and timing before increasing particle count. For a parked car in clear weather, keep the surface, contact and image checks and omit the unused effects.

## Form and composition

| Term | When and how to use it | Acceptance test |
|---|---|---|
| Silhouette | When the subject is ambiguous, render its filled outline without surface detail. | Identify the hero from the front, side and three-quarter views at thumbnail size. Adjust proportions or viewpoint if recognition fails. |
| Negative Space | Reserve quiet areas where type will appear or the subject risks merging with the background. | Test the longest copy in all required landscape and portrait crops. Check moving props against the subject's outline. |
| Leading Lines | When a busy facade obscures the route, use rails, curb edges or bands of light to lead the eye. | Trace the projected edges to their point of convergence in the final crop. Confirm that they lead toward the intended subject. |
| Blocking | Set masses, poses and movement with dimensioned proxies. | Compare a proxy car's width with the lane and its height with nearby doors. Test the opening, closest approach and exit. |
| Bevel | Round a manufactured edge to the radius implied by the material and fabrication method. | Sweep a light strip across the edge at the closest distance. Refine the radius if the contour looks inflated or the highlight disappears. |
| GPU Instancing | Reuse approved lamp or tree geometry with per-instance transforms. | Compare memory and frame time for the same view. Confirm the engine's draw path before crediting the GPU. Shared mesh data alone establishes data reuse. |
| Level of Detail (LOD) | Choose lighter distant assets based on projected pixel size and closest approach. | Play the approach through each transition. Check for silhouette pops, shifting shadows and material changes. |

## Surface response and reflections

| Term | Decision and action | Acceptance test |
|---|---|---|
| Physically Based Rendering (PBR) Materials | Use base color free of baked shadows. Set metallic and roughness according to material type. Interpret scalar and normal maps as data in the correct encoding. | Move a test light, then compare neutral and shot lighting at locked exposure. The highlight must move with the lighting, and concrete must retain a dielectric response. |
| UV Mapping / Texel Density | Match texture resolution per unit of surface before adding wear. Align the brick pattern across facades. | Apply a checker. Compare tile dimensions on adjacent walls and inspect stretching around corners and seams. |
| Roughness | Adjust microfacet spread when paint looks like plastic or when handling and moisture change the finish. | Lock base color, exposure and source size. Compare the width of the same reflection before and after the change. |
| Normal Maps | For detail that affects lighting while preserving the silhouette, feed tangent-space normal data through a Normal Map node using Non-Color input. | Inspect seams under side light. If recesses appear raised, check the green-channel convention and tangent basis against the source before inverting any channel. |
| Bump | Convert a scalar height signal into a perturbation of the shading normal. | Compare grazing highlights. The silhouette and contact surface should remain fixed. |
| Noise Displacement | Move geometry when a broken edge or uneven terrain needs real relief. Set amplitude and wavelength in scene units and supply enough subdivisions. | Inspect shadow, silhouette and evaluated geometry. Include tire-scale bumps in the collision mesh and exclude microscopic grain. |
| Planar Reflections | For a mirror or level puddle, consider a supported plane-based solution if screen-space reflections lose off-screen objects. | Move the source object out of the camera view while its reflection should remain visible. Check clipping and compare quality and frame cost with available ray tracing. |

### Two independent briefs

**Damaged entrance.** Use a geometry test when face-on detail disappears at the edge.

> The brick joints read from the front, but the broken edge of the entrance looks straight in profile. Preserve the brick material. Mask geometric displacement to the damaged edge and leave the pores in the normal map. Return matching before-and-after views at a grazing angle under the same light. Measure the door opening to confirm that its width is unchanged.

**Painted panel.** Isolate surface response when the contour is already correct.

> Keep the painted panel, lens and light fixed. Broaden the reflected strip by adjusting roughness alone. Return neutral and grazing views at matching exposure. If the highlight breaks at a mesh seam, inspect normals before adding scratches.

## Motion and interaction

| Term | Prerequisite and action | Acceptance test |
|---|---|---|
| Pivot / Rigging | Place the origin at the mechanical joint. Separate wheel spin from steering and body motion. | Spin the wheel through one full turn in place. Its hub must stay centered. Sweep the hinge or axle through its full range. |
| Arc Length | Once the route is fixed, parameterize travel by distance along the curve. Unevenly spaced control points can change speed at constant parameter increments. | Compare distances over equal time intervals on the constant-speed section, on straights and through bends. |
| Raycast Suspension | Cast from each wheel mount along the suspension axis against the evaluated road. Exclude the vehicle. On level ground with a vertical ray, subtract the tire radius from the hit distance to obtain the mount-to-hub distance. Set compression, rebound limits and damping. | Cross a bump and a sharp edge. Measure tire gap, spring travel and body recovery. A single ray can miss a ledge. Define the no-hit response and test for persistent oscillation. |
| Inverse Kinematics (IK) | After the rig and target are stable, solve the chain for a planted foot or a hand on a steering wheel. Control the bend plane with a pole target. | Test maximum reach and watch for contact drift and elbow or knee flips. Adjust the bend direction if needed. |
| Easing / Spacing | Shape acceleration through the distance traveled between frames. Preserve linear travel during a constant-speed cruise. | Inspect the speed curve and braking distance, then play the stop at delivery speed. |
| Stagger / Follow Through | Offset the start of related actions and allow flexible parts to keep moving after their driver stops. | Let a beam move before a character turns toward it. Check that the delay reads as a reaction and remains connected to the trigger. |
| Overshoot / Settle | On a flexible title card, test a small excursion past the target and a damped return. Keep precise measurement displays steady. | Check for decreasing amplitude and final alignment. Count reading time only after the text settles. |
| Cloth Simulation | Establish scale, gravity, pin weights, anchor positions and collision thickness before simulating the canopy. | Test rest and the strongest gust. Reopen the cache and inspect folds, penetrations and stability through the whole response. |
| Voronoi Fracture | Place fracture seeds around the impact and assign interior surfaces. Prefracturing creates pieces. Drive their separation through impact timing and dynamics. | Require intact surfaces without visible cracks before impact. Inspect separation timing, penetration, mass and contact afterward. |
| GPU Particles | Drive dust, spray or spark emission, velocity and lifetime from the event. Verify the simulation backend. | Compare onset, density, lifetime, collisions and frame cost over a continuous range. Reopen the shot to verify seed or cache stability. |
| Bake / Cache | Save evaluated results after inputs are stable. Record the cache path, version and supported frame range. | Open a middle frame in a fresh session and sample other times. Recompute affected caches after collider, time scale or frame rate changes. |

### Rolling without slip

For a wheel of radius 0.32 m, one revolution covers about 2.011 m. Use signed travel `s` and radius `r` to compute rotation in radians, `θ = s/r`. Confirm the local axle direction. Mark the tire and inspect a **quarter turn** after about 0.503 m. The mark should move by 90°. Matching start and end images alone can also describe a stationary wheel. Verify a complete turn, reverse and a stop. On a bend, measure each wheel's path independently. A skid requires a separate slip model.

## Camera, light and atmosphere

- **Focal Length / Field of View.** Focal length and sensor dimensions determine coverage. Perspective depends on viewpoint. Use a full-frame sensor and fixed sensor fit. First compare 24, 50 and 85 mm from the same position. Then try 24 mm to establish the environment, 50 mm at a medium distance and 85 mm from farther away for a product. Match the subject's size by moving the camera and compare near-to-far proportions. Record which variable changed in each test.
- **Dolly / Zoom / Parallax.** Move the camera to reveal differences in relative motion between depth layers. A zoom changes focal length while the viewpoint stays fixed. Track a nearby post against a distant facade to distinguish the two.
- **Orbit / Tracking / Crane.** Orbit to reveal shape, track to maintain a subject's position or change elevation to reveal scale. Choose one motivated primary move. Inspect the horizon, acceleration, roof clearance and occlusion throughout. Use a locked view when movement harms clarity.
- **Depth of Field / Rack Focus.** Set a measured focus distance and aperture. Shift focus between targets when attention changes. Check subject detail and text at the nearest and farthest positions for the full reading interval. Excessive blur can make a city look miniature.
- **Key / Fill / Rim / Practical.** Model form with the key, control shadow contrast with fill and separate an edge with a rim when necessary. Motivate a light with a visible source such as a storefront. Isolate each contribution and check shadow direction.
- **Contact Shadows / Ambient Occlusion.** Verify geometry contact, then examine the local shadow. Apply occlusion sparingly. Check for dark halos and double-darkening where indirect lighting already accounts for occlusion.
- **Aerial Perspective / Volumetric Haze.** Reduce contrast progressively with distance while preserving foreground blacks. Compare successive rows of buildings with the medium on and off. Keep the horizon legible. Use a scattering medium when a shaft of light must interact with geometry.
- **Volumetric Clouds.** For a cloud fly-through or moving shadows, set density, feature scale and wind direction in world units. Test cloud edges, cast shadows, parallax, noise and render time before extending the solve.
- **Fractal Lightning.** For a storm, design a primary discharge with shorter, thinner branches. Keep a stable random seed within one strike. Synchronize the environmental flash and decay. Inspect the result at speed and avoid distracting repeated flicker.

## Finishing

- **Motion Blur.** Set blur from displacement and exposure duration. At 24 fps a 180° shutter corresponds to 1/48 s. Inspect sharp motion first. Check for repeated frames before increasing blur. Review the vehicle edge, lettering and tire contact with blur enabled.
- **Color Management / Grade.** Establish the view transform and exposure before judging materials. Match shots before adding a creative grade. Compare a reference color in the exported file on the target display.
- **Bloom / Halation / Grain / Vignette.** Bloom spreads light around highlights. Halation produces a film-like colored fringe around bright areas. Grain introduces fine texture. A vignette darkens the frame edges. Toggle each effect independently and compare highlights, edges and quiet areas. Retain only contributions that support the reference and readability.
