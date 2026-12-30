---
name: studio-toolkit
description: "Find, test and use Blender APIs, libraries, extensions, add-ons and scene recipes before writing custom bpy code. Use for geometry, materials, animation, lighting, vehicles, scattering and reusable automation."
---

# Studio Toolkit

[Searchable catalogue](references/catalogue.html) · [Test evidence and limitations](references/validation.md)

Choose only tools and workflows that run without payment, trials, usage credits or metered APIs. For mixed projects, keep to the documented local operation. If access or pricing is unclear, use a verified free fallback. Check licenses and asset rights separately. Catalogue search and installation require a reviewed `access: no-charge` record. Apply the same rule to tools discovered from a live session.

Start with the intended visible change and the required execution context. Search by name, task or row number. Selected Arabic keywords are also supported. When no entry matches every word, search returns the closest partial matches and says so on stderr. Treat those as leads and read `--details`. Read requirements, acceptance criteria and fallback. Test the smallest suitable operation on a disposable example in the target environment. Consult [operations](references/operations.md) and [installation policy](references/catalogue.md) as needed.

For specialized upstream projects, use [studio-projects](../studio-projects/SKILL.md). Run `py -3 scripts/search.py "fluid" --projects` to search that separate inventory, or `py -3 scripts/search.py P063 --projects --details` for one project. Compare its `toolkit` row when present. Source revisions can differ from installed add-ons.

For Python names or parameters, use [local API lookup](references/api.md). Try `py -3 -B scripts/api.py --search "light source"` and inspect the exact symbol. Confirm compatibility with the actual runtime.

~~~powershell
py -3 scripts/search.py tree
py -3 scripts/search.py 210 --details
py -3 scripts/discover.py --out inventory.json
py -3 scripts/verify.py --out native.json --strict
py -3 scripts/verify.py --tool 210 --out panel.json --strict
py -3 scripts/search.py --report panel.json --passed
~~~

- **Live scene.** Use [studio-mcp](../studio-mcp/SKILL.md) to discover typed operations and inspect enabled add-ons in that session. Run probes separately.
- **Background work.** Inspect the operation and its arguments. Use a recipe or a saved-file script through [blender-core](../blender-core/SKILL.md). Inspect the runner's `--list` before adding a function.
- **Special context.** See [Windows UI probes](references/ui-probes.md) or [external processes](references/external-probes.md). Keep heavy machine learning dependencies outside Blender.
- **Unavailable operation.** Explain the fallback and its limitations. File presence cannot promote a hold, reference or candidate. Verify one concrete operation independently and record its local evidence. Historical reports describe their original environment only.

Keep settings and results in the project created by [studio-setup](../studio-setup/SKILL.md). For new records, document source, compatibility, restrictions, a fallback and a measurable probe. Install only the dependencies needed for the current work.
