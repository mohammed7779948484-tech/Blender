# Resume a production project

Read the request, shot brief, `briefs/continuity.json` and last accepted file. Verify the scene and frame before editing. In the [review log](../assets/review-log.md), separate the visual goal from the technique. To clarify a glass edge, test side lighting or a camera angle change individually. Keep simple edits lightweight. A direct edit can use one check without a new template, a fixed number of stages or the optional tracking script.

## Optional file tracking

Run the following from the director skill. Paths for scenes, evidence and tracked inputs resolve inside the selected project. The status command is read-only.

~~~powershell
$p = "D:\Studio\MyShot"
py -3 -B scripts/review.py --project $p status
~~~

1. Save a named or numbered version, preserving the previous accepted file. Save live MCP changes separately before checking them.
2. Open the preview. For motion, inspect the start, middle, end and timing with a video or multiple samples. The script checks file identity. The reviewer evaluates the image. Observe any user approval point.
3. Record only what you inspected. Replace these examples with real paths and observations. Repeat `--track` for source files, `--proof` for evidence or `--after` for specific accepted dependencies.

~~~powershell
py -3 -B scripts/review.py --project $p accept form --scene scene/form.blend --proof previews/front.png --track src/props/body.py --note "Glass edges are complete and the base touches the surface."
py -3 -B scripts/review.py --project $p reject lighting --after form --scene scene/lighting-a.blend --proof previews/light-a.png --note "The reflection covers the label. Move only the light source."
~~~

The script records reviews and file fingerprints under `studio_reviews` in `briefs/continuity.json` and preserves other fields. It does not back up the underlying files. Keep those versions available. Maintain `approved`, `locked`, `proof`, `next_task` and the written log. Send only the resulting current assignment when delegation is authorized.

## Interpret the result

- `current` indicates whether recorded inputs still match the latest acceptance. Read `changed` for modified or missing files. If a dependency changed, start with `check_first`. Reassess downstream decisions after replacing an accepted input.
- `corrections` lists notes for rejected alternatives. The prior accepted version remains the baseline while its files are intact. Recheck a proposed replacement before acceptance and preserve independent work.
- Untracked relationships, unsaved Blender state and visual quality remain outside this check. Preserve relative folder structure when moving the project.
