import bpy


def run(plan, stage=None):
    objects = bpy.context.scene.objects
    if stage != "form" or not all(
        objects.get(n) is not None for n in ("Halo", "Opal", "Sole")
    ):
        return []
    base = objects["Sole"]
    if (
        abs(base.location.z - base.dimensions.z / 2) > 1e-5
        or (objects["Halo"].location - objects["Opal"].location).length > 1e-5
    ):
        return [
            dict(
                code="ALIGNMENT",
                severity="error",
                message="Check floor contact and globe alignment",
                subject="lamp",
            )
        ]
    return []
