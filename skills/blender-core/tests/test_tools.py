"""Load every headless tool in Blender and run a short edit, check and export."""

from concurrent.futures import ThreadPoolExecutor
import json, os, re, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch

SKILLS = Path(__file__).resolve().parents[2]
RUNNER = SKILLS / "blender-core/scripts/run_in_blender.py"
RUNNER_FLAGS = {"--help", "--require-pass"}
# An empty scene with one 18% gray sphere resting on the ground.
GRAY_SPHERE = """
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, location=(0, 0, 0.5))
gray = bpy.context.object
gray.name = "Gray"
material = bpy.data.materials.new("Gray")
shader = next(n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
shader.inputs["Base Color"].default_value = (0.18, 0.18, 0.18, 1)
shader.inputs["Roughness"].default_value = 0.6
gray.data.materials.append(material)
"""


def run(*args):
    p = subprocess.run(
        [sys.executable, "-B", str(RUNNER), *map(str, args)],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=180,
    )
    lines = [line for line in p.stdout.splitlines() if line.startswith("{")]
    return p, json.loads(lines[-1]) if lines else {}


@unittest.skipUnless(os.getenv("BLENDER_EXE"), "Blender checks need BLENDER_EXE")
class Tools(unittest.TestCase):
    def test_every_tool_loads(self):
        names = sorted(run("--list")[1]["tools"])
        self.assertEqual(len(names), 45)
        options = {}
        with ThreadPoolExecutor(3) as pool:
            results = pool.map(lambda name: run("--tool", name, "--", "--help"), names)
            for name, (p, result) in zip(names, results):
                with self.subTest(tool=name):
                    self.assertEqual(p.returncode, 0, p.stdout[-500:] + p.stderr[-500:])
                    self.assertTrue(result.get("ok"))
                    options[name] = set(result["options"]) | RUNNER_FLAGS
        # Commands in the guides must use options that the tools accept.
        command = re.compile(rf"\b({'|'.join(names)})(?: --)? (--?[a-z][^\n`]*)")
        checked = 0
        for path in SKILLS.rglob("*.md"):
            for name, tail in command.findall(path.read_text("utf-8")):
                flags = set(re.findall(r"(?<!\S)--[a-z][a-z-]*", tail))
                self.assertLessEqual(flags, options[name], (path, name))
                checked += 1
        self.assertGreater(checked, 100)

    def test_neutral_rig_exposes_middle_gray(self):
        with tempfile.TemporaryDirectory() as d:
            image = Path(d, "gray.exr").as_posix()
            scripts = (SKILLS / "blender-lighting-lookdev/scripts").as_posix()
            measure = f"""
import sys
sys.path.insert(0, {scripts!r})
import turntable
scene = bpy.context.scene
assert "other_lights" not in turntable.run(objects=["Gray"], backdrop=True, frames=1)
scene.render.engine = "CYCLES"
scene.cycles.samples = 16
scene.render.resolution_x = scene.render.resolution_y = 60
scene.render.image_settings.file_format = "OPEN_EXR"
scene.render.filepath = {image!r}
bpy.ops.render.render(write_still=True)
pixels = bpy.data.images.load({image!r}).pixels[:]
center = [pixels[4 * (60 * y + x)] for y in range(27, 33) for x in range(27, 33)]
print("GRAY", sum(center) / len(center))
lamp = bpy.data.objects.new("Old sun", bpy.data.lights.new("Old sun", "SUN"))
scene.collection.objects.link(lamp)
assert turntable.run(objects=["Gray"], frames=1)["other_lights"] == ["Old sun"]
"""
            p, _ = run("--expr", GRAY_SPHERE + measure)
        self.assertEqual(p.returncode, 0, p.stdout[-800:] + p.stderr[-800:])
        value = float(re.search(r"GRAY ([0-9.]+)", p.stdout)[1])
        self.assertTrue(0.15 < value < 0.27, value)

    def test_printed_text_survives_legacy_code_page(self):
        with patch.dict(os.environ, PYTHONIOENCODING="cp1252"):
            p, _ = run("--expr", "print('كرسي')")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("كرسي", p.stdout)

    def test_edit_check_and_export(self):
        with tempfile.TemporaryDirectory() as d:
            source, mapped = Path(d, "source.blend"), Path(d, "mapped.blend")
            exported = Path(d, "asset.glb")
            build = (
                "import bpy\n"
                "bpy.ops.wm.read_factory_settings(use_empty=True)\n"
                "bpy.ops.mesh.primitive_cube_add(location=(0, 0, 1))\n"
                "cube = bpy.context.object\n"
                "cube.name = 'Asset'\n"
                "cube.data.materials.append(bpy.data.materials.new('Paint'))\n"
                f"bpy.ops.wm.save_as_mainfile(filepath={str(source)!r})\n"
            )
            p, _ = run("--expr", build)
            self.assertTrue(source.is_file(), p.stdout + p.stderr)
            args = ("--objects", "Asset")
            p, _ = run(
                *("--blend", source, "--tool", "uv_pack", "--"),
                *(*args, "--method", "smart", "--save", mapped),
            )
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            p, check = run(
                *("--blend", mapped, "--tool", "qa_check", "--require-pass", "--"),
                *(*args, "--profile", "game"),
            )
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertEqual(check["objects"]["Asset"]["tris"], 12)
            p, _ = run(
                *("--blend", mapped, "--tool", "export_asset", "--"),
                *(*args, "--out", exported),
            )
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertEqual(exported.read_bytes()[:4], b"glTF")


if __name__ == "__main__":
    unittest.main(verbosity=2)
