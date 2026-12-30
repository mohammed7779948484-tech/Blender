"""Import in Blender after adding the studio-toolkit scripts directory to sys.path."""

from .architecture import window, platform, street, skyline
from .vehicles import coach, travel
from .dressing import plant, scatter, simulate
from .cinematography import area, daylight, camera
from .extensions import asset, panel, car_rig, shake
from .shading import paint
from .product import bottle, stone, sweep

from .interchange import svg_path, editorial

OPERATIONS = {
    fn.__name__: fn
    for fn in (
        window,
        platform,
        street,
        skyline,
        coach,
        travel,
        plant,
        scatter,
        simulate,
        area,
        daylight,
        camera,
        asset,
        panel,
        car_rig,
        shake,
        paint,
        bottle,
        stone,
        sweep,
        svg_path,
        editorial,
    )
}
