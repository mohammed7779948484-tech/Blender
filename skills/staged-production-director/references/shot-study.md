# Varenne Drive visual review

The camera descends from the rooftops to follow the red car. The city already exists. Load a working copy and inspect newly exposed backs, roofs and traffic space before adding detail. Define the path before its speed profile. Correct an invalid trajectory at its source. Preserve the approved road geometry. The measurements below come from this production.

| Requirement | Technique | Evidence |
|---|---|---|
| Descend from 22 m to about 2 m | Separate crane travel from tilt and focal length. | At frame 145 the camera is near 2 m with a 27.6 mm lens. Compare aerial and tracking views. |
| Roll over roughly 54 m | Use arc length and actual wheel travel. | Check rotation and contact before secondary response. |
| Pass opposing traffic | Test swept bounds including mirrors at subframes. | The original test reported 1.297 m minimum separation at frame 145 within its tested bounds. |
| Keep foreground clear in distant haze | Try a depth composite first. | Inspect tree edges and glazing in high and low views. Use volume for light transport in air. |

## What has to stay in frame?

The Blender 5.2.6 audit checked the bounding box of `Fastback roof` on frames 1–192 with a 3% margin at each edge.

| [Frame 87](../assets/varenne/0087.png) | [Frame 88](../assets/varenne/0088.png) |
|---|---|
| ![Roof near the lower edge](../assets/varenne/0087.png) | ![Roof clears the margin while the car remains partly cropped](../assets/varenne/0088.png) |
| Bottom gap of 1.45% | Bottom gap of 5.51% |

The roof passes at 88 while part of the car is still outside the frame. This entry is intentional. Define the full-visibility range and check the extremities within it before changing the camera.

![Car at frame 104](../assets/varenne/0104.png)

> At frame 88 the roof passes but the bumper is cropped. Inspect frames 104–192. Test the bumper, rear wheels and both mirrors against a 3% margin on each side. Inspect closest approaches for occlusion. Return the first and worst failure or evidence that the range passes. Preserve camera and driving animation.

This is a proposed test. The roof result alone covers only the roof.

## What did camera travel expose?

| Earlier proxies | Replacement models |
|---|---|
| ![Simple parked cars](../assets/varenne/view_145.png) | ![Refined parked vehicles](../assets/varenne/curb.png) |

Compare the gray car on the right and the depth of its rear light panel. The images have different resolutions, so compare design only. Refine nearby vehicles in their own module. Lock traffic and camera, then recheck clearance. Roughness cannot supply a missing trunk edge.

![Frame 145 after lighting changes](../assets/varenne/0145.png)

## What did the audience receive?

The saved scene was configured for 1536 × 648. The measured preview was 768 × 324, 8 seconds at 24 fps. Report both. If the larger size was promised, render and verify it before delivery. A reduced preview can establish movement and composition only.
