---
name: studio-setup
description: "Install, update, verify or remove Blender AI Studio skills on Windows. Set up Codex and Claude Code discovery, repair managed links and create resumable Blender production workspaces."
---

# Studio setup

Read the [Windows guide](references/start.md) or its [offline HTML version](references/start.html). Run the commands below from this skill's permanent folder. Use Python 3.11+ (prefer 3.12) and Blender 5.2 LTS. The launcher can select 5.3. Recheck all required tools after a version change.

1. Identify installed clients. Choose Codex, Claude or Both as requested. Leave other clients' settings intact. Arrange for Blender to be closed before add-on setup. Preserve unsaved work.
2. Preview the changes, then link the skills. A conflicting independent directory stops linking. Preserve it outside skill discovery before resolving the conflict. If MCP setup fails, inspect the Mif output and repair registration or use saved-file mode.
3. Verify links, restart the client and test [studio-mcp](../studio-mcp/SKILL.md) separately on an empty scene if enabled. Confirm local operations with [studio-toolkit](../studio-toolkit/SKILL.md).
4. Create a workspace outside the skill tree. Start creative work with the [Production Director](../staged-production-director/SKILL.md). Resume from continuity and the last accepted version.

~~~powershell
.\scripts\Install.ps1 -Agent Both -DryRun
.\scripts\Install.ps1 -Agent Both
.\scripts\Verify.ps1 -Agent Both
py -3 scripts/project.py Orbit
~~~

Open the path printed by `project.py`. It creates missing `AGENTS.md` and `CLAUDE.md` files from the [production template](assets/project-instructions.md) and preserves existing instructions. Use `--no-agent-notes` to skip them. Respect established project layouts. A standalone file edit can proceed without scaffolding.

The installer links each selected user's skills to this checkout. To remove managed links alone, use `Uninstall.ps1` with `-SkipMcp`. Review [upgrade and removal](references/start.md) before changing server registration, and [sources](references/sources.md) before refreshing specialists.
