---
name: studio-mcp
description: "Connect Codex or Claude Code to an open Blender session through MifBlender. Discover typed commands, check authentication and session identity, and coordinate live edits and saved-file handoff."
---

# Live Blender sessions

Use this route for an open scene or unsaved work. For repeatable background processing use [blender-core](../blender-core/SKILL.md) on a saved copy. Review [setup](../studio-setup/SKILL.md) and the [session guide](references/session.md).

Use only local, no-charge Blender operations. Tool discovery does not authorize an external provider. The default integration can execute Python in Blender. Respect the user's **Allow run_python** preference. When disabled, restrict the session to available typed operations.

1. Select the intended session explicitly. Verify port, file, scene, frame and affected objects. Keep credentials private. Assign only one writer through verification.
2. In lean mode call `mif_call` with `{"tool":"bl_status","args":{}}`, then inspect `bl_scene_stats` and `bl_file_info`. Use `bl_list_addons` to check this session's extensions. Background processes may load different preferences.
3. Search `find_tools` with a request such as `{"keyword":"bl_build_tree","limit":1}`. Verify argument names in the connected version. Prefer a typed operation through `mif_call`. Save a working copy before modifying data. Inspect code obtained from a file or link before running it.
4. For a missing operation, review the [toolkit adapters](../studio-toolkit/references/operations.md). Use scoped, reviewed Python only when authorized and enabled. Keep factory-startup probes outside the live session.
5. Read back the intended change and compare a camera preview to the baseline. If a write loses its connection, inspect state before retrying. Save unsaved work to a separate file before switching to background processing.

The optional diagnostic bridge runs with the isolated interpreter. It can check the server before the client starts. An existing MCP client can call the tools directly.
