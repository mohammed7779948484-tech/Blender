# API sources and runtime contracts

## Versioned local index

Use the runtime and provenance returned for each match. The 11 [index hashes](../data/provenance.json) cover 5,804 records. Counts describe the indexed subset and include properties, methods, nodes and operator metadata. Results do not install or execute software.

- The 5.2.6 LTS Linux background export includes 4,960 operators and selected type members and 264 Geometry Nodes with default sockets. Compared with the older core export, `bpy.ops.anim.update_animated_transform_constraints` was absent from the new enumeration. Verify on your build before relying on its presence. Default sockets can change when a node mode changes.
- The nine bundled .pyi files from fake-bpy-module-5.2 wheel 20260730 yield 247 BMesh and 144 mathutils entries. The separate Blender types stub yields 19 selected bpy.data declarations. The full types stub is not bundled. The upstream generator checkout was recorded as eea267aaca080e05114e2b8158ae9831db274c52. See [MIT license](fake-bpy-module-LICENSE.txt).
- Six archived registration snapshots from the supplied Blender 5.2.2 project cover 170 operators. Extra Objects, Extra Curves, BoltFactory, Bool Tool, CAD Sketcher and MeasureIt correspond to toolkit rows 131, 132, 137, 58, 55 and 138. The old probes include failures and a cancelled operation. Check the active extension version, poll, return code and actual scene changes. A factory background worker will not inherit enabled extensions from an open UI.
- The original foundation credits the archify project for contract ideas. Source locations below are retained from that archive.

## Maintenance

Run from this skill directory. Generate candidate files outside the distribution and inspect differences before updating the manifest, reference counts and tests. The optional RNA inspector enables an add-on when passed its module ID. Use only reviewed code in an isolated profile.

~~~powershell
py -3 -B scripts/extract_stub_api.py --check
# With fake-bpy-module-5.2==20260730 installed in the maintenance environment
py -3 -B scripts/extract_bpy_data.py --check
& $env:BLENDER_EXE -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/extract_core_runtime.py -- --output "$env:TEMP/core.json"
& $env:BLENDER_EXE -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/export_geometry_nodes.py -- --output "$env:TEMP/nodes.json"
~~~

## Source locations

- Blender 5.2 API: https://docs.blender.org/api/5.2/
- Official Blender release archives: https://download.blender.org/release/Blender5.2/
- Fake Blender Python API project and MIT license: https://github.com/nutti/fake-bpy-module
- Fake Blender Python API 5.2 package: https://pypi.org/project/fake-bpy-module-5.2/
- Extra Objects source: https://projects.blender.org/blender/blender-addons/src/branch/main/add_mesh_extra_objects
- BoltFactory extension: https://extensions.blender.org/add-ons/boltfactory/
- Skill layout inspiration: https://github.com/tt-a1i/archify (MIT), inspected at revision `9e35d2b0b39b155553ba9fcfe0b4f2a5198dd993`. The earlier project cites its contracts, compact CLI output and receipts.

## Safe execution boundary

Use Blender's binary for `bpy`, `bmesh`, and `mathutils`; they are not importable in ordinary system Python. Use regular Python only for JSON search and stub extraction. Prefer direct datablock creation and BMesh geometry in scripts. `bpy.ops` registration does not prove headless poll or successful execution; check both before use. For architectural constraints, geometry checks are separate from structural engineering verification.
