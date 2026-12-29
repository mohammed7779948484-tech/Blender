"""Small integration probes. Only run in a new factory process with a disposable scene."""

import bpy
import tempfile
import wave
from pathlib import Path

PROBES = {}


def test(name):
    def register(func):
        PROBES[name] = func
        return func

    return register


def proof(ok, message):
    if not ok:
        raise AssertionError(message)
    return message


def finished(result):
    proof(result == {"FINISHED"}, str(result))


def cube():
    ob = bpy.data.objects["Cube"]
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    return ob


def advance(end):
    for f in range(1, end + 1):
        bpy.context.scene.frame_set(f)


@test("Rigid Body")
def rigid():
    ob = cube()
    ob.location.z = 3
    finished(bpy.ops.rigidbody.object_add())
    advance(14)
    z = ob.matrix_world.translation.z
    return proof(z < 2.8, f"z changed 3 -> {z:.4f}")


@test("Cloth")
def cloth():
    ob = cube()
    initial = ob.data.vertices[0].co.z
    ob.modifiers.new("Fabric", "CLOTH")
    advance(12)
    z = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices[0].co.z
    return proof(z < initial - 0.02, f"cloth vertex {initial:.4f} to z={z:.4f}")


@test("Particle System")
def particles():
    ob = cube()
    finished(bpy.ops.object.particle_system_add())
    s = ob.particle_systems[-1].settings
    s.count = 16
    s.frame_start = s.frame_end = 1
    advance(3)
    count = len(
        ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        .particle_systems[-1]
        .particles
    )
    return proof(count == 16, f"particles={count}")


@test("Cell Fracture")
def fracture():
    cube()
    before = set(bpy.data.objects)
    finished(bpy.ops.object.add_fracture_cell_objects(source_limit=8))
    count = sum(
        o.type == "MESH" and len(o.data.polygons) > 0
        for o in set(bpy.data.objects) - before
    )
    return proof(count >= 2, f"shards={count}")


def render(engine):
    s = bpy.context.scene
    s.render.engine = engine
    s.render.resolution_x = s.render.resolution_y = 64
    if engine == "CYCLES":
        s.cycles.samples = 2
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "frame.png"
        s.render.filepath = str(path)
        finished(bpy.ops.render.render(write_still=True))
        im = bpy.data.images.load(str(path))
        lo, hi = min(im.pixels[::4]), max(im.pixels[::4])
        bpy.data.images.remove(im)
        return proof(hi - lo > 0.03, f"{engine}, red range={hi - lo:.3f}")


PROBES["Cycles"] = lambda: render("CYCLES")
PROBES["Eevee"] = lambda: render("BLENDER_EEVEE")


@test("freestyle")
def freestyle():
    bpy.context.scene.render.use_freestyle = True
    return render("CYCLES")


@test("Compositor")
def compositor():
    s = bpy.context.scene
    s.compositing_node_group = t = bpy.data.node_groups.new(
        "Check", "CompositorNodeTree"
    )
    t.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    r = t.nodes.new("CompositorNodeRLayers")
    inv = t.nodes.new("CompositorNodeInvert")
    o = t.nodes.new("NodeGroupOutput")
    t.links.new(r.outputs["Image"], inv.inputs["Color"])
    t.links.new(inv.outputs["Color"], o.inputs[0])
    s.render.use_compositing = True
    return proof(len(t.links) == 2, "2 links, inverted " + render("CYCLES"))


@test("Add Camera Rigs")
def rigs():
    prev = set(bpy.data.objects)
    finished(bpy.ops.object.build_camera_rig(mode="DOLLY"))
    return proof(
        any(o.type == "CAMERA" and o.parent for o in set(bpy.data.objects) - prev),
        "parented Dolly camera",
    )


@test("AutoCam Free")
def auto():
    c = bpy.context.scene.camera
    bpy.context.view_layer.objects.active = c
    c.select_set(True)
    c.keyframe_insert("location", frame=1)
    c.location.x += 2
    c.keyframe_insert("location", frame=12)
    finished(bpy.ops.autocam.camera_to_curve("EXEC_DEFAULT"))
    return proof(
        any(o.type == "CURVE" and len(o.data.splines) for o in bpy.data.objects),
        "animated camera path converted",
    )


def roundtrip(ext, export, load, **kw):
    cube()
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / ("unit." + ext)
        finished(export(filepath=str(path), **kw))
        before = set(bpy.data.objects)
        finished(load(filepath=str(path)))
        meshes = [o for o in set(bpy.data.objects) - before if o.type == "MESH"]
        return proof(
            path.stat().st_size > 0 and any(len(o.data.vertices) >= 8 for o in meshes),
            f"{ext} meshes reimported={len(meshes)}",
        )


PROBES["glTF Import/Export"] = lambda: roundtrip(
    "glb",
    bpy.ops.export_scene.gltf,
    bpy.ops.import_scene.gltf,
    export_format="GLB",
    use_selection=True,
)
PROBES["FBX Import/Export"] = lambda: roundtrip(
    "fbx", bpy.ops.export_scene.fbx, bpy.ops.import_scene.fbx, use_selection=True
)
PROBES["3MF Import/Export"] = lambda: roundtrip(
    "3mf", bpy.ops.export_mesh.threemf, bpy.ops.import_mesh.threemf
)


@test("ezdxf")
def dxf():
    import ezdxf

    doc = ezdxf.new()
    doc.modelspace().add_lwpolyline([(0, 0), (2, 0), (2, 3)])
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "l.dxf"
        doc.saveas(str(path))
        shape = next(iter(ezdxf.readfile(str(path)).modelspace()))
        return proof(
            len(shape) == 3 and tuple(shape[2][:2]) == (2, 3), "DXF L shape roundtrip"
        )


@test("meshio")
def vtu():
    import meshio

    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "triangle.vtu"
        meshio.Mesh(
            [[0.0, 0.0, 0.0], [1, 0, 0], [0, 1, 0]], [("triangle", [[0, 1, 2]])]
        ).write(path)
        m = meshio.read(path)
        return proof(
            m.cells_dict["triangle"].tolist() == [[0, 1, 2]], "VTU triangle roundtrip"
        )


@test("NumPy")
def vertices():
    import numpy as np

    v = cube().data.vertices
    a = np.empty(3 * len(v), dtype="float32")
    v.foreach_get("co", a)
    a[::3] += 2
    v.foreach_set("co", a)
    return proof(min(x.co.x for x in v) == 1, "8 vertices moved by 2")


@test("SciPy")
def hull():
    from scipy.spatial import ConvexHull

    h = ConvexHull([tuple(v.co) for v in cube().data.vertices])
    return proof(abs(h.volume - 8) < 1e-6, f"hull volume={h.volume}")


@test("PyMeshLab")
def decimate():
    import pymeshlab as ml
    import numpy as np

    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3)
    me = bpy.context.object.data
    ms = ml.MeshSet()
    ms.add_mesh(
        ml.Mesh(
            np.array([tuple(v.co) for v in me.vertices]),
            np.array([tuple(p.vertices) for p in me.polygons]),
        )
    )
    ms.meshing_decimation_quadric_edge_collapse(targetfacenum=120)
    n = ms.current_mesh().face_number()
    return proof(0 < n < len(me.polygons), f"decimated {len(me.polygons)} to {n}")


@test("SymPy")
def symbol():
    import sympy as sp

    x = sp.symbols("x")
    return proof(sp.diff(x**3, x).subs(x, 2) == 12, "derivative 3x² evaluated at 2")


@test("PyVista")
def sphere():
    import pyvista as pv

    n = pv.Sphere().triangulate().n_cells
    return proof(n > 10, f"sphere cells={n}")


@test("VTK")
def vtk_shape():
    import vtk

    s = vtk.vtkSphereSource()
    s.Update()
    n = s.GetOutput().GetNumberOfPoints()
    return proof(n > 0, f"points={n}")


@test("TetGen")
def tetra():
    import tetgen, pyvista

    t = tetgen.TetGen(pyvista.Sphere(theta_resolution=8, phi_resolution=8))
    cells = t.tetrahedralize(order=1)[1]
    return proof(len(cells) > 0 and cells.shape[1] == 4, f"tetrahedra={len(cells)}")


@test("Rtree")
def index():
    from rtree.index import Index

    i = Index()
    i.insert(7, (0, 0, 1, 2))
    return proof(
        list(i.intersection((0, 0, 1, 1))) == [7]
        and not list(i.intersection((3, 4, 5, 6))),
        "one hit and one miss",
    )


def silence(path):
    with wave.open(str(path), "wb") as w:
        w.setparams((1, 2, 16000, 16000, "NONE", "NONE"))
        w.writeframes(bytes(32000))


@test("aud")
def duration():
    import aud

    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "silence.wav"
        silence(p)
        n = aud.Sound.file(str(p)).data().shape[0]
        return proof(n == 16000, f"aud samples={n}")


@test("SoundFile")
def sf():
    import soundfile

    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "silent.wav"
        silence(p)
        samples, rate = soundfile.read(str(p))
        return proof(len(samples) == rate == 16000, "read 16000 silent samples")


@test("Video Sequencer")
def vse():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "silent.wav"
        silence(p)
        o = bpy.context.scene.sequence_editor_create().strips.new_sound(
            "Silence", str(p), 1, 1
        )
        n = o.frame_final_duration
        return proof(n == 24, f"VSE audio strip={n} frames")


@test("Grease Pencil")
def gp():
    g = bpy.data.grease_pencils.new("Strokes")
    f = g.layers.new("Layer").frames.new(1)
    f.drawing.add_strokes([12])
    p = f.drawing.strokes[0].points
    for i, pt in enumerate(p):
        pt.position = (i, 0, 0)
    return proof(len(p) == 12 and p[-1].position.x == 11, "12 points")


@test("Pydantic")
def schema():
    from pydantic import BaseModel, Field, ValidationError

    class Item(BaseModel):
        size: float = Field(gt=0)

    Item(size=1)
    try:
        Item(size=-1)
    except ValidationError:
        return "valid size accepted, invalid size rejected"
    raise AssertionError("negative size accepted")


@test("Requests")
def requests_check():
    import requests

    r = requests.Request("GET", "https://example.org/", params={"frame": 3}).prepare()
    return proof(r.url.endswith("?frame=3"), "prepared offline GET, no network")


@test("Asset Libraries")
def lib():
    o = cube()
    o.asset_mark()
    with tempfile.TemporaryDirectory() as d:
        p = str(Path(d) / "asset.blend")
        bpy.data.libraries.write(p, {o})
        with bpy.data.libraries.load(p, assets_only=True) as (src, dst):
            return proof(o.name in src.objects, "asset found by name in saved library")


@test("Mantaflow")
def fluid_setup():
    ob = cube()
    domain = ob.modifiers.new("Gas", "FLUID")
    domain.fluid_type = "DOMAIN"
    bpy.context.view_layer.update()
    settings = domain.domain_settings
    settings.resolution_max = 16
    settings.cache_directory = tempfile.gettempdir()
    settings.cache_type = "MODULAR"
    return proof(
        settings.domain_type == "GAS" and settings.resolution_max == 16,
        "Gas domain configured at 16, bake not tested",
    )


@test("ONNX Runtime")
def runtime():
    import onnxruntime, onnx, numpy as np
    from onnx import helper as h

    def var(name):
        return h.make_tensor_value_info(name, onnx.TensorProto.FLOAT, [2])

    graph = h.make_graph(
        [h.make_node("Abs", ["x"], ["y"])], "Check", [var("x")], [var("y")]
    )
    model = h.make_model(graph, opset_imports=[h.make_opsetid("", 13)], ir_version=8)
    session = onnxruntime.InferenceSession(
        model.SerializeToString(), providers=["CPUExecutionProvider"]
    )
    y = session.run(None, {"x": np.array([-2, 3], np.float32)})[0]
    return proof(np.allclose(y, [2, 3]), "CPU absolute values " + str(y))


@test("3D Print Toolbox")
def solid():
    cube()
    finished(bpy.ops.mesh.print3d_check_solid())
    return "solid inspection completed on a closed cube"


@test("STEP Importer")
def step():
    from build123d import Box, export_step

    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "block.step"
        export_step(Box(2, 3, 4), str(path))
        prior = set(bpy.data.objects)
        finished(bpy.ops.import_scene.step(filepath=str(path)))
        return proof(
            any(
                o.type == "MESH" and len(o.data.polygons) >= 6
                for o in set(bpy.data.objects) - prior
            ),
            "box STEP -> mesh",
        )
