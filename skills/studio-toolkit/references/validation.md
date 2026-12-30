# Reference run and evidence limits

These archived observations come from Linux x86_64, Blender 5.2.6 LTS, Blender Python 3.13.13 and external Python 3.12.14. Recheck the intended operation on the target machine. See the [searchable catalogue](catalogue.html) and [per-row evidence and library versions](validation.json).

| Group | Entries | Passed | Missing | Skipped |
|---|---:|---:|---:|---:|
| Original Blender background | 104 | 74 | 29 | 1 |
| Original external processes | 14 | 10 | 0 | 4 |
| Windows UI | 11 | 0 | 0 | 11 |
| On hold | 19 | 0 | 0 | 19 |
| **Original inventory** | **148** | **84** | **29** | **35** |
| Additional candidates | 10 | 6 | 0 | 4 |
| Connection references | 13 | 0 | 0 | 13 |

In total, 90 of 158 functional entries passed a specific probe. Live MCP checks are separate. The supplied archive listed 143 PASS, one PARTIAL and four NOT_TESTED. Different environments and test definitions prevent a direct regression comparison. Some probes establish configuration only. For example, the Mantaflow check configured a gas domain without baking a long simulation.

## Selected observations

| Tool or project | Observed | Still unverified |
|---|---|---|
| 201 Rigacar | Armature grew from 5 to 55 bones with wheel controls. | Binding a finished vehicle and baking a full path |
| 202 Building Tools | Floor plan area of 16 square units | A fully detailed building |
| 204 Camera Shakify | Added a layer and observed a camera matrix change across three samples. | Appropriate shake for a specific shot |
| 208 svgpathtools | A semicircle of radius 1 m measured 3.14103 m. | Full SVG import |
| 209 OpenTimelineIO | A 72-frame round trip retained the next cut at frame 49. | Media exchange |
| 210 LeoMoon LightStudio | Created a studio and panel and set material node intensity to 3.5. | Other operations and product lighting quality |
| MifBlender 1.5.8 | Local stdio connection, discovery, scene read, tree creation and readback | Live Windows client setup |
| Orbit | Reopened 1,159 objects, measured 72 frames, checked three parts with `qa_check` and reviewed one camera image. See the [0.72 m warning and its scope](../../staged-production-director/references/metro.md). | Final movie and every object in the scene |
| Street | Generated and saved a 794-object test scene. | Finished realism and traffic simulation |

## Environment limits

The extension store returned HTTP 403 in the reference environment. Separate packages were tested in isolation, including local ZIP installation of Rigacar and Camera Shakify. Background sessions lacked 29 dependencies or could not register them. Molecular Nodes lacked a dedicated probe. External checks skipped PyTorch, Transformers, Diffusers and standalone bpy. Orbit runs without them.

UI planning was checked without an actual Windows run. Motion Tracking and Node Wrangler logic worked in a Linux editor context and remain outside the Windows pass count. PowerShell 7 on Linux exercised link planning, repeated installation, verification, update and removal with an isolated home and MCP setup skipped. The MifBlender server was checked separately in a local session. NTFS junctions and actual Windows client registration remain unverified.

Rebuilding Orbit demonstrated a derived scene without changing source bytes and rejection of an unknown operation. In a separate Linux test with `--no-addon`, Mif registration in a temporary Codex configuration was verified and removed while preserving another entry. These historical tests made no installation on a user's computer.
