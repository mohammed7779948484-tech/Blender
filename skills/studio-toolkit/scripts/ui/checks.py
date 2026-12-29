"""Small probes; caller owns a fresh, empty factory scene and UI context."""

from math import atan2, isfinite, pi
from pathlib import Path
import bpy
import bmesh
from marker import movie, check_path


class Unproven(Exception):
    """The operation cannot be verified without a user, other APIs, or more time."""


def must(test, why):
    if not test:
        raise ValueError(why)


def done(status):
    if "RUNNING_MODAL" in status:
        raise Unproven("Operator is waiting for input. No completion proof.")
    must("FINISHED" in status, f"Unexpected operator result {status}")


def cube():
    done(bpy.ops.mesh.primitive_cube_add(size=2))
    return bpy.context.object


def material():
    obj = cube()
    mat = bpy.data.materials.new("Sample")
    if not mat.node_tree:
        mat.use_nodes = True
    obj.data.materials.append(mat)
    return mat.node_tree


def shader(row):
    tree = material()
    editor = bpy.context.space_data
    editor.pin = True
    editor.node_tree = tree
    out = tree.get_output_node("ALL")
    surface = out.inputs["Surface"].links[0].from_node
    if row != 73:
        noise = tree.nodes.new("ShaderNodeTexNoise")
        ramp = tree.nodes.new("ShaderNodeValToRGB")
        tree.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        tree.links.new(ramp.outputs["Color"], surface.inputs["Base Color"])
        tree.nodes.active = noise
        for node in tree.nodes:
            node.location = (0, 0)
            node.select = row == 86 or node == noise
    yield 0.45  # Let the node editor bind the new material and measure the nodes.
    must(
        bpy.context.space_data.edit_tree == tree,
        "Shader editor not showing fixture material",
    )
    if row == 73:
        done(bpy.ops.wm.y_add_new_ypaint_node())
        done(bpy.ops.wm.y_new_layer(name="Rust", type="NOISE", blend_type="MULTIPLY"))
        yield 0.2
        groups = [
            n for n in tree.nodes if n.type == "GROUP" and hasattr(n.node_tree, "yp")
        ]
        for node in groups:
            layer = node.node_tree.yp.layers.get("Rust")
            if layer and layer.type == "NOISE" and layer.blend_type == "MULTIPLY":
                links = surface.inputs["Base Color"].links
                must(
                    links and links[0].is_valid and links[0].from_node == node,
                    "No group link to Base Color",
                )
                must(
                    out.inputs["Surface"].links[0].from_node == surface,
                    "Output detached",
                )
                return "New Rust NOISE/MULTIPLY layer in the group driving Base Color. No render judgment."
        raise ValueError("Missing new Rust noise layer")
    if row == 86:

        def edges():
            return {
                (
                    l.from_node.name,
                    l.from_socket.identifier,
                    l.to_node.name,
                    l.to_socket.identifier,
                )
                for l in tree.links
                if l.is_valid
            }

        before = edges()
        done(bpy.ops.node.na_arrange_selected())
        yield 0.25
        columns = {round(n.location.x) for n in tree.nodes}
        must(
            len(columns) >= 3 and before == edges() and len(before) == 3,
            "Layout or graph integrity check failed",
        )
        return (
            f"{len(columns)} columns from a single stack. Three unchanged connections."
        )
    done(bpy.ops.node.nw_add_reroutes(option="ALL"))
    via = ramp.inputs["Fac"].links[0].from_node
    must(
        via.type == "REROUTE" and via.inputs[0].links[0].from_node == noise,
        "No noise-to-ramp reroute",
    )
    must(
        surface.inputs["Base Color"].links[0].from_node == ramp
        and out.inputs["Surface"].links[0].from_node == surface,
        "Rerouting disconnected the surface",
    )
    return "New reroute connects Noise to Ramp. Base Color and Surface paths intact."


def marker():
    path = Path.cwd() / "motion.avi"
    path.write_bytes(movie())
    clip = bpy.data.movieclips.load(str(path))
    must(
        clip.frame_duration == 12 and tuple(clip.size) == (160, 120),
        "Can't decode synthetic AVI",
    )
    scene = bpy.context.scene
    scene.frame_end = 12
    scene.frame_set(1)
    bpy.context.space_data.clip = clip
    track = clip.tracking.tracks.new(name="Dot", frame=1)
    track.markers.find_frame(1).co = (0.25, 0.5)
    track.select = True
    yield 0.4
    done(bpy.ops.clip.track_markers(backwards=False, sequence=True))
    yield 0.2
    return check_path(
        [(m.frame, m.co.x * 160, m.co.y * 120) for m in track.markers if not m.mute]
    )


def measure():
    obj = cube()
    done(bpy.ops.object.mode_set(mode="EDIT"))
    done(bpy.ops.mesh.select_mode(type="VERT"))
    done(bpy.ops.mesh.select_all(action="DESELECT"))
    bm = bmesh.from_edit_mesh(obj.data)
    bm.verts.ensure_lookup_table()
    for i in (0, 1):
        bm.verts[i].select_set(True)
    bmesh.update_edit_mesh(obj.data)
    done(bpy.ops.measureit.addsegment())
    done(bpy.ops.object.mode_set(mode="OBJECT"))
    seg = obj.MeasureGenerator[0].measureit_segments[0]
    must(
        {seg.glpointa, seg.glpointb} == {0, 1},
        "Segment endpoints do not match selection",
    )
    distance = (obj.data.vertices[0].co - obj.data.vertices[1].co).length
    must(abs(distance - 2) < 1e-5, "Reference edge length changed")
    return "Stored segment joins vertices 0 and 1, distance 2. Overlay appearance untested."


def volume(obj):
    bpy.context.view_layer.update()
    mesh = bmesh.new()
    try:
        mesh.from_object(obj, bpy.context.evaluated_depsgraph_get())
        must(all(e.is_manifold for e in mesh.edges), "Non-manifold boolean result")
        return mesh.calc_volume()
    finally:
        mesh.free()


def nd():
    target = cube()
    done(bpy.ops.mesh.primitive_cube_add(size=1, location=(0.75, 0.75, 0.75)))
    cutter = bpy.context.object
    target.select_set(True)
    bpy.context.view_layer.objects.active = target
    start = volume(target)
    done(bpy.ops.nd.bool_vanilla("INVOKE_DEFAULT"))
    must(
        any(
            m.type == "BOOLEAN" and m.operation == "DIFFERENCE" and m.object == cutter
            for m in target.modifiers
        ),
        "Difference modifier not linked to the cutter",
    )
    end = volume(target)
    must(
        abs(start - 8) < 0.001 and abs(end - (8 - 0.75**3)) < 0.001,
        "Unexpected volume after cut",
    )
    return f"Linked difference modifier. Volume {start:.4f} to {end:.4f}."


def edgeflow():
    done(bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8))
    obj = bpy.context.object
    done(bpy.ops.object.mode_set(mode="EDIT"))
    done(bpy.ops.mesh.select_mode(type="EDGE"))
    done(bpy.ops.mesh.select_all(action="DESELECT"))
    mesh = bmesh.from_edit_mesh(obj.data)
    for edge in mesh.edges:
        if all(abs(v.co.z) < 1e-4 for v in edge.verts):
            edge.select_set(True)
    selected = {v.index for v in mesh.verts if v.select}
    must(len(selected) == 16, "Wrong starting loop")
    for v in mesh.verts:
        if v.select:
            v.co *= 0.85
    before = {v.index: v.co.copy() for v in mesh.verts}
    bmesh.update_edit_mesh(obj.data)
    done(bpy.ops.mesh.set_edge_flow("INVOKE_DEFAULT", tension=180, iterations=4))
    done(bpy.ops.object.mode_set(mode="OBJECT"))
    moved = {
        v.index for v in obj.data.vertices if (before[v.index] - v.co).length > 1e-5
    }
    must(moved and moved <= selected, "Expected movement isolated to selected loop")
    return (
        f"set_edge_flow moved {len(moved)} vertices exclusively on the selected loop."
    )


def gear():
    done(bpy.ops.mesh.mpr_make_gear())
    obj = bpy.context.object
    must(obj and obj.type == "MESH", "No mesh created")
    groups = [m.node_group for m in obj.modifiers if m.type == "NODES" and m.node_group]
    must(
        any(
            any(
                item.item_type == "SOCKET"
                and item.in_out == "INPUT"
                and item.socket_type != "NodeSocketGeometry"
                and not item.hide_in_modifier
                for item in group.interface.items_tree
            )
            for group in groups
        ),
        "No editable GN inputs",
    )
    bpy.context.view_layer.update()
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    faces = len(evaluated.data.polygons)
    must(faces > 8 and min(evaluated.dimensions) > 0, "Empty or flat gear")
    return f"New mesh with exposed Geometry Nodes controls, {faces} evaluated faces."


def spiral():
    done(bpy.ops.curve.spirals(spiral_type="ARCH", turns=4, edit_mode=False))
    obj = bpy.context.object
    must(
        obj and obj.type == "CURVE" and obj.mode == "OBJECT",
        "Expected curve in object mode",
    )
    spline = obj.data.splines[0]
    pts = spline.bezier_points if spline.type == "BEZIER" else spline.points
    angles = [atan2(p.co.y, p.co.x) for p in pts if p.co.x**2 + p.co.y**2 > 1e-10]
    turns = abs(
        sum((b - a + pi) % (2 * pi) - pi for a, b in zip(angles, angles[1:]))
    ) / (2 * pi)
    must(
        len(angles) > 12 and abs(turns - 4) < 0.2,
        "Winding differs from requested four turns",
    )
    return f"{len(angles)} points with {turns:.2f} measured turns."


def uv():
    from importlib import import_module

    done(bpy.ops.mesh.primitive_torus_add(major_segments=24, minor_segments=12))
    obj = bpy.context.object
    mesh = obj.data
    expected = len(mesh.loops)
    while mesh.uv_layers:
        mesh.uv_layers.remove(mesh.uv_layers[0])
    done(bpy.ops.uvgami.start())
    mgr = import_module("bl_ext.blender_org.uvgami.src.unwrap.manager").manager
    if not isinstance(getattr(mgr, "is_active", None), bool):
        raise Unproven("No supported engine completion signal")
    for _ in range(90):
        yield 1.0
        if mgr.is_active or getattr(mgr, "pieces_still_arriving", False):
            continue
        for candidate in bpy.context.scene.objects:
            if candidate.type != "MESH" or not candidate.data.uv_layers.active:
                continue
            mesh = candidate.data
            coords = [item.vector.copy() for item in mesh.uv_layers.active.uv]
            must(
                len(coords) == expected == len(mesh.loops), "Torus loop count mismatch"
            )
            must(all(isfinite(n) for p in coords for n in p), "Invalid UV coordinates")
            mesh.calc_loop_triangles()
            area = 0.0
            for tri in mesh.loop_triangles:
                a, b, c = [coords[i] for i in tri.loops]
                area += abs((b - a).cross(c - a)) * 0.5
            must(area > 0.001, "UVs still collapsed")
            return f"New UV layer with {expected} loops and total triangle area {area:.3f}. No overlap check."
    raise Unproven("No completed unwrap with a new UV layer in 90s")


def bake():
    tree = material()
    must(bpy.context.object.data.uv_layers.active, "Missing source UVs")
    surface = tree.get_output_node("ALL").inputs["Surface"].links[0].from_node
    tex = tree.nodes.new("ShaderNodeTexNoise")
    tree.links.new(tex.outputs["Fac"], surface.inputs["Base Color"])
    folder = Path.cwd() / "maps"
    folder.mkdir()
    scene = bpy.context.scene
    scene.cycles.samples = 4
    settings = scene.mat_baker
    settings.output_dir = str(folder)
    settings.resolution = (
        settings.bl_rna.properties["resolution"].enum_items[0].identifier
    )
    result = bpy.ops.mat_baker.export_pack("INVOKE_DEFAULT")
    must(result & {"FINISHED", "RUNNING_MODAL"}, f"Bake rejected {result}")
    channels = ("basecolor", "normal", "metallic", "roughness")
    previous = None
    for _ in range(100):
        yield 1.0
        if bpy.app.is_job_running("OBJECT_BAKE") or any(
            "mat_baker" in op.bl_idname.lower()
            for op in bpy.context.window.modal_operators
        ):
            continue
        files = {
            p.stem.lower().replace("_", ""): p
            for p in folder.rglob("*")
            if p.is_file() and p.suffix.lower() in {".png", ".exr", ".jpg", ".tif"}
        }
        maps = {
            c: p for c in channels for label, p in files.items() if label.endswith(c)
        }
        current = [
            (p.name, p.stat().st_size, p.stat().st_mtime_ns) for p in maps.values()
        ]
        if previous != current or len(maps) != len(channels):
            previous = current
            continue
        sizes = set()
        for channel, path in maps.items():
            img = bpy.data.images.load(str(path), check_existing=False)
            try:
                sizes.add(tuple(img.size))
                must(
                    min(img.size) >= 8 and len(img.pixels) > 0,
                    f"Unreadable {channel} map",
                )
            finally:
                bpy.data.images.remove(img)
        must(len(sizes) == 1, "Inconsistent dimensions across maps")
        return f"Four stable and decodable {sizes.pop()} maps including {', '.join(channels)}. No color grading."
    raise Unproven("Could not confirm idle bake and four stable map files within 100s")


def execute(row):
    if row in {73, 86, 127}:
        return (yield from shader(row))
    if row == 18:
        return (yield from marker())
    if row == 75:
        return (yield from uv())
    if row == 78:
        return (yield from bake())
    return {59: nd, 83: edgeflow, 130: gear, 132: spiral, 138: measure}[row]()
