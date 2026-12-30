# Production language by decision

Use these terms to diagnose a specific problem. A useful brief names what the viewer sees, the control to change, what stays fixed and the evidence to return. Follow the [production sequence](pipeline.md) and consult the [realism guide](terms.md) for mechanics and optical effects.

## Intent, hierarchy and timing

| Terms | Decision and action | Check or failure signal |
|---|---|---|
| Creative Brief / Shot List | Define the audience, promise and delivery format. Assign each shot one job. | Remove a shot in the edit. If nothing is lost, reconsider its purpose. |
| Reference Breakdown / Moodboard | Extract measured ratios, palette, materials and lighting direction from selected images. Assign each reference a role. | Resolve conflicting lenses or times of day before building. |
| Art Direction / Visual Hierarchy | Set the visual rules and rank elements by contrast, scale, placement and motion. | At thumbnail size, the intended subject attracts attention first. |
| Value Study / Color Script | Test light and dark masses in grayscale, then map changes in palette across shots. | If the subject disappears in grayscale, fix separation before adding saturation. |
| Style Frame / Hero Frame | Establish the recurring visual treatment, then compose the decisive story moment. | Compare other shots against the style frame and the key reveal against the hero frame. |
| Storyboard / Animatic | Draw the main changes. Play the drawings as a timed edit with provisional sound where appropriate. | Test reading time and pauses before detailed animation. |
| Establishing Shot / Reveal / Payoff | Establish geography, expose new information, then show its consequence. | Watch without narration. The reveal must arrive early enough for the consequence to register. |
| Staging / Screen Direction | Arrange action for an unobstructed view and maintain a consistent side of the action axis. | Check eyelines and travel across cuts. Show a deliberate crossing of the 180-degree line or reestablish geography. |

## Space, construction and detail

| Terms | Decision and action | Check or failure signal |
|---|---|---|
| Blockout / Greyboxing / Blocking | Represent volumes cheaply. Block the subject's poses, travel and interaction within them. | Test the most demanding camera angle and tightest turn before modeling trim. |
| Layout / Scene Scale | Place sets and camera in consistent units using a known human, door or wheel dimension. | Measure a second object independently. Scaling the camera move alone can hide a wrong set scale. |
| Perspective / Vanishing Point / Horizon | Extend projected parallel lines to locate convergence and eye level for a level camera. | Match multiple line families. A sloping surface can have a different vanishing point. |
| Lens Shift | Reframe a level architectural camera using Shift Y while preserving upright verticals. | Compare central and edge columns. Keep converging verticals when intentional. |
| Primary / Secondary / Tertiary Forms | Build the silhouette, then panels and joints, then fasteners and edge detail. | Hide small parts. The object must still be identifiable. |
| Modular Modeling / Kitbashing | Set a grid, pivots, interfaces and material scale before combining parts. | Inspect seams at repeated corners and check asset licenses. |
| Parametric Modeling | Define dimensions, counts and constraints as reusable inputs. | Try minimum and maximum dimensions and verify wall thickness and clearances. |
| Topology / Edge Flow | Route edges around bends, openings and deformation zones. | Inspect wireframe and a bent pose for pinching. |
| Subdivision Surface / Support Loops | Place control edges to retain shape under subdivision. | Compare the base cage and evaluated silhouette under a moving highlight. |
| Face Normals / Smooth Shading / Weighted Normals | Correct face orientation, decide which edges stay sharp and tune shading across broad faces. | A sliding reflection reveals shading discontinuities. Check geometry before changing normals. |
| Solidify / Boolean | Give surfaces physical thickness and cut openings with intersecting volumes. | Check for coincident faces, inverted walls and non-manifold results. |
| Retopology / UV Unwrap / Texture Baking | Establish a clean target mesh, unfold it and transfer detail from the source. | Inspect distortion, island margins, projection misses and seams at target resolution. |
| Proxy / Hero Asset | Use cheap stand-ins for layout and final geometry for close views. | Match bounds, origins, contacts and pivots before swapping. |
| Set Dressing / Scattering | Place meaningful groups manually, then distribute repeated background elements with masks. | Protect paths, signs and negative space. Inspect the nearest pass. |
| Procedural Variation / Seed | Vary scale, rotation and material within a plausible range. Lock the seed for comparisons. | Rebuild twice and check that unrelated elements stay fixed. |
| Decals / Weathering / Imperfections | Place labels and wear where use, water or exposure would cause them. | Check projection, stretching, Z-fighting and whether dirt obscures the design. |

## Materials, light and atmosphere

| Terms | Decision and action | Check or failure signal |
|---|---|---|
| Look Development / Clay Render | Use a neutral material override to isolate form, then evaluate material response under repeatable light. | If the defect survives the clay pass, inspect shape or lighting first. |
| Albedo / Base Color / Metallic / Specular | Separate surface color from lighting. Choose conductor or dielectric behavior and tune reflection with appropriate material inputs. | Look for baked shadows, implausible tinted dielectric highlights and unintended metallic paint. |
| Triplanar / Box Mapping | Project seamless materials along axes and blend projections on irregular surfaces. | Check axis seams and scale. Use UVs for precise labels and directional patterns. |
| Fresnel / IOR / Transmission | Use index of refraction to control angular reflectance and refraction on a transmissive surface. | Compare facing and grazing views with real thickness and a readable background. |
| Coat / Clearcoat / Anisotropy | Use a separate coating for varnish or paint. Orient a brushed highlight along the surface tangent. | Rotate the light and check the second highlight or directional streak follows the material. |
| Subsurface Scattering (SSS) | Set a plausible scattering distance in scene units for skin, wax or translucent solids. | Check thin backlit edges and retained pore detail in front light. |
| Image-Based Lighting (IBL) / HDRI | Orient a high dynamic range environment to provide light and reflections. | Compare a chrome sphere, gray sphere and cast shadow against the reference. |
| Global Illumination (GI) / Light Bounces | Test indirect illumination, bounce tint and interior transport. | Increase bounce depth in a small crop and check convergence before paying the full cost. |
| Raking Light / Softbox / Negative Fill | Reveal relief with grazing light, shape broad reflections with an area source and reduce spill with a dark flag. | Compare one intervention at a time at locked exposure. |
| Ray Tracing / Path Tracing / Rasterization | Choose visibility and light transport methods for the required reflections, shadows and performance. Path tracing samples light paths using rays. | Compare glass, off-screen reflectors and noise on the actual target renderer. |
| Volumetric Scattering / God Rays | Use a participating medium and occluders to make shafts of light visible. | Disable the volume and check that the subject retains contrast when reenabled. |

## Rigging, movement and simulation

| Terms | Decision and action | Check or failure signal |
|---|---|---|
| Parenting / Constraints / Local and World Space | Establish transform ownership and the coordinate space in which each limit operates. | Move the parent and check the child for double transforms. |
| Forward Kinematics (FK) / Skinning / Weight Painting | Pose a joint chain from its root and bind vertices with controlled influences. Use IK for planted endpoints. | Bend and twist extreme poses. Inspect joint volume and sliding contact. |
| Keyframes / Interpolation / F-Curves | Choose Constant for holds, Linear for uniform changes and Bézier for shaped transitions. | Inspect slopes and overshoot between keys at playback speed. |
| Timing / Anticipation / Overlap | Set beat duration, prepare the action and let secondary parts finish later. | Check that the preparation reads and the follow-through avoids the next beat. |
| Tangent / Yaw / Pitch / Roll | Orient along the trajectory and define an up vector. Control heading, elevation and banking separately. | Inspect sharp bends and near-vertical sections for sudden 180-degree flips. |
| Swept Volume / Clearance | Test the space occupied throughout movement, including corners, protrusions and turning overhang. | Sample between keys. A clear centerline can still produce a collision. |
| C¹ Continuity | Match position and first derivative across a join for smooth velocity. | Compare position changes per unit time on both sides. A matching tangent direction alone can hide a speed jump. |
| C² Continuity | For a crane descent that blends into tracking, match position, velocity and acceleration at the join. | Sample on both sides at subframes. Compare first and second time derivatives. Matching key positions alone cannot establish continuity. |
| Pan / Tilt / Truck / Pedestal | Rotate horizontally or vertically in place, or translate sideways or vertically. | Use foreground parallax to distinguish rotation from travel. |
| Match Move / Camera Tracking | Recover camera movement from fixed features and establish real scale from known distances. | Check track residuals and a test object for drift against the plate. |
| Rigid Body / Collision / Substeps | Set collision shapes, scale and margins, then raise substeps for fast or thin contacts. | Test for tunneling, gaps and resting jitter before baking. |
| Wind / Turbulence / Secondary Motion | Establish prevailing direction, then add irregular detail and delayed response. | Compare nearby objects for coherent wind and distinct inertia. |
| Fluid Simulation / VDB | Test domain bounds, sources, timing and collisions at low resolution. Use VDB for volume grids. | Reopen the cache and check frame alignment. A grid alone does not reproduce the solver. |

## Finishing and delivery

| Terms | Decision, action and evidence |
|---|---|
| Render Passes / AOVs / Cryptomatte | Request the channels needed for the grade and object masks. Inspect an EXR and check transparency and edge coverage. |
| Z-Depth / Mist Pass | Use depth for distance-dependent operations and Mist for a controlled normalized fade. Check near limits and silhouette edges. |
| Compositing / Light Wrap / Shadow Catcher | Integrate edges and contact with the plate. Toggle the contribution to catch halos and doubled shadows. |
| Scene Linear / AgX / Highlight Roll-off | Composite light in scene-linear space. Evaluate highlights through the selected view transform. Check for double application after export. |
| Adaptive Sampling / Noise Threshold / Denoising | Compare noisy crops and denoised fine detail at the target resolution. Test adjoining frames for shimmer. |
| Temporal Coherence / Anti-aliasing | Inspect narrow rails, hair and repeating patterns over time. Distinguish edge crawl from noise before changing sampling. |
| Color Correction / Color Grading | Balance shots first, then shape the creative look. Compare scopes, neutrals and skin across cuts. |
| Match Cut / Continuity / Handles | Align a shape, action or eyeline at the cut. Retain extra frames on either side for editorial changes. |
| Frame Sequence / Encoding / QC | Check for missing or duplicate frames before encoding. Decode the actual file and confirm duration, frame rate, color, sound and playback. |
