# Realism techniques in context

Choose a technique because it changes something the audience can see or a constraint you can measure. The order follows dependencies. The [broader glossary](production-language.md) covers planning, geometry, editorial and delivery.

## A connected example with twelve techniques

Consider a vehicle crossing uneven ground in a storm. First approve the reference, blockout and rough motion. The twelve techniques below are optional. The number of assignments depends on the shot, and a single contact problem may require several tests.

1. Establish terrain scale before **Noise Displacement**. Limit amplitude, preserve intentional flat areas and verify the evaluated contact surface. Keep asphalt grain in the shader unless it changes the silhouette or contact.
2. Use **PBR Materials** for surface response and **Normal Maps** for fine detail. Check roughness before considering **Planar Reflections** on a flat wet area. Test actual renderer support. Cycles can trace the reflection directly.
3. Populate repeating objects with instances after scale and exclusion zones are stable. In Blender, use linked data or Geometry Nodes. Claim **GPU Instancing** only after verifying the renderer and device actually use that path.
4. Sample the finished road for **Raycast Suspension**. Use **Inverse Kinematics** to hold a driver's hands on the steering wheel once the controls move.
5. Drive **Cloth Simulation** from the accepted motion and collision geometry. Trigger spray at contact. Treat **GPU Particles** as an implementation choice requiring runtime evidence.
6. Build **Volumetric Clouds** only if the sky is visible. Synchronize **Fractal Lightning** with an illumination change. Use **Voronoi Fracture** only for a motivated break, with impact timing, interior faces and debris motion.

If the brief changes to a parked vehicle in clear weather, retain the surface, contact and image checks. Remove unused effects.

## Form and composition

| Term | Action | Proof |
|---|---|---|
| Silhouette | Read the object as a filled outline before adding details. | Identify it from front, side and three-quarter views at display size. |
| Negative Space | Preserve quiet areas around the focal point and text. | Check that edges and moving props never merge with the subject unintentionally. |
| Leading Lines | Use rails, curb edges or light bands to guide attention. | Trace where the lines lead in the final crop. |
| Blocking | Set major masses, poses and movement with proxies. | Test opening, closest approach and exit before investing in detail. |
| Bevel | Round a manufactured edge to a plausible radius. | Sweep a highlight across it and inspect the silhouette for inflated proportions. |
| GPU Instancing | Reuse geometry with per-instance transforms. | Compare memory and render cost for the same view. Linked objects alone establish data sharing only. |
| LOD | Select levels of detail by projected size. | Inspect transitions in motion for silhouette popping and material changes. |

## Surface response

| Term | Action | Proof |
|---|---|---|
| PBR Materials | Separate base color, roughness, metallic and normal inputs. | Check under neutral and shot light with exposure locked. |
| UV Mapping / Texel Density | Match texture resolution per unit of surface and align directional details. | Compare a checker across seams, corners and adjacent parts. |
| Roughness | Adjust microfacet spread to control reflection sharpness. | Compare the width of the same light reflection at fixed exposure. |
| Normal Maps | Read tangent-space normals as non-color data through a Normal Map node. | Check tangent orientation and seams. The outer contour should stay fixed. |
| Bump | Convert a scalar height signal into a shading perturbation. | Check highlight relief in grazing light. Contact geometry stays unchanged. |
| Noise Displacement | Move real geometry using a band-limited height field at a measured scale. | Inspect the silhouette and collision surface with enough subdivisions. |
| Planar Reflections | Use a supported plane-based solution for flat reflectors when appropriate. | Inspect edge clipping, off-screen objects and camera movement. |

Example brief — Keep the painted panel and lens fixed. Broaden the reflected strip by adjusting roughness alone. Return neutral and grazing views at matching exposure. If the highlight breaks at a mesh seam, inspect normals before adding scratches.

## Motion and interaction

| Term | Action | Proof |
|---|---|---|
| Pivot / Rigging | Put the origin at the mechanical joint and separate control from mesh. | Sweep the complete range and check the hinge or axle stays centered. |
| Arc Length | Integrate traveled distance along the curve for speed and rotation. | Compare equal-time distances on straights and bends. |
| Raycast Suspension | Cast toward the evaluated road, solve wheel center from the hit and radius, limit travel, then filter body motion. | Measure tire gap, spring limits and recovery over a bump. Define behavior for a missed ray. |
| Inverse Kinematics (IK) | Position an endpoint and control the bend plane with a pole target. | Test reach limits, planted contact and joint flips. |
| Easing / Spacing | Shape acceleration with the distances traveled between successive frames. | Compare displacements against intended weight and braking distance. |
| Stagger / Follow Through | Delay related actions and allow flexible parts to continue after the driver stops. | Check the sequence reads without synchronized starts or stray late motion. |
| Overshoot / Settle | Let an elastic system pass the target and decay toward rest. | Verify decreasing amplitude and final alignment. |
| Cloth Simulation | Establish scale, pin weights, collision thickness and motion before caching. | Inspect folds, penetration and stability over a continuous range. |
| Voronoi Fracture | Place fracture seeds around the impact and assign convincing interior surfaces. | Confirm parts stay joined until impact, then separate with credible mass and contact. |
| GPU Particles | Drive emission, velocity and lifetime from the event. Verify the compute backend. | Check onset, count, collisions and playback. Use a CPU or instanced alternative when needed. |
| Bake / Cache | Freeze expensive evaluated results once inputs are stable. | Reopen the saved project, sample different frames and invalidate caches after upstream changes. |

For a wheel of radius 0.32 m, one revolution covers about 2.011 m. In pure rolling, the signed rotation in radians is `θ = s/r`. Use distance along the path, check the local axle sign, and verify a full turn, reverse motion and a stop. A skid requires a separate slip model.

## Camera, light and atmosphere

- **Focal Length / Field of View.** With sensor fit and camera position fixed, compare 24, 50 and 85 mm. Focal length changes coverage. Moving the viewpoint changes perspective.
- **Dolly / Zoom / Parallax.** Travel changes near-to-far relationships. A focal length change reframes from a fixed point. Watch a nearby edge against a distant landmark.
- **Orbit / Tracking / Crane.** Move around, alongside or vertically relative to a subject. State what the move reveals and inspect occlusion along the entire path.
- **Depth of Field / Rack Focus.** Set a measured focus distance and aperture. Transfer focus at a story beat. Verify text remains readable for its intended duration.
- **Key / Fill / Rim / Practical.** Establish the dominant direction, shape shadow contrast, separate edges and motivate light with visible sources. Disable each contribution in turn.
- **Contact Shadows / Ambient Occlusion.** Check actual contact first. Use occlusion sparingly for local separation and avoid double-darkening corners.
- **Aerial Perspective / Volumetric Haze.** Reduce contrast with distance while preserving foreground blacks. Compare near and far detail with the medium disabled.
- **Volumetric Clouds.** Define density, scale and light transport. Check noise and cloud parallax through camera travel.
- **Fractal Lightning.** Use a branching discharge with smaller secondary paths. Match the flash to surfaces and sky and check the timing at playback speed.

## Finishing

- **Motion Blur.** At 24 fps a 180-degree shutter corresponds to 1/48 s. Inspect sharp motion first, then check blur length, text and contacts.
- **Color Management / Grade.** Establish the view transform and exposure before judging materials. Match shots before adding a creative grade.
- **Bloom / Halation / Grain / Vignette.** Apply only the effect supported by the reference. Compare highlights, frame edges and still areas before and after each operation.
