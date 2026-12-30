# MifBlender session guide

This distribution targets [MifBlender](https://github.com/mifsopo1/MifBlender) 1.5.8 with SDK 2.4.1. Lean mode exposes `find_tools`, `mif_call` and `run_python` and discovers other operations on demand. Query the MCP server for tool names and arguments after each upgrade. The advertised tool count varies by version and installed package. Look up a tree generator or a camera occlusion test when needed instead of loading the entire tool inventory. [mcp-for-blender](https://github.com/ahujasid/mcp-for-blender) is a separate integration with its own protocol and commands. Avoid competing writers on the same scene.

## Isolated connection check

Run from the studio-mcp folder after setup with a disposable scene. The default loopback port for this version is 8792. Set `MIF_BLENDER_PORT` for a different session and match `bl_file_info` before editing. Keep the token in the add-on's official local storage. Exclude it from briefs, logs and client examples. Keep the port local.

~~~powershell
$python = "$env:LOCALAPPDATA\BlenderAIStudio\mif-1.5.8\Scripts\python.exe"
& $python scripts/bridge.py --check
& $python scripts/bridge.py --find bl_build_tree
& $python scripts/bridge.py --call bl_file_info
& $python scripts/bridge.py --call bl_list_addons
~~~

The following `mif_call` payload creates scene data. Verify the schema before using it on a test copy.

~~~json
{"tool":"bl_build_tree","args":{"name":"StudioTree","seed":3,"height":3,"levels":1,"leaf_count":20}}
~~~

Inspect the returned name, `readBack.vertices` and leaf face count, then query `bl_scene_stats` again. A tree can generate more than one object. The reference run went from 3 to 5 objects with 2,941 vertices and 120 leaf faces.

## Writes and recovery

`bridge.py` accepts a JSON file via `--args-json` or inline JSON via `--args`. Mutating calls require `--write`. The bridge holds a cooperative per-port lock during the request and follow-up measurement. Only other bridge instances observe it. Coordinate native client writes separately. After a crash, confirm the PID in `session-PORT.lock` is no longer running before clearing a stale lock. Respect active locks.

For a failed connection, check Blender, the enabled add-on version and the open file. Run `Verify.ps1` and read the Mif result. Restart the client and inspect tool discovery. Respect application permissions. If a live connection remains unavailable, use `execute.py` or `run_in_blender.py` on a saved copy where appropriate and report the difference.
