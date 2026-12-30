# Twelve production decisions

## Establish the shot

Answer seven questions from the brief and available assets. Ask only for missing information that changes the meaning or blocks progress.

1. What should the viewer understand in the first second?
2. Which subject is the hero, and will its asset hold up at the closest distance?
3. Which frame best expresses the idea?
4. Which surrounding objects establish scale?
5. Where does light come from, and which palette supports the mood?
6. What new information does the camera move reveal?
7. What exact text appears, and how long can the viewer read it?

Break a reference into proportions, positions and directions. Separate intended traits from incidental defects. A **style frame** sets visual language. A **hero frame** captures the decisive moment. One image can do both. Use multiple states for a page turn or a move from rooftop to street. Work with supplied material, a sketch or a precise frame description. Use available resources and avoid assuming that a paid service is part of the brief. Respect requested approval points and record who made each decision.

> At roof height, a burgundy car occupies one quarter of the frame width on the right third. A curb crosses the lower left. Facades lead to a cool, distant junction. Low backlight from camera left outlines the roof. Tires remain legible in shadow. Dry asphalt carries a faint reflection. The bakery sign reads clearly in the upper right. Focus favors the car while preserving street depth.

For the original Arabic sign, use the exact source string. This Python literal decodes to the Arabic word for “the bakery” and keeps the English brief unambiguous.

~~~python
bakery_sign = "\u0627\u0644\u0645\u062e\u0628\u0632"
~~~

Measure the car's projected width, compare a post shadow with the key direction, read the sign at delivery size and check the junction remains visible. Test motion separately.

## Choose the next decision

The numbers describe dependencies for the director. Skip resolved decisions, split difficult ones and keep stage numbers out of delegated briefs.

| Decision | Why it belongs here | Evidence before proceeding |
|---|---|---|
| 1. Brief and Asset Audit | Define the outcome and inspect available dimensions, articulation and resources before promising a close-up. | Open the source and list missing assets and protected work. |
| 2. Art Direction | Choose a reference, focal point, dominant color, contrast and type treatment. | Compare thumbnails and identify the first point of attention. |
| 3. Storyboard and Beats | Time the opening, change and payoff so each idea reads before the next. | Timed boards with a complete frame range. |
| 4. Blocking and Layout | Test scene scale, masses, horizon and sightlines with a temporary camera. | Clay views from the hardest angle and measured path clearance. |
| 5. Previs and Animatic | Test timing on boards, then use proxies to test spatial movement. | Real-time playback showing closest approach and occlusions. |
| 6. Modeling and Set Dressing | Refine the hero silhouette, joints and visible environment with scale cues. | Check contours, reverse views and contact at closest approach. |
| 7. Look Development | Establish texture scale and material response under controlled lighting before shot lighting. | Compare neutral and grazing light to isolate shading defects. |
| 8. Rigging and Animation | Set pivots and constraints first. Separate path, speed, rotation and interaction. | Check distance, timing, ground contact, turns and stops. |
| 9. Cinematography | Resolve camera travel, then aim and focus relative to the hero. For camera-led action, lock the move first. | Continuous preview showing edge clearance, occlusion and stability. |
| 10. FX and Lighting | Solve motion-dependent effects, then integrate light and atmosphere. Separate cloth dynamics from haze. | Reopen a cached sample and compare subject readability with and without effects. |
| 11. Compositing and Review | Integrate color, glow and layers. Compare each key state to the reference. | Target-quality sequence with stable details and measured cost. |
| 12. Render and Delivery | Render after the sample passes. Reopen the source and check the deliverable independently. | Confirm duration, frames, color, resources and intended use. |

## Adapt the sequence

- **Still image.** Lock the view early. A parked vehicle needs no driving rig.
- **Existing city.** Match a reference frame and solve the missing work. If road elevation changes, retest contact, suspension, camera clearance and dependent caches. Preserve the facades.
- **Exploded product.** Confirm part separation and local axes before animating. Reserve label space in layout and attach leader lines after motion.
- **Data visualization.** Validate values, projection and scale first. Lock the camera if movement would distort the comparison. For consecutive shots, compare the last frame of the outgoing shot with the first frame of the incoming shot side by side.
- **Reference match.** Fix the target framing and scale before refining surfaces. Reopen any dependent decision when its input changes.
- **Simulation-led action.** Test a small solve, establish impact timing and design the camera around it. Bake the final cache only after input changes stop.
