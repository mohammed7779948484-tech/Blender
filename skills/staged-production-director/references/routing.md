# Specialist routing

`staged-production-director` owns each creative request. Use the [production sequence](pipeline.md) to identify the current decision. Consult [production language](production-language.md) and [realism techniques](terms.md) when translating intent into a check. Read only the relevant skills. One comparison can settle several decisions.

| Decision | Skills to consult | Evidence to request |
|---|---|---|
| Brief and capabilities | studio-setup, blender-core, studio-mcp, studio-toolkit, studio-projects | Protected source, units, version, tested live or file route, available operations |
| Art direction | realistic-style, environment-artist | Reference with scale cues, palette, value hierarchy and protected features |
| Story and reading time | camera-cinematography, blender-video-editing | Timed boards showing when each idea becomes clear |
| Layout | archviz, scene-assembly, blender-scene-setup, blender-environment-kits | Dimensions, depth layers, clear paths and sightlines |
| Previsualization | blender-animation, blender-camera-framing | Proxy movement and critical occlusions |
| Hero and props | vehicle-artist, prop-artist, blender-hardsurface-modeling, blender-sculpting | A silhouette from each of three views (front, side and three-quarter) with joint positions |
| Set dressing | set-dressing, vegetation-artist, blender-geometry-nodes | Density layers, exclusions and reproducible seed |
| Surface response | lookdev, blender-pbr-materials, blender-retopology-uv, blender-texture-baking | Neutral and scene lighting comparison, UV checks for mapped textures |
| Deformation and interaction | blender-character-rigging, blender-facial-shapekeys, blender-clothing, blender-hair-grooming, blender-simulation | Contact and deformation checks on proxies, then a continuous sample on final assets |
| Camera, light and atmosphere | camera-cinematography, lighting, blender-lighting-lookdev, blender-weather-fx | Edge, skin and glass response, consistent exposure and screen direction |
| Finishing and review | blender-compositing, blender-asset-qa, blender-rendering | Controlled comparison, independent file check and measured frame cost |
| Delivery | blender-export-pipelines, blender-pipeline-automation, blender-video-editing | Reopened package, reimported asset or decoded movie |
| Conditional work | blender-stylized-npr for stylization, blender-game-optimization for engine budgets, blender-gaussian-splats for capture data, blender-addon-development for a recurring gap | Demonstrate a need and verify version support, especially native Gaussian Splats on 5.3 |

## When to involve an upstream project

Use [studio-projects](../../studio-projects/SKILL.md) for a decision that benefits from a specialized implementation. Start with the [task map](../../studio-projects/references/routing.md). The P prefix distinguishes projects from toolkit rows. Check a matching installed tool before acquiring another copy. Read the exact project record for scope, license and fallback. For an unfamiliar callable, use the [documentation workflow](../../studio-projects/references/context7.md), then verify the intended operation locally. The director keeps responsibility for visual acceptance.

## From decision to assignment

1. Choose one outcome. Read the artistic guidance, then the implementation skill. When explaining the choice to the user, give the standard English term alongside the explanation in their preferred language. Give the implementer only the information needed for this change.
2. For live work, inspect actual session tools. For saved files, search the toolkit and core runner. Probe any add-on on a small copy. Record its version, result or fallback and visual trade-off.
3. Preserve a matching baseline. Request one change in the owning module, one comparable frame and a measurement. Use one writer per scene. Run an independent check, open the preview yourself and select the next assignment from the comparison.
4. Update `briefs/continuity.json` with accepted file and frame in `approved`, constraints in `locked`, evidence in `proof` and the next decision in `next_task`. Keep director decisions separate from user approval.
5. When delegated, retain each brief actually sent and its result. Keep drafts separate. Apply the same review standard to direct work.

For an existing street with no traffic, preserve the buildings. Test lanes, distance, speed and intersection clearance with proxies. Confirm vehicle dimensions and axles before wheel rotation and braking. Separate the descending camera from traffic control. Check sign occlusion before tuning atmosphere. See the [street case](street.md) and [motion briefs](motion-briefs.md).
