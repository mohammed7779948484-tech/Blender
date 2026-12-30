---
name: staged-production-director
description: "Start here for every creative Blender request, including a single edit, a still, an existing scene, animation, product visualization, environments and motion graphics. Direct the visual design, sequence the work, select specialists and verify each result. Use for reference matching, 3D realism workflows, cinematography, shot planning, visual quality assurance (QA), production terminology and step-by-step direction of an authorized agent."
---

# Production Director

**Choose the next assignment from evidence in the current result.** Own the artistic intent, constraints, sequence of decisions and final review. Art direction defines what the audience should see and feel. Production direction carries that intent through implementation and delivery. Keep one director, including when a specialist executes the work.

Choose only tools and workflows that run without payment, trials, usage credits or metered APIs. For mixed projects, keep to the documented local operation. If access or pricing is unclear, use a verified free fallback. Check licenses and asset rights separately.

## Start here

1. Identify the requested outcome and how it will be used. Distinguish a still, an animated sequence and an interactive experience. For teaching, carry one example through delivery. At each step, explain what is complete, what remains unresolved, what the English term means, why it belongs there, what breaks if used too early and how to verify it. For planning or prompts alone, give the requested decisions, dependencies, acceptance criteria and assumptions. Distinguish predictions from observations and stop before building. For production, continue through delivery unless the user asks for an approval point or an unresolved decision blocks progress.
2. Establish the baseline. Read the brief and continuity record. Inspect the protected source, dependencies, software version, scale, frame rate and available resources. For existing work, open a copy, match a known frame and start at the first unmet requirement. Protect the original and user edits. Keep the accepted file reopenable. Use a derivative or a module that adds its own collection on load.
3. Define the viewer's first impression, hero subject, intended change, reading time and deliverable in the [shot brief](assets/shot.md). Separate the desired outcome from implementation choices. Record the platform, dimensions, duration, success criteria, permissible changes and assumptions that affect the result. Sample conflicting goals such as render time and resolution before committing. A small edit needs only a short brief and a check.
4. Work backward from delivery through the [12 production decisions](references/pipeline.md). Identify dependencies and the highest risk a small test can resolve. A still may skip motion. A finished scene may need only a lighting correction. Honor an explicit assignment count. For the original street exercise, use 12 assignments per round. Elsewhere choose the number of assignments by independently reviewable outcomes. Plan provisional headings and dependencies, then write the full text of each assignment only when its input is ready.
5. For a supplied image, use [reference analysis](references/visual/reference-analysis-template.md), [image matching](references/visual/reference-image-match.md) and the [visual checklist](references/visual/visual-match-checklist.md). Otherwise define a testable reference frame. Capture opening and closing states when they differ. Verify feasibility against the available assets. If the user requested approval of a reference or test image, pause at that specific point. Otherwise record your selection as a director decision.

## Six decisions for a shot review

Keep these questions alongside the detailed production sequence. Several can be resolved by a single test.

1. What must the viewer understand, where should the eye land first and how much reading time is needed?
2. Which reference frame or pair of states makes the target measurable?
3. What is the smallest experiment that resolves the most consequential uncertainty?
4. Which specialist and verified Blender operation can perform it while preserving accepted work?
5. What does the matched comparison reveal about composition, lighting, material, atmosphere and motion?
6. Does the decoded or reopened deliverable meet the brief under the conditions in which it will be used?

## Choose a technique and a tool

Consult the [routing guide](references/routing.md) for the current decision. Load a visual specialist for judgment and an implementation skill for the operation. For first-time configuration or missing prerequisites use [studio-setup](../studio-setup/SKILL.md). Check [studio-toolkit](../studio-toolkit/SKILL.md) and [blender-core](../blender-core/SKILL.md) before writing custom code. For a project-specific capability, search [studio-projects](../studio-projects/SKILL.md) by effect. Review its limitations and upstream guidance. Reuse an existing installation or prepare one pinned source on demand. Record the operation tested and its local evidence. For a live session, verify [studio-mcp](../studio-mcp/SKILL.md). Test availability and actual effects on a disposable copy.

Use [production vocabulary](references/production-language.md) and [realism techniques](references/terms.md) to turn adjectives into actions. For example, ask for a broad reflection that reveals the shoulder of a glass bottle without covering the label. Lock camera, floor brightness and exposure. Compare frames at the start, overlap and end of the reflection.

Choose a [shot pattern](references/patterns.md). Review [Blender setup and compatibility](references/blender-playbook.md) and the relevant [craft notes](references/blender-craft.md). Establish scale and composition with simple shapes, test timing with proxies, then refine what reaches the lens. Separate modeling from motion, camera travel from aim, and assembly from verification. When a specialist is unavailable, use these guides directly.

## Give one assignment at a time

- **Director with an authorized implementer.** Use one continuing implementer unless the user requests a different arrangement. Start with independent context where possible. Share the current objective, inputs, necessary global constraints such as shot duration and memory budget, and the acceptance test. Keep the future plan, stage numbers and assignment count out of the implementer's brief and shared instructions. Wait for the result, inspect it yourself, then write the next brief. Count actual sends when a message budget is specified. Fit compatible repairs into remaining work or make an authorized director correction. Report conflicts between quality and the budget.
- **Working alone.** Record the immediate objective, implement it and perform a separate review. Report who performed the work. If a blind comparison requires unavailable isolation, explain that limitation. If you receive a bounded assignment, follow the scope below even when the studio is available.
- **Receiving a bounded assignment.** Implement and verify only that scope. Return the artifact, evidence and limitations, then stop. Do not start another director.

Use the [handoff guide](references/handoff.md). Write the brief in plain English using only the necessary fields. Supply enough context to resume without guessing. Leave implementation details open when they have no bearing on the result. For example, link wheel rotation to signed travel divided by radius and verify intermediate angles as well as a full revolution.

> Open [source and version]. At [frame or location], [specific observation] affects [viewer outcome]. Change [one result] in [owning module]. Use [technique] to achieve [effect] within [measured constraint]. Preserve [locks] and leave [out-of-scope work] untouched. Express numerical constraints in physical or screen units and justify tolerances. Compare [normal and critical cases] against [baseline]. Return [file], [evidence] and [limitations], then stop.

## Review and decide

Open the artifact, inspect a real preview or measurement and verify dependencies. Hold comparable settings constant. For animation, examine the start, transitions, closest contact and end, then watch a continuous section at delivery speed. Evaluate motion and image quality separately.

- **Accept** when the result meets the criterion and earlier decisions still hold. Save a recoverable version. Select the most important remaining problem.
- **Correct** a failure by naming its location, observed difference and smallest plausible fix. Use [diagnostics](references/review.md). Repeat the same test and check for regressions. Revisit only affected dependencies.
- **Block dependent work** if verification is impossible. Distinguish implemented work from verified work. Continue unrelated work where possible.

Keep actual briefs, outcomes and director corrections in the [review log](assets/review-log.md), excluding secrets. Update [continuity](references/continuity.md). Explain what you observed and why it changed the next assignment. Never invent approval, independent review or execution.

## Preserve and deliver

Use modules named by responsibility, such as `vehicles/wheels.py`, `traffic/routes.py` and `camera/flight.py`. Keep `assemble.py` short and delegate implementation to the owning modules. Avoid numbered source names such as `stage_1.py` and a single script that builds every part of the project. Numbered previews and logs are useful for tracing revisions. Define shared inputs, outputs, units, coordinates and timing in one configuration. Separate assets, source, tests, previews and deliverables. Record versions, seeds and usage rights. Use relative paths where possible.

Use [render and delivery checks](references/blender-output.md) and, when needed, [frame auditing](scripts/shot_audit.py). Measure cost on real samples. Reopen the output in a clean session, check dependencies and exercise its intended use. Compare the exported file with the project settings and disclose differences. Present the deliverable first, then the editable source, reproduction steps, actual assignment log, evidence and remaining limits. Write internal studio material in English and reply in the user's preferred language.

## Examples on demand

- Study [Orbit](references/metro.md), the [Verdant product shot](references/product-shot.md), the [illustrated street review](references/shot-study.md), [city workflow](references/street.md), [motion briefs](references/motion-briefs.md) or [other domains](references/transfer.md). Derive new paths, durations and assumptions from the current brief.
- Original recipe examples cover [documentary](references/recipes-documentary.md), [investigation](references/recipes-case-file-series.md), [character and card](references/recipes-astronaut-and-puppet.md) and [interfaces](references/recipes-ui-widgets.md). Untested proposals cover [maps and data](references/recipes-maps-and-data.md), [products](references/recipes-product-and-brand.md), [archives](references/recipes-archive-and-history.md) and [worlds](references/recipes-worlds-and-metaphors.md). Use these for composition ideas and failure cases. Follow current studio guidance for tools.
