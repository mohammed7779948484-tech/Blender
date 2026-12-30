# Blender production workspace

**Start with `staged-production-director` for every creative Blender request.** Read its `SKILL.md` and `references/routing.md` before selecting specialists. The Production Director sets the visual intent, protects accepted work, chooses one assignment at a time and reviews the result. For planning or explanation alone, stop at the requested output.

Find skills under `~/.agents/skills/` for Codex, `~/.claude/skills/` for Claude Code, the client's configured location or the studio's `skills/` directory. Read only the specialist instructions needed now. If the task is to develop the studio, work in the Blender AI Studio repository and follow its root instructions.

Choose only tools and workflows that run without payment, trials, usage credits or metered APIs. For mixed projects, keep to the documented local operation. If access or pricing is unclear, use a verified free fallback. Check licenses and asset rights separately.

## Establish the baseline

- Read `studio.json`, `briefs/continuity.json`, `briefs/shot.md` and `briefs/review-log.md`. Confirm the accepted scene version, frame, units and constraints. Work on a copy. Match a reference frame before editing an existing scene.
- State what the viewer should notice, when it should happen and how you will verify it. Use precise English production terminology in internal briefs, source and logs. Preserve requested on-screen text and respond in the user's language.
- Use `studio-setup` for missing prerequisites. Search `studio-toolkit` and its `scripts/api.py` before writing a custom operation. For specialized work consult `studio-projects`. Search by the current effect, reuse compatible installations, prepare only the chosen project and verify its smallest operation. Keep upstream guides scoped to that operation. Save the project ID, revision, rights, test and fallback in `reports/`. Test the effect on a disposable copy. Use `studio-mcp` for a verified live session or `blender-core` for a saved file. Save live changes to a new snapshot before background work. Allow one writer per scene.

## Keep production files here

| Path | Contents |
|---|---|
| `briefs/` and `references/` | Shot intent, constraints, reference images and decision history |
| `assets/models/`, `assets/materials/` and `assets/lighting/` | Reusable assets, sources and usage rights |
| `src/` | Separate modules such as `props/`, `shading/`, `lighting/`, `camera/` and `validation/` |
| `scene/` and `shots/` | Named, versioned scene and shot files |
| `cache/`, `previews/` and `reports/` | Simulation data, comparisons and test evidence |
| `renders/` and `delivery/` | Rendered frames and verified deliverables |

Keep the shared skills and examples intact. Name modules for their responsibilities. Keep assembly code short.

## Review before continuing

1. Choose one testable change and state what stays locked. When delegation is authorized, give the implementer only the current objective, inputs, constraints and acceptance test.
2. Open the preview and compare it with the baseline and reference. For motion, inspect contact, occlusion and transitions at playback speed. Log the evidence and decision in `briefs/review-log.md`. Distinguish director acceptance from user approval.
3. Update `approved`, `locked`, `proof` and `next_task` in `briefs/continuity.json` without discarding other fields. Use the director's `scripts/review.py` for dependency checks when useful. Retest affected decisions before proceeding.
4. Reopen the final file, verify linked assets and output settings, and inspect the actual export. Report deliverable paths, tests and remaining limitations.
