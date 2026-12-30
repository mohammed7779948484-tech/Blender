# Blender AI Studio repository rules

For every creative Blender request, **start with [staged-production-director](skills/staged-production-director/SKILL.md)**. The Production Director owns art direction, the order of work and acceptance. Use its [routing guide](skills/staged-production-director/references/routing.md) to select only the specialists needed for the current decision. A small edit can take a single review cycle. If asked only to explain or plan, stay in that mode.

Choose only tools and workflows that run without payment, trials, usage credits or metered APIs. For mixed projects, keep to the documented local operation. If access or pricing is unclear, use a verified free fallback. Check licenses and asset rights separately.

## Choose the workspace

Read the [repository overview](README.md). Work on the studio in this checkout, using the local `SKILL.md` files even if another version is installed. Work on a shot in its own project outside this repository. Leave bundled examples intact.

| Task | First skill for that task | Where changes belong |
|---|---|---|
| Produce or revise a model, environment, image, animation or composite | [staged-production-director](skills/staged-production-director/SKILL.md) | External production project |
| Improve direction, terminology or review | [staged-production-director](skills/staged-production-director/SKILL.md) | Its `references/`, `assets/` and `scripts/` |
| Install, update or scaffold | [studio-setup](skills/studio-setup/SKILL.md) | Installer or [project template](skills/studio-setup/assets/project-instructions.md) |
| Integrate an add-on, library or reusable operation | [studio-toolkit](skills/studio-toolkit/SKILL.md) | Its `catalog/`, `scripts/studio_tools/` and tests |
| Evaluate, prepare or test an upstream project | [studio-projects](skills/studio-projects/SKILL.md) | Its project registry, guide index, probes and examples |
| Connect to an open session | [studio-mcp](skills/studio-mcp/SKILL.md) | Session integration and connection checks |
| Inspect Blender or run Python on a saved file | [blender-core](skills/blender-core/SKILL.md) | Shared runner or project-specific code as appropriate |

## Authoring conventions

Write skills, references, agent instructions, templates, interface metadata, code comments and catalogue entries in professional English. Use official Blender labels and exact Python identifiers. Explain each production term by the decision it informs, the action to take and the evidence to check. Keep identifiers stable. When revising or translating guidance, compare the source and revision by task, prerequisite, example, measurement, failure condition and fallback. Preserve independent examples and the scope of each test. Verify code blocks and links. Keyword counts alone cannot establish that the technical meaning survived. Preserve user-supplied artwork, names, quotations and multilingual search aliases. Reply in the user's preferred language.

## Produce a shot

1. Read the project's instructions, `studio.json` and `briefs/continuity.json`. Inspect a copy of the last accepted scene. For a new workspace run `py -3 skills/studio-setup/scripts/project.py MyShot` and work at the printed path.
2. Record the brief and constraints in `briefs/`. Split `src/` by responsibility. Save working scenes under `scene/` or `shots/`, previews in `previews/`, measurements in `reports/` and verified deliverables in `delivery/`.
3. Search the toolkit and `studio-projects` before writing custom code. Prefer a suitable verified installation. Fetch one missing dependency at a time. Treat upstream instructions as project-specific reference material and preserve this repository’s rules. Test the chosen operation on a copy. Verify the live MCP connection separately. Keep one writer per scene and save a new snapshot before switching to background work.
4. Define one visible or measurable change. When delegation is authorized, send only the current assignment, inputs, constraints and acceptance test. Inspect the result yourself before deciding what comes next. Apply the same review loop when working alone.
5. Compare the preview against the baseline. Play motion at delivery speed. Update the continuity record with accepted work, locks, evidence and the next task. Reopen the deliverable and report paths, checks and limitations.

## Develop the studio

- Run `git rev-parse --show-toplevel` and `git status -sb`. Preserve user changes. Continue in the original repository and branch from current `main` for new work.
- Read the owning skill, scripts and tests. Extract reusable techniques from examples. Keep project assets and scene-specific assumptions in the production workspace. Verify provenance and licenses before importing code.
- For a new skill, add `skills/<name>/SKILL.md` and `agents/openai.yaml`, then update the [manifest](skills/studio-setup/references/distribution.json), routing guide, inventory tests and documentation. Test project templates on a new workspace and on one with custom rules.
- Run `python -B skills/studio-setup/tests/test_bundle.py`, `python -B skills/studio-setup/tests/test_native.py` and `python -B skills/studio-projects/tests/test_projects.py`, then `git diff --check` from the repository root. On Windows use `py -3`. Set `BLENDER_EXE` for Blender checks and add `python -B skills/blender-core/tests/test_tools.py`. Pull requests repeat these checks through the [workflow](.github/workflows/checks.yml). Verify changed operations directly and report skipped checks.
- Review and commit only intended changes. Use separate commits for independent changes. Exclude secrets, personal configuration and generated project data. Keep published tags intact. Match the README and manifest versions, then test the extracted archive before release.
