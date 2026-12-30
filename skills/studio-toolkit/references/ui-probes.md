# Windows Blender UI checks

Use this route only for catalogue entries marked `ui`. Some operations require an editor, selection or graphics context. Use Python 3.11+, a trusted local Blender installation and an interactive Windows desktop for execution. Run these PowerShell examples from studio-toolkit.

## Preview without opening a window

```powershell
py -3 -B scripts/ui/verify.py --all
py -3 -B scripts/ui/verify.py --tool 86 --tool "Node Wrangler"
```

A dry run reads local extension manifests without importing add-on code. It lists tool names, required evidence and fallbacks. The `planned` status means that a test can be attempted. It writes no report and establishes no operation success. The runner looks for `blender_org` in `BLENDER_USER_EXTENSIONS`, `BLENDER_USER_RESOURCES\extensions` and `%APPDATA%\Blender Foundation\Blender\5.2\extensions`. Supply `--extensions` with the correct `blender_org` folder for another location or Blender version.

## Optional isolated execution

```powershell
$exe = Join-Path $env:ProgramFiles "Blender Foundation\Blender 5.2\blender.exe"
$report = Join-Path $env:TEMP ("studio-ui-" + [guid]::NewGuid().ToString() + ".json")
py -3 -B scripts/ui/verify.py --blender $exe --tool "Motion Tracking" --tool "Node Wrangler" --apply --out $report --strict
(Get-Content -Raw -Encoding UTF8 $report | ConvertFrom-Json).results | Format-Table row,name,status,evidence,reason -Wrap
```

- Repeat `--tool` for individual tests or replace both selections with `--all` for all 11 tools. Give each run a fresh report path. Supply `--blender` or `BLENDER_EXE`.
- Each available test uses a separate window, factory settings, a temporary scene and preferences, and a copy of the relevant add-on. It leaves the user project, MCP session and saved preferences alone. Let each window close on its own.
- The runner requests offline mode and disables automatic execution. Extensions still run with user permissions. Use trusted components only. Linked files are excluded. UVgami stays skipped until its native helper has been reviewed and `--allow-helpers` supplied.
- Each process has a 150-second default timeout, adjustable with `--timeout`. Failures return 2. Strict mode also treats missing and skipped items as unsuccessful. Read each record even when the process exits successfully.

## Interpret the evidence

Require a recent `mode=ui` report with `passed`, relevant `evidence` and matching Blender and extension versions. A UI result applies only to the tested operation and context. Keep the source catalogue unchanged. Retest after upgrades. Read `reason` and `fallback` for missing, skipped or failed entries.

| Tool | Required result |
|---|---|
| Motion Tracking | A local AVI point moving 6 px per frame stays within two pixels per axis for at least 11 consecutive frames. Camera solving is separate. |
| ND | A difference modifier references its cutter and leaves the expected volume. |
| EdgeFlow | Only the selected loop vertices move after one call. |
| Modern Primitive | A gear has evaluated faces and editable Geometry Nodes inputs. |
| Extra Curve Objects | Curve coordinates demonstrate four turns and Object Mode is preserved. |
| Node Arrange | At least three node columns with all three links intact. |
| Node Wrangler | A reroute connects Noise to Ramp while preserving the output path. |
| MeasureIt | The record references the correct two vertices of a two-unit edge. Render visibility requires a separate check. |
| Ucupaint | A Rust layer with NOISE and MULTIPLY exists in the group connected to material color. |
| UVgami Lite | Starting from a mesh without a UV layer, the helper completes with matching loop counts and a positive UV island area. Inspect overlap separately. |
| Mat-Baker | Four stable, decodable maps of equal dimensions cover base color, roughness, metallic and normals. Inspect image content visually. |
