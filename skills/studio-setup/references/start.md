# Blender AI Studio 6.1.0 on Windows

Use Codex, Claude Code or both on the same computer as Blender. The local bundle includes 44 skills, a tool catalogue and an editable metro example. Install Blender separately. MifBlender setup and optional downloads require network access.

**Choose permissions first.** MifBlender's default setup allows Python execution inside Blender. Disable **Allow run_python** in add-on preferences to restrict live use to specialized commands. For saved-file work only, add `-SkipMcp` to installation and verification.

## Upgrade an existing installation

Keep the previous folder and extract the new archive to a separate permanent location. Open PowerShell in the new folder containing `skills`. Replace `Both` with `Codex` or `Claude` for a single client. The following updates skill links only.

~~~powershell
.\skills\studio-setup\scripts\Update.ps1 -Agent Both -SkipMcp -DryRun
.\skills\studio-setup\scripts\Update.ps1 -Agent Both -SkipMcp
.\skills\studio-setup\scripts\Verify.ps1 -Agent Both -SkipMcp
~~~

Check for 44 linked skills per selected client and restart those clients. To return to V4, run the same update from the retained V4 folder. Keep the active target folder in place. The installer uses `studio-v4.json` to track managed links without changing projects. Existing project instructions remain intact. Compare them to the [new template](../assets/project-instructions.md) to adopt changes while keeping local rules.

## First installation

1. Extract the entire Blender AI Studio ZIP archive to a permanent local folder such as `C:\Studio`. Open PowerShell in the folder containing `skills`. Run the scripts from the extracted Blender-AI-Studio folder, never from inside the ZIP. Keep that folder in place after linking.
2. Install [Python 3.12](https://www.python.org/downloads/windows/) with the `py` launcher, [Blender 5.2 LTS](https://www.blender.org/download/lts/) and the desired client. For Claude Code, confirm `claude` is available. Run as your regular user. Save work and close Blender before configuring the add-on.
3. Use a local client with access to the same computer. Review the scripts. Change the Blender path if necessary and choose `Codex`, `Claude` or `Both`. The following example includes MCP setup. Inspect the dry run before installing.

~~~powershell
$env:BLENDER_EXE = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$setup = ".\skills\studio-setup\scripts"
& "$setup\Install.ps1" -Agent Codex -DryRun
& "$setup\Install.ps1" -Agent Codex
& "$setup\Verify.ps1" -Agent Codex
py -3 "$setup\project.py" Orbit
~~~

Open the printed project folder in a new agent session. Codex reads `AGENTS.md` and Claude Code reads `CLAUDE.md`. Both direct creative work to `staged-production-director` and identify where to save scenes, code and previews. Open the studio repository itself for system development.

For an existing workspace, pass its absolute path to `project.py`. It creates only missing project files. The legacy `--agent-notes` option is supported. Use `--no-agent-notes` to omit both agent files. The installer accepts `-Blender` for a custom executable. `BLENDER_EXE` applies to the current shell. The installer leaves PATH unchanged.

If PowerShell scripts are restricted, use Python without changing the execution policy.

~~~powershell
py -3 skills/studio-setup/scripts/manage.py Install --agent Both --dry-run
py -3 skills/studio-setup/scripts/manage.py Install --agent Both
py -3 skills/studio-setup/scripts/manage.py Verify --agent Both
~~~

## Paths and permissions

On Windows, the installer uses directory junctions under `%USERPROFILE%\.agents\skills` and `%USERPROFILE%\.claude\skills` according to the selected clients. It respects `CLAUDE_CONFIG_DIR` for skills. Use a local NTFS location that supports junctions. Preserve any conflicting independent skill outside discovery before retrying.

State, the private environment and default projects live under `%LOCALAPPDATA%\BlenderAIStudio`. To customize the root, set `STUDIO_HOME` consistently before the first run and in future sessions. Examples assume the default root.

The installer invokes the upstream MifBlender setup for add-on and client registration. It installs `mifblender-mcp` 1.5.8 and `mcp` 2.4.1 in a private environment. With `uvx` available, upstream may register a pinned `uvx` command that needs network access on first use. The projects folder is additional server workspace. Keep secrets elsewhere. Review setup output and client trust prompts. Choose `-SkipMcp` or `--skip-mcp` to preserve independent MCP settings.

## First test

Restart the client. For a live test, open a disposable Blender scene with MifBlender enabled. From the studio root, run the checks below. In local-only mode skip the first two lines. Create the Orbit workspace first if you used the Python installation commands.

~~~powershell
$bridge = "$env:LOCALAPPDATA\BlenderAIStudio\mif-1.5.8\Scripts\python.exe"
& $bridge skills/studio-mcp/scripts/bridge.py --check
$work = "$env:LOCALAPPDATA\BlenderAIStudio\projects\Orbit"
py -3 skills/studio-toolkit/scripts/verify.py --strict --out "$work\reports\native.json"
py -3 skills/studio-toolkit/scripts/execute.py skills/studio-toolkit/examples/metro.json --out "$work\scene\Orbit.blend" --preview "$work\previews\arrival.png" --frame 72
~~~

Use fresh output paths on subsequent runs. You can also open a copy of `skills/studio-toolkit/examples/Orbit.blend`. The scene contains 72 frames of camera movement and a slowing train. The preview shows frame 72. Try this request in the project folder.

> Use staged-production-director to inspect the current Orbit scene at frame 72. Keep the train shape and lens fixed. Improve only the glass lighting. Search studio-toolkit before writing code and test the lighting operation on a copy. Show two frames at matching exposure, your decision and any remaining differences.

Invoke `$staged-production-director` in Codex or `/staged-production-director` in Claude Code if needed. If discovery fails, inspect the selected client's links, check the target version and restart the session.

## Prepare an upstream project only when needed

Installation links `studio-projects` alongside the other skills. It downloads no project code or GPU packages. Use the [project workflow](../../studio-projects/SKILL.md) for a specific need. The [offline project browser](../../studio-projects/references/projects.html) supports search and filtering. The [evidence table](../../studio-projects/references/evidence.md) distinguishes the reference tests from a local check. The CLI uses the studio's registered Blender or `BLENDER_EXE`.

~~~powershell
$projects = "skills/studio-projects/scripts/projects.py"
py -3 -B $projects find "fluid"
py -3 -B $projects show P063
py -3 -B $projects doctor
py -3 -B $projects docs P063
py -3 -B $projects test P063
~~~

The `docs` command prepares an offline lookup plan. See [Context7 and local documentation](../../studio-projects/references/context7.md) for identity and version checks. The optional connector requires no Studio configuration. Use the source and local guides whenever a lookup is unavailable at no charge.

After reviewing the plan, use `test P063 --apply` to fetch the pinned source if missing and verify a small CPU solve. The test leaves user preferences unchanged. For interactive extensions, close Blender after saving and follow the separate [installation instructions](../../studio-projects/references/windows.md). Test CUDA independently of the CPU and Cycles.

## Update, remove or recover

- Run Update from the new folder using the same client selection. Review `-DryRun` first. Use `-SkipMcp` for skill links only. Roll back by updating from the retained version.
- To unlink skills alone, use `-SkipMcp` during removal. Full removal asks Mif to unregister managed clients and remove the add-on for the final client. The bundle, projects, reports, libraries, Python environment and optional components remain.
- If server setup fails after linking, skills remain available. Inspect Mif output, confirm actual client registration and rerun Install after resolving the cause. Partial untracked registration can require upstream cleanup.
- `Verify.ps1` checks skill paths and requests a Mif configuration check for managed registrations. Test live connectivity with `bridge.py` and individual capabilities with catalogue probes.

~~~powershell
.\skills\studio-setup\scripts\Update.ps1 -Agent Both -DryRun
.\skills\studio-setup\scripts\Update.ps1 -Agent Both -SkipMcp
.\skills\studio-setup\scripts\Uninstall.ps1 -Agent Both -DryRun
~~~

Remove `-DryRun` from the uninstall command only when ready to apply it to the selected clients. Review the [reference test report](../../studio-toolkit/references/validation.md) and [operation guide](../../studio-toolkit/references/operations.md).
