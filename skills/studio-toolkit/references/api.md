# Offline Blender API lookup

Start with the available operations. When you need the exact Python identifier, parameter units or node inputs, run these commands from studio-toolkit. Lookup works without a project, network connection or running Blender instance.

~~~powershell
py -3 -B scripts/api.py --search "light source"
py -3 -B scripts/api.py --search "instance objects on points" --source geometry_nodes
py -3 -B scripts/api.py --symbol bpy.ops.mesh.primitive_cube_add --parameter size
py -3 -B scripts/api.py --symbol bmesh.ops.bevel
py -3 -B scripts/api.py --search "wall opening"
py -3 -B scripts/api.py --symbol object.boolean_auto_difference
py -3 -B scripts/search.py 58 --details
py -3 -B scripts/api.py --check
~~~

Search supports English and selected Arabic aliases. For ambiguous results use a precise English name or `--symbol` to inspect operator properties, methods or node definitions. Use `--parameter` when parameters are indexed individually. Sockets can vary with node mode. If a record includes `toolkit_row`, check the corresponding extension and prove the operation on a disposable local scene.

## Provenance

`--check` verifies fingerprints and record counts across 11 indexes. The [provenance file](api/provenance.json) records versions and hashes. The 5,804 records describe properties, methods, nodes and signatures. Many describe parts of a single operation.

- Blender 5.2.6 LTS on Linux supplied 4,960 core symbols and 264 nodes in their default configurations. Check runtime compatibility.
- The [fake-bpy-module-5.2](https://pypi.org/project/fake-bpy-module-5.2/) release 20260730 supplied 410 selected BMesh, mathutils and bpy.data definitions under its [MIT license](api/fake-bpy-module-LICENSE.txt).
- An earlier user-supplied Blender 5.2.2 scan supplied 170 operators across six add-ons. Local status remains unknown until verified. Some historical runs failed or were canceled. A listed symbol alone cannot prove availability.
