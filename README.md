# Blender AI Studio

**44 skills for directing, building and reviewing Blender projects with Codex or Claude Code.** Describe the result you want, from a product still to a character performance or an architectural walkthrough. The [Production Director](skills/staged-production-director/SKILL.md) starts each creative task, selects specialists and checks the result before commissioning the next change.

[Release v6.1.0](https://github.com/mohammed7779948484-tech/Blender/releases/tag/v6.1.0) · [Windows setup](skills/studio-setup/references/start.md) · [Codex rules](AGENTS.md) · [Claude Code rules](CLAUDE.md) · [Sources and licenses](skills/studio-setup/references/sources.md)

![Green perfume bottle on dark stone with a strip of light crossing the glass](skills/studio-toolkit/examples/Verdant.png)

*Verdant, frame 84. Open the [Blender scene](skills/studio-toolkit/examples/Verdant.blend), inspect the [scene recipe](skills/studio-toolkit/examples/bottle.json) or read [what each review changed](skills/staged-production-director/references/product-shot.md).*

![Orbit train arriving at a station](skills/studio-toolkit/examples/Orbit.png)

*Orbit, frame 72. Open the [Blender scene](skills/studio-toolkit/examples/Orbit.blend) or inspect the [scene recipe](skills/studio-toolkit/examples/metro.json).*

## Which folder should I open?

| Goal | Open | What the agent reads first |
|---|---|---|
| Develop the studio | This repository | [AGENTS.md](AGENTS.md), also imported by [CLAUDE.md](CLAUDE.md), then the owning skill |
| Start a Blender project | The folder printed by `project.py` | [Production rules](skills/studio-setup/assets/project-instructions.md), then `staged-production-director` |
| Resume a project | The existing project folder | Project rules, director instructions, continuity record and last accepted file |

Studio instructions and reference material are written in English. You can brief the agent in your own language. The agent should preserve requested labels and dialogue and reply in the language you prefer.

## Get started on Windows

Install Blender 5.2 LTS, Python 3.11+ with the `py` launcher, and your agent client. Extract the studio to a permanent folder. For an existing installation, read the [upgrade instructions](skills/studio-setup/references/start.md) first.

Open PowerShell in the folder containing `skills/`. These commands configure saved-file work. Choose `Codex`, `Claude` or `Both`, adjust the Blender path and review the dry run before installation.

~~~powershell
$env:BLENDER_EXE = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$setup = ".\skills\studio-setup\scripts"
$client = "Codex"
& "$setup\Install.ps1" -Agent $client -SkipMcp -DryRun
& "$setup\Install.ps1" -Agent $client -SkipMcp
& "$setup\Verify.ps1" -Agent $client -SkipMcp
~~~

Create a project outside the studio, then open the printed path in a fresh client session.

~~~powershell
$work = Join-Path $HOME "BlenderProjects\GlassBottle"
py -3 -B "$setup\project.py" "$work"
~~~

The generator creates `AGENTS.md` and `CLAUDE.md` from one template. Rerunning it fills gaps and preserves existing instructions. To adopt the new rules in an older project, compare its files with the template and merge your customizations. Use `--no-agent-notes` to manage both files yourself. V4 projects can still be resumed.

For a live session, follow [MifBlender setup](skills/studio-mcp/SKILL.md) and the [Windows guide](skills/studio-setup/references/start.md). Python execution can modify an open scene. Test on a disposable file. Verify the live connection separately from skill discovery.

## How direction works

> Create a six-second spot for a green perfume bottle on dark stone. Move a band of light across the glass while keeping the label legible. Deliver the editable scene, video and review previews.

The [Verdant example](skills/staged-production-director/references/product-shot.md) carries this brief through five review decisions.

1. **Art direction** defines the intended image, reference and reading time. Here the label must survive the moving reflection.
2. **The Production Director** chooses a decision from the [12-stage workflow](skills/staged-production-director/references/pipeline.md), consults the [specialist map](skills/staged-production-director/references/routing.md) and verifies an available tool. Small tasks may need one pass.
3. **A specialist** solves one problem at a time. If the reflection obscures the name, adjust the source angle with the shape, camera and exposure locked. Compare the same frames before and after.
4. **Review and delivery** record the decision in `briefs/`, check playback at delivery speed and reopen the output. The director uses the same checks for direct work and authorized delegation.

## Studio map

| Area | Entry point | Contents |
|---|---|---|
| Production direction | [staged-production-director](skills/staged-production-director/SKILL.md) | [Production language](skills/staged-production-director/references/production-language.md), [realism terminology](skills/staged-production-director/references/terms.md) and [continuity](skills/staged-production-director/references/continuity.md) |
| Setup | [studio-setup](skills/studio-setup/SKILL.md) | Windows installation, project templates and [distribution manifest](skills/studio-setup/references/distribution.json) |
| Live control | [studio-mcp](skills/studio-mcp/SKILL.md) | Connection, permissions and verification |
| Tools | [studio-toolkit](skills/studio-toolkit/SKILL.md) | 164 catalogue records and [5,804 searchable API records](skills/studio-toolkit/references/api.md) |
| Upstream projects | [studio-projects](skills/studio-projects/SKILL.md) | [Offline project browser](skills/studio-projects/references/projects.html), [84 project evaluations](skills/studio-projects/references/evidence.md), pinned downloads, scoped guide discovery and local tests |
| 28 implementation skills | [blender-core](skills/blender-core/SKILL.md) and the other `blender-` skills | Python, modeling, shading, rigging, simulation, rendering and export |
| 11 artistic specialists | Includes [cinematography](skills/camera-cinematography/SKILL.md), [lighting](skills/lighting/SKILL.md) and [scene assembly](skills/scene-assembly/SKILL.md) | Visual decisions, shot-specific examples and acceptance checks |

Check [validation scope](skills/studio-toolkit/references/validation.md) before relying on an integration. Try a local lookup from the repository root.

~~~powershell
py -3 -B skills/studio-toolkit/scripts/search.py tree
py -3 -B skills/studio-toolkit/scripts/api.py --search "light source"
py -3 -B skills/studio-toolkit/scripts/api.py --symbol bpy.ops.mesh.primitive_cube_add --parameter size
~~~

## Use a specialized project on demand

Choose only tools and workflows that run without payment, trials, usage credits or metered APIs. For mixed projects, keep to the documented local operation. If access or pricing is unclear, use a verified free fallback. Check licenses and asset rights separately. The CLI lists only reviewed `no-charge` entries. Project and toolkit IDs are stable, with gaps for removed routes. Source archives remain upstream and may include other functionality. The scope of each approved operation is described in the registry.

The director can choose a project for one specific effect. Examples include editable buildings, shader graphs, character motion and liquid simulation. Use the [task map](skills/studio-projects/references/routing.md) to compare approaches. P numbers belong to a separate namespace from toolkit rows. The [Windows guide](skills/studio-projects/references/windows.md) explains release packages, isolated dependency folders, hardware checks and recovery.

~~~powershell
$projects = "skills/studio-projects/scripts/projects.py"
py -3 -B $projects find "building"
py -3 -B $projects show P042
py -3 -B $projects test P042
~~~

After reviewing the plan, `test P042 --apply` checks the cached snapshot or retrieves it and builds a three-storey test in a disposable process. The [worked examples](skills/studio-projects/references/examples.md) take an editable building and a liquid surface through file reopening. Third-party projects are fetched individually. The installer links 44 skills. Project downloads are separate and the default bridge remains MifBlender.

### Check an unfamiliar API

Run `py -3 -B $projects find --context7` to see 13 exact index matches or `py -3 -B $projects docs P001` to inspect one [documentation plan](skills/studio-projects/references/context7.md). Both commands work offline. The optional Context7 connector returned documentation for nodebpy and Genesis World. The other 11 paths are index matches. For an unmatched project such as ST-FLIP, use the pinned source and local probe. The client never needs to enroll in a service to run the Studio.

## Production files

Keep the brief, references and decision log in `briefs/` and `references/`. Organize `src/` by responsibility, such as `props/`, `shading/` and `camera/`. Put source assets in `assets/` and simulations in `cache/`. Save scenes in `scene/` or `shots/`, comparisons in `previews/` and measurements in `reports/`. Separate `renders/` from the verified files in `delivery/`.

## Develop the studio

Use the existing checkout for development. If you have only the downloaded archive, clone the original repository once to retain its history and tags.

~~~powershell
git clone https://github.com/mohammed7779948484-tech/Blender.git
Set-Location Blender
~~~

From the folder containing `README.md` and `skills/`, inspect local changes before starting a branch.

~~~powershell
git status -sb
git fetch origin --tags
git switch -c feature/camera-review origin/main
~~~

- **Edit a skill** in `skills/<name>/`. Put the procedure in `SKILL.md`, extended guidance in `references/`, templates in `assets/` and reusable code in `scripts/`. Edit the [production template](skills/studio-setup/assets/project-instructions.md) to change new project behavior.
- **Add a tool** using the [catalogue policy](skills/studio-toolkit/references/catalogue.md). Record the source, version, context and test in `skills/studio-toolkit/catalog/`. Put shared operations in that skill's `scripts/studio_tools/` and verify their effect on a copy.
- **Add a skill** with its own `SKILL.md` and `agents/openai.yaml`. Update routing, distribution, documentation and tests. Preserve upstream licenses.
- **Validate** the intended changes before merging. Set `BLENDER_EXE` for the optional Blender check. Test a cleanly extracted archive and keep existing release tags intact.

~~~powershell
py -3 -B skills/studio-setup/tests/test_bundle.py
py -3 -B skills/studio-setup/tests/test_native.py
py -3 -B skills/studio-projects/tests/test_projects.py
py -3 -B skills/blender-core/tests/test_tools.py
git diff --check
~~~

The last test needs `BLENDER_EXE`. [GitHub Actions](.github/workflows/checks.yml) runs the same tests on Linux and Windows for every pull request. It also rebuilds Orbit and Verdant in Blender 5.2.6 and 5.3.1 and exercises the installer with MCP setup skipped.

Compare [V4](https://github.com/mohammed7779948484-tech/Blender/tree/v4.0.0) with `git diff --stat v4.0.0 HEAD -- skills`. To inspect it separately, use `git worktree add --detach ../Studio-V4 v4.0.0` with an unused path.
