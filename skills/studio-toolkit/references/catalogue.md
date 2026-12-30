# Selecting and verifying a capability

The original 148 entries cover Blender operations, libraries, add-ons and external processes. Ten additional candidates and 13 connection references bring the total to 171. Search by name or original row number. Gaps in row numbers are intentional. The numbers identify records and convey no priority. Tool totals in connection descriptions are historical source claims. Discover the tools actually registered in the current session.

| Route | Count | How to use it |
|---|---:|---|
| background | 104 | Test in a separate Blender process with the current version and libraries. |
| ui | 11 | A scripted operation may require an editor or window. See [UI probes](ui-probes.md). |
| external | 14 | Use host Python or a standalone program. See [external probes](external-probes.md). |
| hold | 19 | Informational only. Restrictions or missing evidence preclude automatic installation. |
| reference | 13 | Compare connection options separately from the original inventory. |
| candidate | 10 | Verify newly identified extensions and libraries independently. |

Read `call` as a pattern that may need additional context and arguments. Review `requires`, `check` and `fallback`. Never execute catalogue text blindly. Historical `recorded_status` and `evidence` may demonstrate registration alone. A successful panel creation test cannot establish HDRI export support or compatibility with a later build.

## From search to execution

Run from the studio-toolkit folder. Preview installation first. Review source, license and Blender compatibility before applying. Close Blender for installation. The apply step may change local add-on preferences. Enable the component where needed and verify its effect separately.

~~~powershell
py -3 scripts/search.py "LeoMoon" --details
py -3 scripts/install.py 210
py -3 scripts/install.py 210 --apply
py -3 scripts/verify.py --tool 210 --strict --out light.json
py -3 scripts/search.py --report light.json --passed --details
~~~

- Rows 201, 202, 204 and 210 use pinned GitHub archives. The installer verifies SHA-256 for downloaded and supplied ZIPs. Rigacar and Building Tools use legacy user add-on locations and preserve existing directories. Extensions use `user_default`.
- When extensions.blender.org is reachable, the installer synchronizes and uses the official identifier. The store can choose a compatible version different from the archive. For a trusted local ZIP, match `blender_manifest.toml` and compare the checksum to an independent trusted source first.

~~~powershell
py -3 scripts/install.py 63 --zip D:\Downloads\archimesh.zip --sha256 $trustedHash --apply
~~~

- PyPI support requires `uv` and a wheel compatible with Blender's Python. The installer locates the interpreter, respects bundled NumPy and resolves dependencies into a Blender/Python-specific library. Allow space for two copies during replacement. A failed new-package check restores the previous library. Recheck earlier packages after a change. Avoid concurrent installers on the same path. Use `STUDIO_LIBS` only with an empty or installer-owned location.
- Use a separate project environment for heavy external libraries. Pass its interpreter to `scripts/external/verify.py`. The probe installs nothing. The core Orbit recipe needs no add-on.
- For a full inventory, run `py -3 scripts/discover.py --out inventory.json` followed by `py -3 scripts/verify.py --all --jobs 2 --timeout 200 --out fresh.json`. Background tests use separate factory-startup processes. Some require graphics support. Collect UI and external reports separately. Recheck after upgrades.
- `passed` means the specific effect was observed. `missing` indicates an unavailable dependency. `skipped` requires reading the reason, such as a different execution route or absent probe. `failed` means an error, timeout or unmet condition. Use `--strict` for required tools. Avoid strict full runs when exclusions are expected.

## Searchable reports

Open the [reference catalogue](catalogue.html) locally. Build a device report using results from the same environment. For duplicate rows, the last input wins, so supply background results first. Omit unavailable reports and remove private data before sharing.

~~~powershell
py -3 scripts/report.py --report fresh.json --report external.json --report ui.json --out my-catalogue.html
~~~
