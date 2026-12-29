"""Small checks for Blender 5.2, one probe per disposable factory scene.
Only run trusted local extensions and Python packages. No code download.
"""

from importlib import import_module
from math import isclose, pi
from pathlib import Path
from tempfile import TemporaryDirectory
import zipfile


def _check(test, reason):
    if not test:
        raise ValueError(reason)


def _done(status):
    _check("FINISHED" in status, f"Operator failed or is still running: {status!r}")


def _addon(name):
    """Enable an installed extension temporarily, never write preferences."""
    import addon_utils

    module = (
        name
        if name in {"rigify", "sverchok", "animation_nodes", "BlenderGIS"}
        else "bl_ext.blender_org." + name
    )
    if (
        module.startswith("bl_ext.blender_org.")
        and addon_utils.check(module.replace("blender_org", "user_default"))[1]
    ):
        module = module.replace("blender_org", "user_default")
    if not addon_utils.check(module)[1]:
        if not addon_utils.enable(module, default_set=True):
            raise ModuleNotFoundError(f"{module} absent or failed to register")
    return module


def _cube():
    import bpy

    _check(
        bpy.app.background and not bpy.data.filepath,
        "Requires a fresh background process",
    )
    _done(bpy.ops.mesh.primitive_cube_add(size=2))
    return bpy.context.object


def _verts(obj):
    import bpy

    bpy.context.view_layer.update()
    ev = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    try:
        mesh = ev.to_mesh()
        if not mesh:
            return 0
        return len(mesh.vertices)
    finally:
        ev.to_mesh_clear()


def _created(op, **kwargs):
    import bpy

    before = set(bpy.data.objects.keys())
    _done(op(**kwargs))
    meshes = [
        o
        for o in bpy.data.objects
        if o.name not in before and o.type in {"MESH", "CURVE", "SURFACE"}
    ]
    count = sum(_verts(o) for o in meshes)
    _check(
        count > 2 and max(max(o.dimensions) for o in meshes) > 0,
        "No new geometry with measurable dimensions",
    )
    return f"{len(meshes)} new objects, {count} evaluated vertices"


def _nodes():
    import bpy

    tree = bpy.data.node_groups.new("StudyGrid", "GeometryNodeTree")
    tree.interface.new_socket(
        name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"
    )
    density = tree.interface.new_socket(
        name="Columns", in_out="INPUT", socket_type="NodeSocketInt"
    )
    density.default_value = 3
    inp = tree.nodes.new("NodeGroupInput")
    out = tree.nodes.new("NodeGroupOutput")
    grid = tree.nodes.new("GeometryNodeMeshGrid")
    grid.inputs["Vertices Y"].default_value = 2
    tree.links.new(inp.outputs["Columns"], grid.inputs["Vertices X"])
    tree.links.new(grid.outputs["Mesh"], out.inputs["Geometry"])
    return tree, density.identifier


def geometry_nodes():
    obj = _cube()
    group, key = _nodes()
    mod = obj.modifiers.new("Grid", "NODES")
    mod.node_group = group
    a = _verts(obj)
    if hasattr(mod, "properties"):
        getattr(mod.properties.inputs, key).value = 7
    else:
        mod[key] = 7
    obj.update_tag()
    b = _verts(obj)
    _check((a, b) == (6, 14), f"Unexpected dimensions: {a} -> {b}")
    return f"Grid vertices {a} -> {b}"


def armature():
    import bpy

    obj = _cube()
    _done(bpy.ops.object.armature_add())
    rig = bpy.context.object
    bone = rig.pose.bones[0]
    group = obj.vertex_groups.new(name=bone.name)
    group.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
    obj.modifiers.new("Bind", "ARMATURE").object = rig

    def sample():
        bpy.context.view_layer.update()
        return (
            obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
            .data.vertices[0]
            .co.copy()
        )

    origin = sample()
    bone.location.x += 1.0
    moved = (sample() - origin).length
    _check(abs(moved - 1) < 1e-5, f"Expected vertex movement of 1, got {moved}")
    return f"Bound vertex moved by {moved:.4f} units"


def rigify():
    import bpy

    _addon("rigify")
    _done(bpy.ops.object.armature_human_metarig_add())
    meta = bpy.context.object
    initial = len(meta.data.bones)
    _done(bpy.ops.pose.rigify_generate())
    rigs = [o for o in bpy.context.scene.objects if o.type == "ARMATURE" and o != meta]
    _check(
        any(
            len(o.data.bones) > initial
            and any(b.name.startswith("DEF-") for b in o.data.bones)
            for o in rigs
        ),
        "Missing generated rig or deform bones",
    )
    return (
        f"Meta bones {initial}, generated bones {max(len(o.data.bones) for o in rigs)}"
    )


def drivers():
    import bpy

    source, target = _cube(), _cube()
    curve = target.driver_add("rotation_euler", 2)
    driver = curve.driver
    var = driver.variables.new()
    var.type, var.name = "SINGLE_PROP", "distance"
    var.targets[0].id = source
    var.targets[0].data_path = "location[0]"
    driver.expression = "distance*0.5"
    for value in (1, 4):
        source.location.x = value
        bpy.context.view_layer.update()
        obj = target.evaluated_get(bpy.context.evaluated_depsgraph_get())
        _check(
            abs(obj.rotation_euler.z - value * 0.5) < 1e-5, "Incorrect driver response"
        )
    return "Source X 1 and 4 -> Z rotation 0.5 and 2 radians"


def constraints():
    import bpy

    obj = _cube()
    limit = obj.constraints.new("LIMIT_LOCATION")
    limit.owner_space = "WORLD"
    limit.use_max_x, limit.max_x = True, 2
    for value, expected in ((4, 2), (1, 1)):
        obj.location.x = value
        bpy.context.view_layer.update()
        _check(
            abs(obj.matrix_world.translation.x - expected) < 1e-5, "Limit not enforced"
        )
    return "World X capped at 2, free below cap"


def actions():
    import bpy

    obj = _cube()
    anim = obj.animation_data_create()
    action = bpy.data.actions.new("Distance")
    slot = action.slots.new(id_type="OBJECT", name=obj.name)
    anim.action = action
    anim.action_slot = slot
    for frame in (1, 18):
        obj.location.z = frame * 0.25
        _check(
            obj.keyframe_insert("location", index=2, frame=frame),
            "Could not insert keyframe",
        )
    bag = action.layers[0].strips[0].channelbag(slot)
    _check(
        len(bag.fcurves) == 1 and len(bag.fcurves[0].keyframe_points) == 2,
        "Wrong channel or key count",
    )
    for frame in (1, 18):
        bpy.context.scene.frame_set(frame)
        _check(abs(obj.location.z - frame * 0.25) < 1e-5, "Slot playback mismatch")
    return "Two keys on one location Z slot, both endpoints checked"


def shader_nodes():
    import bpy

    mat = bpy.data.materials.new("Concrete")
    if not mat.node_tree:
        mat.use_nodes = True
    tree = mat.node_tree
    bsdf = next(node for node in tree.nodes if node.type == "BSDF_PRINCIPLED")
    noise = tree.nodes.new("ShaderNodeTexNoise")
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    tree.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    tree.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    out = tree.get_output_node("ALL")
    current = out
    for socket, upstream in [("Surface", bsdf), ("Base Color", ramp), ("Fac", noise)]:
        link = current.inputs[socket].links[0]
        _check(
            link.from_node == upstream and link.is_valid, "Disconnected material graph"
        )
        current = link.from_node
    _cube().data.materials.append(mat)
    return "Noise to ramp to base color to surface, graph check only"


PROBES = {
    "Geometry Nodes": geometry_nodes,
    "Shader Nodes": shader_nodes,
    "Armature": armature,
    "Rigify": rigify,
    "Drivers": drivers,
    "Constraints": constraints,
    "Actions (Slotted Actions)": actions,
}


def networkx():
    import networkx as nx

    graph = nx.grid_2d_graph(4, 3)
    graph.remove_nodes_from([(2, 0), (2, 1)])
    path = nx.shortest_path(graph, (0, 0), (3, 0))
    _check(len(path) == 8 and (2, 2) in path, "Expected seven steps through the gap")
    return "Route length 7 via the only gap"


def geopandas():
    import geopandas as gpd
    from shapely.geometry import box

    squares = gpd.GeoSeries([box(0, 0, 2, 2), box(1, 1, 3, 3)], crs="EPSG:3857")
    area = squares.to_crs(epsg=4326).to_crs(epsg=3857).union_all().area
    _check(isclose(area, 7, abs_tol=0.0001), "Unexpected area on projection round trip")
    return f"Projected area {area:.3f}"


def _osm():
    return """<osm version="0.6" generator="synthetic">
    <bounds minlat="49.999" minlon="9.999" maxlat="50.002" maxlon="10.002" />
    <node id="1" lat="50.000" lon="10.000"/>
    <node id="2" lat="50.000" lon="10.001"/>
    <node id="3" lat="50.001" lon="10.001"/>
    <node id="4" lat="50.001" lon="10.000"/>
    <way id="10"><nd ref="1"/><nd ref="2"/><tag k="highway" v="residential"/></way>
    <way id="11"><nd ref="1"/><nd ref="2"/><nd ref="3"/><nd ref="4"/><nd ref="1"/>
    <tag k="building" v="yes"/><tag k="height" v="8"/></way></osm>"""


def osmnx():
    import osmnx as ox

    with TemporaryDirectory() as d:
        path = Path(d) / "roads.osm"
        path.write_text(_osm(), encoding="utf-8")
        graph = ox.graph_from_xml(path, simplify=False, retain_all=True)
        _check(
            graph.has_edge(1, 2) and 60 < graph[1][2][0]["length"] < 80,
            "Missing street or wrong units",
        )
        return f"Offline local XML, {graph.number_of_nodes()} nodes and a measured road"


def blendergis():
    import bpy

    _addon("BlenderGIS")
    with TemporaryDirectory() as d:
        path = Path(d) / "buildings.osm"
        path.write_text(_osm(), encoding="utf-8")
        return _created(bpy.ops.importgis.osm_file, filepath=str(path))


def pillow():
    from PIL import Image

    image = Image.new("RGB", (4, 2), (23, 12, 4))
    converted = image.convert("RGBA")
    _check(
        converted.size == (4, 2) and converted.getpixel((1, 0)) == (23, 12, 4, 255),
        "RGBA conversion failed",
    )
    return "Synthetic 4x2 RGB values and opaque alpha verified"


def opencv():
    import cv2
    import numpy as np

    field = np.zeros((64, 64), np.uint8)
    field[16:48, 16:48] = 255
    edges = cv2.Canny(field, 50, 150)
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    _check(
        len(contours) == 1 and 900 < cv2.contourArea(contours[0]) < 1100,
        "Incorrect contour",
    )
    return f"One contour with area {cv2.contourArea(contours[0]):.2f}"


def skimage():
    import numpy as np
    from skimage.measure import marching_cubes

    field = np.zeros((12, 12, 12), dtype=np.float32)
    field[2:10, 2:10, 2:10] = 1
    verts, faces, _, _ = marching_cubes(field, level=0.5)
    _check(
        len(faces) > 0
        and np.allclose(verts.min(axis=0), 1.5)
        and np.allclose(verts.max(axis=0), 9.5),
        "Isosurface boundaries wrong",
    )
    return f"Surface bounds verified, {len(faces)} triangles"


def build123d():
    from build123d import Box, Cylinder

    part = Box(4, 3, 1) - Cylinder(0.5, 2)
    _check(isclose(part.volume, 12 - pi / 4, abs_tol=1e-5), "Hole or volume incorrect")
    return f"Volume after drilling {part.volume:.4f}"


def ocp():
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeSphere
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
    from OCP.GProp import GProp_GProps
    from OCP.BRepGProp import BRepGProp
    from OCP.gp import gp_Pnt

    shape = BRepPrimAPI_MakeBox(2, 2, 2).Shape()
    inner = BRepPrimAPI_MakeSphere(gp_Pnt(1, 1, 1), 0.5).Shape()
    result = BRepAlgoAPI_Cut(shape, inner).Shape()
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(result, props)
    _check(isclose(props.Mass(), 8 - pi / 6, abs_tol=1e-5), "BRep volume mismatch")
    return f"Box minus sphere volume {props.Mass():.4f}"


def sapling():
    import bpy

    _addon("sapling_tree_gen")
    return _created(
        bpy.ops.curve.tree_add,
        do_update=True,
        bevel=True,
        prune=False,
        showLeaves=True,
        leafShape="hex",
        seed=3,
    )


def treegen():
    import bpy

    _addon("generate_tree_plugin")
    return _created(bpy.ops.treegen.generate)


def mtree():
    import bpy

    _addon("modular_tree")
    return _created(
        bpy.ops.mtree.quick_generate, seed=7, preset="OAK", add_leaves=False
    )


def archimesh():
    import bpy

    _addon("archimesh")
    evidence = []
    for part in ("room", "door", "window", "stairs", "shelves", "column"):
        result = _created(getattr(bpy.ops.mesh, "archimesh_" + part))
        evidence.append(f"{part} {result}")
    return ", ".join(evidence)


def bolt():
    import bpy

    _addon("boltfactory")
    return _created(
        bpy.ops.mesh.bolt_add, bf_Model_Type="bf_Model_Bolt", bf_Head_Type="bf_Head_Hex"
    )


def surface():
    import bpy

    _addon("surfacepsycho")
    return _created(
        bpy.ops.object.sp_add_nurbs_patch, degree_u=3, degree_v=3, u_count=2, v_count=2
    )


def tissue():
    import bpy

    _addon("tissue")
    base = _cube()
    _done(bpy.ops.mesh.primitive_cone_add(vertices=6, location=(0, 0, 4)))
    comp = bpy.context.object
    return _created(
        bpy.ops.object.tissue_tessellate, generator=base.name, component=comp.name
    )


def cloudrig():
    import bpy

    _addon("cloudrig")
    _done(bpy.ops.object.cloudrig_metarig_add(metarig_name="META-Cloud_Human"))
    meta = bpy.context.object
    initial = len(meta.data.bones)
    _done(bpy.ops.pose.cloudrig_generate(focus_generated=False))
    count = max(
        (
            len(o.data.bones)
            for o in bpy.data.objects
            if o.type == "ARMATURE" and o != meta
        ),
        default=0,
    )
    _check(count > initial, "No new rig larger than metarig")
    return f"CloudRig metarig {initial}, generated rig {count}"


def mpfb():
    mpfb_module = _addon("mpfb")
    human = import_module(mpfb_module + ".services.humanservice").HumanService
    target = import_module(mpfb_module + ".services.targetservice").TargetService
    body = human.create_human(
        macro_detail_dict=target.get_default_macro_info_dict(), feet_on_ground=True
    )
    rig = human.add_builtin_rig(body, "game_engine", import_weights=True)
    _check(
        len(body.data.vertices) and len(body.vertex_groups) and len(rig.data.bones),
        "Missing body, groups or rig",
    )
    return f"Human {len(body.data.vertices)} vertices, {len(rig.data.bones)} bones"


PROBES.update(
    {
        "NetworkX": networkx,
        "GeoPandas": geopandas,
        "OSMnx": osmnx,
        "BlenderGIS": blendergis,
        "Pillow": pillow,
        "OpenCV": opencv,
        "scikit-image": skimage,
        "build123d": build123d,
        "OCP (OpenCascade)": ocp,
        "Sapling Tree Gen": sapling,
        "Generate Tree Plugin": treegen,
        "Modular Tree (MTree)": mtree,
        "Archimesh": archimesh,
        "BoltFactory": bolt,
        "Surface Psycho": surface,
        "Tissue": tissue,
        "CloudRig": cloudrig,
        "MPFB": mpfb,
    }
)


def sverchok():
    import bpy

    _addon("sverchok")
    from sverchok.core.tasks import tasks

    before = set(bpy.data.objects.keys())
    tree = bpy.data.node_groups.new("StudyBox", "SverchCustomTreeType")
    source = tree.nodes.new("SvBoxNodeMk2")
    viewer = tree.nodes.new("SvMeshViewer")
    for idx in (0, 2):
        tree.links.new(source.outputs[idx], viewer.inputs[idx])
    tree.force_update()
    for _ in range(200):
        if not tasks:
            break
        tasks.run()
    _check(not tasks, "Evaluation did not complete")
    boxes = [
        o
        for o in bpy.data.objects
        if o.name not in before and o.type == "MESH" and len(o.data.vertices) == 8
    ]
    _check(boxes, "Viewer did not create an eight-vertex mesh")
    return "Viewer produced a new mesh with 8 vertices"


def ntp():
    import bpy

    _addon("node_to_python")
    tree, _ = _nodes()
    scene = bpy.context.scene
    scene.ntp_geometry_node_group_slots.add().node_tree = tree
    opts = scene.ntp_options
    with TemporaryDirectory() as folder:
        opts.dir_path, opts.mode, opts.name = folder, "ADDON", "study_nodes"
        _done(bpy.ops.ntp.export())
        sources = [p.read_bytes() for p in Path(folder).rglob("*.py")]
        for archive in Path(folder).rglob("*.zip"):
            with zipfile.ZipFile(archive) as z:
                sources.extend(
                    z.read(item) for item in z.namelist() if item.endswith(".py")
                )
        _check(
            any(b"GeometryNodeMeshGrid" in s for s in sources), "No exported grid node"
        )
        return f"Exported grid in {len(sources)} Python file(s), no code executed"


def sketch():
    import bpy

    addon = _addon("CAD_Sketcher")
    solver = import_module(addon + ".curve_solver")
    context = bpy.context
    entities = context.scene.sketcher.entities
    entities.ensure_origin_elements(context)
    plane = entities.add_sketch(entities.origin_plane_XY)
    vertices = [
        entities.add_point_2d(p, plane)
        for p in ((0.0, 0.0), (3.0, 0.0), (3.0, 2.0), (0.0, 2.0))
    ]
    lines = [
        entities.add_line_2d(start, end, plane)
        for start, end in zip(vertices, vertices[1:] + vertices[:1])
    ]
    _check(
        all(lines)
        and solver.solve_system(context, plane)
        and plane.solver_state == "OKAY",
        "Sketch solve failed",
    )
    return "Four unconstrained segments, solver OKAY"


def pdt():
    import bpy
    import bmesh

    _addon("precision_drawing_tools_pdt")
    cube = _cube()
    _done(bpy.ops.object.mode_set(mode="EDIT"))
    _done(bpy.ops.mesh.select_all(action="DESELECT"))
    bm = bmesh.from_edit_mesh(cube.data)
    bm.verts.ensure_lookup_table()
    bm.verts[0].select = True
    bmesh.update_edit_mesh(cube.data)
    options = bpy.context.scene.pdt_pg
    options.operation = "MV"
    options.cartesian_coords = (3.0, 0.0, 0.0)
    _done(bpy.ops.pdt.absolute())
    _done(bpy.ops.object.mode_set(mode="OBJECT"))
    _check(
        all(abs(a - b) < 1e-5 for a, b in zip(cube.data.vertices[0].co, (3, 0, 0))),
        "Point not moved",
    )
    return "One selected vertex moved to (3,0,0)"


def animation_nodes():
    import bpy

    _addon("animation_nodes")
    from animation_nodes import tree_info, update

    obj = bpy.data.objects.new("TestCylinder", bpy.data.meshes.new("TestCylinder"))
    bpy.context.scene.collection.objects.link(obj)
    tree = bpy.data.node_groups.new("StudyCylinder", "an_AnimationNodeTree")
    source = tree.nodes.new("an_CylinderMeshNode")
    target = tree.nodes.new("an_MeshObjectOutputNode")
    source.inputs["Resolution"].value = 16
    target.inputs["Object"].object = obj
    target.inputs["Mesh"].isUsed = True
    tree.links.new(source.outputs["Mesh"], target.inputs["Mesh"])
    tree_info.update()
    update.updateEverything()
    tree.execute()
    _check(len(obj.data.vertices) == 32, "Expected two rings of 16 vertices")
    return "Animation Nodes generated two rings of 16 vertices"


def texture_pipeline():
    import bpy

    _addon("texture_pipeline_studio")
    cube = _cube()
    name = "TestLinen"
    material = bpy.data.materials.new(name)
    if not material.node_tree:
        material.use_nodes = True
    cube.data.materials.append(material)
    channels = ("BaseColor", "Normal", "Roughness", "Metallic")
    with TemporaryDirectory() as temp:
        folder = Path(temp) / "4k"
        folder.mkdir()
        for channel in channels:
            image = bpy.data.images.new(name + "_" + channel, width=8, height=8)
            image.file_format = "PNG"
            image.filepath_raw = str(folder / (image.name + ".png"))
            image.save()
        bpy.context.scene.tps_settings.root_path = temp
        _done(bpy.ops.tps.run())
        nodes = [
            n for n in material.node_tree.nodes if n.type == "TEX_IMAGE" and n.image
        ]
        for channel in channels:
            _check(
                any(
                    channel in n.image.name and n.outputs["Color"].is_linked
                    for n in nodes
                ),
                f"Missing connected image for {channel}",
            )
        return "Four synthetic local PBR files connected to the active material"


def bonsai():
    import bpy

    _addon("bonsai")
    from ifcopenshell.api import (
        project,
        root,
        unit,
        context,
        aggregate,
        geometry,
        spatial,
    )

    model = project.create_file(version="IFC4")
    parent = root.create_entity(model, ifc_class="IfcProject", name="Test")
    unit.assign_unit(model)
    ctx = context.add_context(model, context_type="Model")
    body = context.add_context(
        model,
        context_type="Model",
        context_identifier="Body",
        target_view="MODEL_VIEW",
        parent=ctx,
    )
    for name in ("IfcSite", "IfcBuilding", "IfcBuildingStorey"):
        container = root.create_entity(model, ifc_class=name, name=name)
        aggregate.assign_object(model, relating_object=parent, products=[container])
        parent = container
    wall = root.create_entity(model, ifc_class="IfcWall", name="StudyWall")
    shape = geometry.add_wall_representation(
        model, context=body, length=4, height=2, thickness=0.25
    )
    geometry.assign_representation(model, product=wall, representation=shape)
    spatial.assign_container(model, relating_structure=container, products=[wall])
    with TemporaryDirectory() as tmp:
        path = str(Path(tmp) / "study.ifc")
        model.write(path)
        _done(bpy.ops.bim.load_project(filepath=path))
        bpy.context.view_layer.update()
        walls = [
            o for o in bpy.data.objects if o.type == "MESH" and "StudyWall" in o.name
        ]
        _check(len(walls) == 1, "Expected a unique wall")
        dims = sorted(walls[0].dimensions)
        _check(
            all(abs(a - b) < 0.001 for a, b in zip(dims, (0.25, 2, 4))),
            f"Wrong IFC size {dims}",
        )
        return "One wall imported with correct dimensions (4 x 2 x 0.25 m)"


PROBES.update(
    {
        "Sverchok": sverchok,
        "Node To Python": ntp,
        "CAD Sketcher": sketch,
        "PDT (Precision Drawing Tools)": pdt,
        "Animation Nodes": animation_nodes,
        "Texture Pipeline Studio": texture_pipeline,
        "Bonsai BIM": bonsai,
    }
)
