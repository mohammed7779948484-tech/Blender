"""Small offline functional checks for Blender 5.2. Run only on a disposable scene.

The caller supplies the host, extension state and isolated process. No extension
is installed, no document is saved and no input file is required here.
"""

import math
from pathlib import Path


def check(condition, evidence):
    if not condition:
        raise ValueError(f"Unexpected result: {evidence}")
    return str(evidence)


def invoke(operator, **kwargs):
    if not operator.poll():
        raise RuntimeError(f"Unavailable operator in test context: {operator}")
    status = operator(**kwargs)
    if status != {"FINISHED"}:
        raise RuntimeError(f"{operator}: {status}")


def cube():
    import bpy

    invoke(bpy.ops.mesh.primitive_cube_add, size=2, location=(0, 0, 0))
    return bpy.context.object


def data_link():
    import bpy

    mesh = bpy.data.meshes.new("CheckTriangle")
    mesh.from_pydata([(0, 0, 0), (1, 0, 0), (0, 1, 0)], [], [(0, 1, 2)])
    obj = bpy.data.objects.new("CheckLink", mesh)
    bpy.context.scene.collection.objects.link(obj)
    mesh.materials.append(bpy.data.materials.new("CheckSurface"))
    return check(
        bpy.context.scene.objects.get(obj.name) == obj
        and len(mesh.materials) == 1
        and len(mesh.polygons) == 1,
        f"{obj.name}: 1 triangle, 1 material",
    )


def topology():
    import bmesh

    bm = bmesh.new()
    try:
        bmesh.ops.create_cube(bm, size=2)
        bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=2, use_grid_fill=True)
        return check(
            len(bm.faces) == 54 and all(f.calc_area() > 0 for f in bm.faces),
            f"{len(bm.faces)} faces after subdivision",
        )
    finally:
        bm.free()


def rotation():
    from mathutils import Matrix, Vector

    y = Matrix.Rotation(math.pi / 2, 4, "Z") @ Vector((1, 0, 0))
    return check((y - Vector((0, 1, 0))).length < 1e-5, tuple(y))


def offscreen():
    import bpy
    import gpu
    from mathutils import Matrix
    from gpu_extras.batch import batch_for_shader

    if bpy.app.background:
        gpu.init()
    buf = gpu.types.GPUOffScreen(32, 32)
    try:
        with buf.bind(), gpu.matrix.push_pop(), gpu.matrix.push_pop_projection():
            gpu.matrix.load_identity()
            gpu.matrix.load_projection_matrix(Matrix.Identity(4))
            frame = gpu.state.active_framebuffer_get()
            frame.clear(color=(0, 0, 0, 1))
            shader = gpu.shader.from_builtin("UNIFORM_COLOR")
            tris = batch_for_shader(
                shader, "TRIS", {"pos": [(-1, -1, 0), (1, -1, 0), (-1, 1, 0)]}
            )
            shader.bind()
            shader.uniform_float("color", (1, 0, 0, 1))
            tris.draw(shader)
            pixels = frame.read_color(0, 0, 32, 32, 4, 0, "FLOAT").to_list()
            n_red = sum(p[0] > 0.8 and p[1] < 0.1 for row in pixels for p in row)
        return check(460 <= n_red <= 560, f"{n_red}/1024 red pixels")
    finally:
        buf.free()


def font():
    import blf

    blf.size(0, 18)
    short, long = [blf.dimensions(0, s)[0] for s in ("WWW", "WWWWWW")]
    return check(long > short > 0, f"Widths {short}, {long} px")


def camera_projection():
    import bpy
    from mathutils import Vector
    from bpy_extras.object_utils import world_to_camera_view

    invoke(bpy.ops.object.camera_add, location=(0, 0, 4), rotation=(0, 0, 0))
    bpy.context.view_layer.update()
    screen = world_to_camera_view(
        bpy.context.scene, bpy.context.object, Vector((0, 0, 0))
    )
    return check(
        (screen - Vector((0.5, 0.5, 4))).length < 1e-5,
        f"center x,y,depth {tuple(screen)}",
    )


def blend():
    import bl_math

    out = bl_math.clamp(-2, 0, 1), bl_math.clamp(2, 0, 1), bl_math.lerp(1, 5, 0.5)
    return check(out == (0, 1, 3), out)


def intersect():
    from mathutils import Vector, geometry

    origin, normal = Vector((0, 0, 0)), Vector((0, 0, 1))
    pt = geometry.intersect_line_plane(normal, -normal, origin, normal)
    parallel = geometry.intersect_line_plane(normal, Vector((1, 1, 1)), origin, normal)
    return check(
        pt is not None and pt.length < 1e-6 and parallel is None,
        f"Hit {pt}, parallel {parallel}",
    )


def bvh():
    import bpy
    from mathutils.bvhtree import BVHTree

    tree = BVHTree.FromObject(cube(), bpy.context.evaluated_depsgraph_get())
    hit = tree.ray_cast((0, 0, 4), (0, 0, -1))
    miss = tree.ray_cast((3, 0, 4), (0, 0, -1))
    return check(
        hit[0] is not None and abs(hit[3] - 3) < 1e-6 and miss[0] is None,
        f"Hit distance {hit[3]}, outside {miss[0]}",
    )


def nearest():
    from mathutils.kdtree import KDTree

    tree = KDTree(4)
    for n in range(4):
        tree.insert((0, n, 0), n)
    tree.balance()
    _, index, distance = tree.find((0, 2.25, 0))
    return check(
        index == 2 and abs(distance - 0.25) < 1e-6, f"index={index} distance={distance}"
    )


def weights():
    from mathutils import interpolate, Vector

    verts = [Vector(v) for v in [(0, 0, 0), (1, 0, 0), (0, 1, 0)]]
    point = Vector((0.4, 0.2, 0))
    w = interpolate.poly_3d_calc(verts, point)
    new = sum((v * k for v, k in zip(verts, w)), Vector())
    return check(abs(sum(w) - 1) < 1e-6 and (new - point).length < 1e-6, list(w))


def noise():
    from mathutils.noise import fractal

    samples = [fractal((0.17, y, 0.83), 1.0, 2.0, 4) for y in (0.1, 0.9, 0.1)]
    return check(
        samples[0] == samples[2] and abs(samples[0] - samples[1]) > 1e-6, samples
    )


def frames():
    import bpy

    hits = []
    scene = bpy.context.scene
    handlers = bpy.app.handlers.frame_change_post

    def track(s, *args):
        hits.append(s.frame_current)

    handlers.append(track)
    try:
        scene.frame_set(9)
        scene.frame_set(14)
    finally:
        handlers.remove(track)
    scene.frame_set(1)
    return check(hits == [9, 14], hits)


def property_readback():
    import bpy

    cls = bpy.types.Object
    if hasattr(cls, "studio_probe_amount"):
        raise RuntimeError("Probe property already in use")
    cls.studio_probe_amount = bpy.props.IntProperty(default=5, min=1)
    try:
        obj = cube()
        values = [obj.studio_probe_amount]
        for n in (71, -1):
            obj.studio_probe_amount = n
            values.append(obj.studio_probe_amount)
        return check(values == [5, 71, 1], values)
    finally:
        del cls.studio_probe_amount


def operator():
    import bpy

    hits = []

    class STUDIOPROBE_OT_tick(bpy.types.Operator):
        bl_label = "Verify callback"
        bl_idname = "studioprobe.tick"

        def execute(self, context):
            hits.append(context.scene.name)
            return {"FINISHED"}

    bpy.utils.register_class(STUDIOPROBE_OT_tick)
    try:
        invoke(bpy.ops.studioprobe.tick)
        return check(hits == [bpy.context.scene.name], f"one callback in {hits}")
    finally:
        bpy.utils.unregister_class(STUDIOPROBE_OT_tick)


def relative_path():
    import bpy

    base = Path.cwd() / "two words"
    p = Path(bpy.path.abspath("//maps/stone.png", start=str(base)))
    return check(
        p == base / "maps/stone.png",
        "resolved relative texture path under spaced directory",
    )


def split():
    import bmesh

    bm = bmesh.new()
    try:
        a, b = [bm.verts.new((x, 0, 0)) for x in (2, 6)]
        edge = bm.edges.new((a, b))
        _, v = bmesh.utils.edge_split(edge, a, 0.5)
        return check(
            len(bm.edges) == 2 and abs(v.co.x - 4) < 1e-5,
            f"{len(bm.edges)} edges, x={v.co.x}",
        )
    finally:
        bm.free()


def object_data():
    import bpy
    from bpy_extras.object_utils import object_data_add

    data = bpy.data.meshes.new("ProbeFace")
    data.from_pydata([(0, 0, 0), (1, 0, 0), (0, 1, 0)], [], [(0, 1, 2)])
    ob = object_data_add(bpy.context, data)
    return check(
        ob.data == data
        and len(data.polygons) == 1
        and ob.name in bpy.context.scene.objects,
        f"{ob.name} linked to scene",
    )


def buffer_resize():
    import imbuf

    image = imbuf.new((64, 32))
    image.resize((32, 16))
    return check(tuple(image.size) == (32, 16), image.size)


def id_properties():
    obj = cube()
    data = {"level": 3, "values": [1, 2]}
    obj["record"] = data
    values = obj["record"].to_dict()
    return check(values == data, values)


def geometry_delta():
    import bpy

    obj = cube()
    obj.modifiers.new("Smoothed", "SUBSURF").levels = 1
    bpy.context.view_layer.update()
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    n = len(evaluated.data.vertices)
    return check(n == 26 and len(obj.data.vertices) == 8, f"8 -> {n} vertices")


def stack():
    import bpy

    obj = cube()
    mod = obj.modifiers.new("Repeated", "ARRAY")
    mod.count = 3
    bpy.context.view_layer.update()
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    n = len(evaluated.data.polygons)
    return check(n == 18 and len(obj.data.polygons) == 6, f"6 -> {n} polygons")


def trimesh_cut():
    import trimesh

    stock = trimesh.creation.box(extents=(2, 2, 2))
    cutter = trimesh.creation.box(extents=(1, 1, 3))
    result = stock.difference(cutter, engine="manifold")
    return check(
        result.is_watertight and abs(result.volume - 6) < 1e-4,
        f"through-cut volume {result.volume}",
    )


def cloud():
    import open3d as o3d
    import numpy as np

    # Analytic sample with outward normals rather than an operator requiring user input.
    sphere = o3d.geometry.TriangleMesh.create_sphere(radius=1, resolution=14)
    points = o3d.geometry.PointCloud()
    points.points = o3d.utility.Vector3dVector(np.asarray(sphere.vertices))
    points.normals = o3d.utility.Vector3dVector(np.asarray(sphere.vertices))
    mesh, _ = o3d.geometry.TriangleMesh.create_from_point_cloud_poisson(
        points, depth=5, n_threads=1
    )
    d = mesh.get_axis_aligned_bounding_box().get_extent()
    return check(
        len(mesh.triangles) > 10 and np.all((d > 1.7) & (d < 2.3)),
        f"Poisson sphere {len(mesh.triangles)} triangles, spans {d}",
    )


def plan():
    from shapely.geometry import box

    walls = box(0, 0, 5, 6).difference(box(1, 1, 3, 5))
    return check(
        walls.is_valid and walls.area == 22 and len(walls.interiors) == 1,
        f"area {walls.area}, holes {len(walls.interiors)}",
    )


def spline():
    from geomdl import BSpline

    patch = BSpline.Surface()
    patch.degree_u, patch.degree_v = 1, 1
    patch.ctrlpts2d = [[[x, y, x + y] for y in (0, 2)] for x in (0, 2)]
    patch.knotvector_u = [0, 0, 1, 1]
    patch.knotvector_v = [0, 0, 1, 1]
    pts = patch.evaluate_list([(0, 0), (0.5, 0.5), (1, 1)])
    return check(
        len(pts) == 3
        and all(math.dist(p, [n, n, 2 * n]) < 1e-6 for n, p in enumerate(pts)),
        pts,
    )


def tube():
    import bpy

    before = len(bpy.context.scene.objects)
    invoke(
        bpy.ops.object.hardflow_add_primitive,
        kind="TUBE",
        radius=1,
        inner_radius=0.6,
        depth=2,
        segments=24,
    )
    bpy.context.view_layer.update()
    obj = bpy.context.object.evaluated_get(bpy.context.evaluated_depsgraph_get())
    r = [math.hypot(v.co.x, v.co.y) for v in obj.data.vertices]
    return check(
        len(bpy.context.scene.objects) > before
        and len(obj.data.polygons) > 0
        and abs(max(r) - 1) < 0.001
        and abs(min(r) - 0.6) < 0.001
        and abs(obj.dimensions.z - 2) < 0.001,
        f"tube radii {min(r):.3f}, {max(r):.3f}, height {obj.dimensions.z:.3f}",
    )


def cut():
    import bpy
    import bmesh

    base = cube()
    cutter = cube()
    cutter.scale = (0.5, 0.5, 2)
    base.select_set(True)
    bpy.context.view_layer.objects.active = base
    bpy.context.view_layer.update()
    invoke(bpy.ops.object.boolean_auto_difference)
    bpy.context.view_layer.update()
    bm = bmesh.new()
    try:
        bm.from_mesh(base.evaluated_get(bpy.context.evaluated_depsgraph_get()).data)
        volume = bm.calc_volume()
        return check(
            abs(volume - 6) < 0.001 and all(e.is_manifold for e in bm.edges),
            f"boolean through-cut volume {volume}",
        )
    finally:
        bm.free()


def gear():
    import bpy

    before = set(bpy.context.scene.objects)
    invoke(bpy.ops.mesh.primitive_gear, number_of_teeth=16)
    ob = bpy.context.object
    return check(
        ob not in before and ob.type == "MESH" and len(ob.data.polygons) >= 16,
        f"gear request for 16 teeth, generated {len(ob.data.polygons)} faces",
    )


def flatten():
    import bpy

    invoke(bpy.ops.mesh.primitive_plane_add, size=1)
    obj = bpy.context.object
    obj.data.vertices[0].co.z = 0.3
    invoke(bpy.ops.object.mode_set, mode="EDIT")
    try:
        invoke(bpy.ops.mesh.select_all, action="SELECT")
        invoke(bpy.ops.mesh.looptools_flatten)
    finally:
        invoke(bpy.ops.object.mode_set, mode="OBJECT")
    a, b, c, d = [v.co for v in obj.data.vertices]
    norm = (b - a).cross(c - a)
    delta = abs(norm.dot(d - a))
    return check(norm.length > 0.1 and delta < 1e-4, f"flatten residual {delta}")


def curve_length():
    import bpy

    invoke(bpy.ops.curve.primitive_bezier_circle_add, radius=1)
    invoke(bpy.ops.curvetools.operatorcurvelength)
    length = bpy.context.scene.curvetools.CurveLength
    return check(abs(length - 2 * math.pi) < 0.1, f"radius 1 length {length:.3f}")


def chamfer():
    import bpy
    import bmesh

    obj = cube()
    invoke(bpy.ops.object.mode_set, mode="EDIT")
    try:
        invoke(bpy.ops.mesh.select_mode, type="VERT")
        invoke(bpy.ops.mesh.select_all, action="DESELECT")
        bm = bmesh.from_edit_mesh(obj.data)
        bm.verts.ensure_lookup_table()
        bm.verts[0].select = True
        bmesh.update_edit_mesh(obj.data)
        invoke(bpy.ops.mesh.vertex_chamfer, factor=0.2)
        return check(
            len(bm.verts) > 8
            and len(bm.faces) > 6
            and all(e.is_manifold for e in bm.edges),
            f"chamfered cube, {len(bm.verts)} vertices, {len(bm.faces)} faces",
        )
    finally:
        invoke(bpy.ops.object.mode_set, mode="OBJECT")


def offset():
    import pyclipper

    result = pyclipper.PyclipperOffset()
    result.AddPath(
        [(0, 0), (5, 0), (5, 5), (0, 5)], pyclipper.JT_MITER, pyclipper.ET_CLOSEDPOLYGON
    )
    polygons = result.Execute(1)
    area = sum(abs(pyclipper.Area(poly)) for poly in polygons)
    return check(len(polygons) == 1 and area == 49, f"5x5 expanded by 1, area {area}")


def courtyard():
    import mapbox_earcut
    import numpy as np

    points = np.array(
        [(0, 0), (5, 0), (5, 6), (0, 6), (1, 1), (1, 5), (3, 5), (3, 1)],
        dtype=np.float64,
    )
    rings = np.array([4, 8], dtype=np.uint32)
    indices = mapbox_earcut.triangulate_float64(points, rings).reshape(-1, 3)
    triangles = points[indices]
    area = sum(abs(np.linalg.det([b - a, c - a])) * 0.5 for a, b, c in triangles)
    return check(
        len(triangles) == 8 and abs(area - 22) < 1e-6,
        f"{len(triangles)} triangles, area {area:.3f} after subtracting courtyard",
    )


def solid():
    from manifold3d import Manifold

    blank = Manifold.cube((2, 2, 2), True)
    cutout = Manifold.cube((1, 1, 3), True)
    result = blank - cutout
    mesh = result.to_mesh()
    return check(
        abs(result.volume() - 6) < 1e-4 and len(mesh.tri_verts) > 0,
        f"cut volume {result.volume()}, triangles {len(mesh.tri_verts)}",
    )


def curvature():
    import igl
    import numpy as np

    obj = cube()
    obj.data.calc_loop_triangles()
    v = np.array([p.co[:] for p in obj.data.vertices], dtype=np.float64)
    f = np.array([face.vertices[:] for face in obj.data.loop_triangles], dtype=np.int64)
    k = igl.gaussian_curvature(v, f)
    return check(
        k.size == 8 and np.all(np.isfinite(k)) and abs(k.sum() - 4 * math.pi) < 1e-5,
        f"sum of corner deficits {k.sum():.5f}",
    )


PROBES = {
    "bpy": data_link,
    "bmesh": topology,
    "mathutils": rotation,
    "gpu": offscreen,
    "blf": font,
    "bpy_extras": camera_projection,
    "bl_math": blend,
    "mathutils.geometry": intersect,
    "mathutils.bvhtree": bvh,
    "mathutils.kdtree": nearest,
    "mathutils.interpolate": weights,
    "mathutils.noise": noise,
    "bpy.app.handlers": frames,
    "bpy.props": property_readback,
    "bpy.utils": operator,
    "bpy.path": relative_path,
    "bmesh.utils": split,
    "bpy_extras.object_utils": object_data,
    "gpu_extras": offscreen,
    "imbuf": buffer_resize,
    "idprop": id_properties,
    "Dependency Graph": geometry_delta,
    "Trimesh": trimesh_cut,
    "Open3D": cloud,
    "Shapely": plan,
    "geomdl": spline,
    "Hardflow": tube,
    "Bool Tool": cut,
    "Modifiers": stack,
    "Extra Mesh Objects": gear,
    "LoopTools": flatten,
    "Curve Tools": curve_length,
    "Edit Mesh Tools": chamfer,
    "pyclipper": offset,
    "mapbox-earcut": courtyard,
    "manifold3d": solid,
    "libigl": curvature,
}
