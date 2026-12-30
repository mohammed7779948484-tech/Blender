# Architecture and interior modeling

Start with the requested spaces and their circulation. Establish envelope, floor/ceiling levels, partition thickness and opening relationships before detail. The current template uses metric units and a centered XY footprint with Z up; project code decides the building shape and layout. The generic rectangular `envelope` gives simple containment checks, not a promise of arbitrary curved footprint generation.

Use named, stage-owned solids for shell and fixed architectural elements. A door is a genuine passable opening; glazing occupies a rough opening or partition aperture. Model wall junctions so their solids meet. For repeated content, use a reusable component with a placement rule rather than copying unrelated project code into the skill. A custom reception desk, display island, kitchen island or feature wall belongs in the generated project's `components/`.

Before acceptance, inspect clear paths, overlaps, fixture containment, views through windows, and whether furniture placement matches the requested relationships. Put project-specific measurable conditions in `validation/project_rules.py`. Use the highest suitable Blender abstraction; custom geometry code should express architectural intent.
