# Archived example — Varenne

Historical instructions for reference only. Do not run these as a batch. The paths describe the original experiment.

## Audit the saved city

Open the existing /workspace/Street/Varenne.blend read-only as the base for a cinematic production. No rebuilding, no edits to the original or build.py. Work in /workspace/Street/cinema. Establish a modular Blender Python package using meaningful domain filenames, small orchestration entry point, no numbered modules. Implement only the environment intake and spatial audit. Inventory relevant collections, road surfaces, true drivable limits, existing car geometry, obstacles, roofs, and viewpoint risks for aerial travel down the street. Export a lightweight top-down SVG map of the junction and a concise JSON audit from existing scene data. Verify and report key coordinates, no other tasks or renders yet.

## Street and surface continuity

In the cinema package implement a dedicated streetscape continuity module on the opened base. Correct only the two erroneous south landing protrusions blocking the eastbound lane (preserve legitimate walks and markings), and dress the flat roof backs and exposed west end as seen looking east from around (-18,-14,22). Use believable zinc flashing, vents and distant roof silhouettes where needed. Keep existing 1813-object city intact except surgical fixes in memory. Create a reusable small driver to apply modules to the base with one 480×270 1-sample establishing proof proofs/rooftops.png. Check the drivable corridor and stop.

## Hero car design

Design an original hero vehicle for a close rear three-quarter tracking shot. Separate modules in cinema/varenne/vehicles for coachwork, finish materials and details. Model a beautifully rounded vintage two-door European fastback coupé, burnt vermilion paint with clearcoat, curved dark glazing, chrome window seals and bumpers, recessed rear panel, ruby tail lamps with luminous elements, number plate, mirrors and realistic arched fenders. Local +X forward, ground at local Z 0, parent to a clean root. Include provisional tyres. No animation yet. Render a 560×315 rear quarter proof on the opened street and report wheel centres and radius.

## Wheel and steering controls

The coupé silhouette reads well. Engineer just the running gear. Replace provisional wheels with a reusable wheels.py assembly, rounded sidewalls, tread grooves, radial alloy spokes and hubs. Separate steering and rolling transforms from a pitch/roll body pivot. Implement distance-driven rolling in radians and steering control in a kinematics module, callable by scripts with keyframe support. Test one full circumference and verify tyre contact at Z −0.14. Render a small side proof, no driving sequence yet.

## Traffic path layout

Lay out traffic routes separately in varenne/traffic. Use an 8-second 24 fps metric timeline (frames 1–192). Author smooth arc-length centreline data, travel headings and lateral clearances for eastbound y≈−10.55, westbound y≈−7.25 and a cross street movement before arrival. Plan a hero route east from x≈−23 to x≈31 with subtle lane centring and clear sightlines. No drivers or camera animation yet. Output an SVG lane plan and sampled numeric clearance tests of 1.9m sweeps vs parked rows, sidewalk corners and crossing geometry. Verify and stop.

## Hero vehicle motion

Animate only the red Aster GT along the verified east route over frames 1–192. Dedicate traffic/hero_drive.py to distance-time evaluation, frame-keyed translation, continuous yaw from route tangent, steering and wheel roll using travelled metres. Add gentle physically motivated body response to acceleration and surface, no floating or jitter. Keep timing near approved route, verify axle position, speed and tyre contact over the sequence and export a compact motion report. Avoid expensive renders. Stop after this car.

## Opposing and crossing traffic

In a separate supporting traffic module stage movement around the hero. Send an ivory car north through the junction early and a contrasting deep blue car west past the hero using the approved routes. Vary trim, roof or silhouette, animate rolling wheels and respect travel directions. Verify all three actual vehicle envelopes and timing for safe near passes, write a short validation log. Leave parked cars and existing hero intact. Stop after this traffic pass.

## Camera flight path

Author the camera flight translation only in cinematography/flight.py. Single continuous 8s crane-to-chase move, high establishing view ~22m looking toward café on left, descend smoothly across junction as hero comes into frame, follow at ~2 m by 5 seconds with ~7m following distance eastward and a gentle lateral glide in its lane. Use smooth analytic C2 or equivalent curves, no jumps, no clipping through façades, vehicles, poles or crowns. Verify positions numerically at all frames including the oncoming pass and produce flight.csv. Leave lens and aim for separate direction. Stop.

## Camera aim and composition

Direct lens, aim and framing in a dedicated cinematography module, applying translation from flight.py. Cinemascope 2.37:1. Show the rooftops and café, tilt down to reveal the car, settle to a smooth low tracking shot with rear wheels fully inside frame and a clear view of passing traffic. Use subtle lens evolution and smooth continuous rotations; no fisheye or exaggerated roll. Bake native keys. Verify by rendering 5 cheap 384×162 1-sample proofs at frames 1,65,104,145,192 using persistent data. Save those named proofs/view_###.png. Correct major framing issues then stop.

## Close-up vehicle detail

In the tracking proofs the near parked cars look very blocky, especially their featureless rears. Create a separate curbside dressing module replacing only the nearest parked proxies (x<40) with stationary variations from the good rig geometry, without copying animation. Vary roof racks, subtle paint, widths, lamps and spacing, remove one for a breathing gap, preserve safe lane clearance. Improve the horizon behind the rooftops if an empty backdrop is exposed. Use proofs/curb.png at frame 145 and inspect. Do not change approved flight or traffic.

## Cinematic lighting and atmosphere

Light the entire continuous move cinematically in a separate look-development module. Warm late sun catching façades, cool sky fill, restrained practical shop lights, glints on wet road, slight lifted distance haze via depth or geometry, no expensive volumetric sampling. Keep red hero readable with highlights in the canyon. Set tasteful AgX roll-off and a natural modest shutter for Cycles. Preview frame 1 and 132 under the same look, inspect results at low resolution, retain the stronger lighting and stop. Preserve velocity, editability and camera.

## Project assembly and verification

Finalize production in cinema with a small assemble.py orchestration entry using all approved modules on ../Varenne.blend. Run it now. Deliver packed editable Varenne-Drive.blend containing the actual keyed 192 frames at 24 fps, no external script dependencies on playback. Set high-quality rerender settings 1536×648, Cycles 24 samples denoise, persistent data, camera view, markers and relative //frames/ path. Verify the reopened blend, keys, missing files, and frame endpoints. Document the functional module layout and reproduction commands in README.md. I handle full frame rendering, audio and encoding independently so do not start a render. Do not alter delivery/ or audio/.

