# Choose by task and evidence

[Project records and observations](evidence.md) · [Local setup](windows.md) · [Examples](examples.md)

Start with the director's current decision. A duplicate capability is useful when versions, licensing or portability differ. Check the smallest effective route first.

| Need | First candidates | Decision and check |
|---|---|---|
| Build a node graph | P001, P003, P010 | P001 offers a typed API and Python export. P003 generates a decorator API. P010 helps inspect sockets. Evaluate the mesh or shader. A graph can link successfully yet generate the wrong shape. |
| Move mesh attributes | P002 | Write a known column and check it on the Blender data block. For an existing Sverchok file test P011 before translating its graph. |
| Deliver a reusable graph | P007, P008, P009 | Choose independent Python, deterministic JSON for review, or node interchange. Test the round trip, default values and output type. Keep remote sync and credentials disabled for a local graph. |
| Build a real place | P046, P012, P024, P041 | Use a permitted OSM file for measured footprints, a scene specification for a designed block, or calibrated imagery for a match. Compare one known height, two projected edges and the camera horizon. |
| Generate architecture | P042, P039 | P042 supplies floor plans and construction operations. P039 includes editable science-fiction buildings. Check floor spacing, ground contact and the silhouette at the delivery distance. |
| Populate an environment | P043, P052, P038, P072 | Choose a compiled tree generator, stylized vegetation, procedural foliage or stylized rock. Validate scale, seed, canopy gaps and memory before instancing. |
| Mechanical details | P045, P053, P048, P076 | Verify booleans and polygon counts in Blender. For fit or physical joints, use a separate CAD or USD environment and carry the units into the scene. |
| Materials and illustration | P031, P033, P030, P032 | Test an existing procedural group or an outline first. Isolate paint evaluation. Validate generated DSL before any model call. Compare highlights under neutral and shot lighting. |
| Camera and studio rendering | P014, P024, P025, P026 | Select a lighting rig, perspective solve, render passes or framing helpers. Check projected bounds, exposure and a measured depth. |
| Datasets | P027, P028, P037 | Prove coordinate conventions or projection on a known fixture. Require a real labelled sample before committing to a dataset run. |
| Movement and previs | P054, P057, P060, P061 | Test an idle clip, an action constraint, an audio-driven control or a camera cut. Compare actual frame numbers and orientation after export. |
| Simulate liquid | P063, P062, P064 | Start with the small ST-FLIP solve. Choose the separate compiled engine for a compatible pipeline. Reconstruct synchronized points with splashsurf. Inspect volume, contacts and temporal continuity. Native Mantaflow remains available. |
| Secondary motion and grains | P077, P078, P066, P068 | Verify scene switches, rest pose, links and energy over time. Distinguish linked grains from continuum material simulation. Bake a short segment before final playback. |
| Physics and handoff | P074, P075, P079, P081 | Pick collision metadata, convex hulls, a separate robotics simulator or web fracture. Check units, bounds and actual target-engine behavior. Resolve conflicting terms before reuse. |
| Repeatability and review | P015–P020, P085, P086, P089 | Choose one focused check, deterministic rebuild, wireframe analysis or before/after diff. Require a measured change and preserve user work. |
| Session features | P082–P084, P088–P090 | Inspect a local handler or guide in isolation. Keep MifBlender as the studio bridge. Starting a server, enabling a second writer or sending data requires separate justification and authorization. |
| Reference and discovery | P021, P022, P067, P080, P087, P091 | Consult the relevant technique, test or resource index. Confirm each linked resource separately, including terms, availability and Blender version. |

## Read upstream guides selectively

Run `guides P014 blender` or `guides P086 wireframe`. The index covers paths named `SKILL.md`, `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` or `copilot-instructions.md`, case-insensitively. Some repositories also contain non-Blender material, translations and contributor instructions. The index records discovery, not adoption. Inspect the specific file at its indexed URL or under the verified `source` directory. For unfamiliar add-ons, read the manifest, registration path, operators and cleanup behavior before activation.

A useful handoff identifies the effect, the project and revision, the exact callable, input units, output path and acceptance test. For a seeded generator, save the seed and compare at least two variants from the same camera. For a simulation, record the backend, frame step and cache location. For an external service, establish that a local technique cannot meet the brief and confirm authorization before transmitting anything.
