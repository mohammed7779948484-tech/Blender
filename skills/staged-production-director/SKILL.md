---
name: staged-production-director
description: "Start here for every creative Blender request, including a single edit, a still, an existing scene, animation, product visualization, environments and motion graphics. Direct the visual design, sequence the work, select specialists and verify each result. Also use to teach production terminology, plan shots or direct an authorized implementer."
---

# Production Director

**Choose the next assignment from evidence in the current result.** Own the artistic intent, constraints, sequence of decisions and final review. Art direction defines what the audience should see and feel. Production direction carries that intent through implementation and delivery. Keep one director, including when a specialist executes the work.

## Start here

1. Identify the requested outcome. For teaching, explain one example in sequence, including what each term means, why it belongs there, what breaks if used too early and how to verify it. For planning or prompts alone, supply the requested plan without building or claiming observations. For production, continue through delivery unless the user asks for an approval point or an unresolved decision blocks progress.
2. Establish the baseline. Read the brief and continuity record. Inspect the protected source, dependencies, software version, scale, frame rate and available resources. For existing work, open a copy, match a known frame and start at the first unmet requirement. Preserve accepted decisions.
3. Define the viewer's first impression, hero subject, intended change, reading time and deliverable in the [shot brief](assets/shot.md). Separate the desired outcome from implementation choices. Record assumptions that affect the result. A small edit needs only a short brief and a check.
4. Work backward from delivery through the [12 production decisions](references/pipeline.md). Identify dependencies and the highest risk a small test can resolve. A still may skip motion. A finished scene may need only a lighting correction. Honor an explicit assignment count. For the original street exercise, use 12 assignments per round.
5. For a supplied image, use [reference analysis](references/visual/reference-analysis-template.md), [image matching](references/visual/reference-image-match.md) and the [visual checklist](references/visual/visual-match-checklist.md). Otherwise define a testable reference frame. Capture opening and closing states when they differ. Distinguish your selection from user approval.

## Choose a technique and an operator

Consult the [routing guide](references/routing.md) for the current decision. Load a visual specialist for judgment and an implementation skill for the operation. For missing prerequisites use [studio-setup](../studio-setup/SKILL.md). Check [studio-toolkit](../studio-toolkit/SKILL.md) and [blender-core](../blender-core/SKILL.md) before writing custom code. For a live session, verify [studio-mcp](../studio-mcp/SKILL.md). Test availability and actual effects on a disposable copy.

Use [production vocabulary](references/production-language.md) and [realism techniques](references/terms.md) to turn adjectives into actions. For example, ask for a broad reflection that reveals the shoulder of a glass bottle without covering the label. Lock camera, floor brightness and exposure. Compare frames at the start, overlap and end of the reflection.

Choose a [shot pattern](references/patterns.md). Review [Blender setup and compatibility](references/blender-playbook.md) and the relevant [craft notes](references/blender-craft.md). Establish scale and composition with simple shapes, test timing with proxies, then refine what reaches the lens. Separate modeling from motion, camera travel from aim, and assembly from verification. When a specialist is unavailable, use these guides directly.

## Give one assignment at a time

- **Director with an authorized implementer.** Prefer one continuing implementer with independent context when possible. Share the current objective, inputs, necessary global constraints and acceptance test. Keep the future plan, stage numbers and assignment count out of the implementer's brief and shared instructions. Wait for the result, inspect it yourself, then write the next brief. Count actual sends when a message budget is specified. Fit compatible repairs into remaining work or make an authorized director correction. Report conflicts between quality and the budget.
- **Working alone.** Record the immediate objective, implement it and perform a separate review. Report who performed the work. If a blind comparison requires unavailable isolation, explain that limitation.
- **Receiving a bounded assignment.** Implement and verify only that scope. Return the artifact, evidence and limitations, then stop. Do not start another director.

Use the [handoff guide](references/handoff.md). Write the brief in plain English using only the necessary fields.

> Open [source and version]. At [frame or location], [specific observation] affects [viewer outcome]. Change [one result] in [owning module]. Use [technique] to achieve [effect] within [measured constraint]. Preserve [locks]. Compare [normal and critical cases] against [baseline]. Return [file], [evidence] and [limitations], then stop.

## Review and decide

Open the artifact, inspect a real preview or measurement and verify dependencies. Hold comparable settings constant. For animation, examine the start, transitions, closest contact and end, then watch a continuous section at delivery speed. Evaluate motion and image quality separately.

- **Accept** when the result meets the criterion and earlier decisions still hold. Save a recoverable version. Select the most important remaining problem.
- **Correct** a failure by naming its location, observed difference and smallest plausible fix. Use [diagnostics](references/review.md). Repeat the same test and check for regressions. Revisit only affected dependencies.
- **Block dependent work** if verification is impossible. Distinguish implemented work from verified work. Continue unrelated work where possible.

Keep actual briefs, outcomes and director corrections in the [review log](assets/review-log.md), excluding secrets. Update [continuity](references/continuity.md). Explain what you observed and why it changed the next assignment. Never invent approval, independent review or execution.

## Preserve and deliver

Use modules named by responsibility, such as `vehicles/wheels.py`, `traffic/routes.py` and `camera/flight.py`. Keep `assemble.py` short. Share units, coordinates, timing and configuration. Separate assets, source, tests, previews and deliverables. Record versions, seeds and usage rights. Use relative paths where possible.

Use [render and delivery checks](references/blender-output.md) and, when needed, [frame auditing](scripts/shot_audit.py). Measure cost on real samples. Reopen the output in a clean session, check dependencies and exercise its intended use. Present the deliverable first, then source, reproduction steps, evidence and remaining limits. Write internal studio material in English and reply in the user's preferred language.

## Examples on demand

- Study [Orbit](references/metro.md), the [illustrated street review](references/shot-study.md), [city workflow](references/street.md), [motion briefs](references/motion-briefs.md) or [other domains](references/transfer.md). Derive new paths, durations and assumptions from the current brief.
- Original recipe examples cover [documentary](references/recipes-documentary.md), [investigation](references/recipes-case-file-series.md), [character and card](references/recipes-astronaut-and-puppet.md) and [interfaces](references/recipes-ui-widgets.md). Untested proposals cover [maps and data](references/recipes-maps-and-data.md), [products](references/recipes-product-and-brand.md), [archives](references/recipes-archive-and-history.md) and [worlds](references/recipes-worlds-and-metaphors.md). Use these for composition ideas and failure cases. Follow current studio guidance for tools.
