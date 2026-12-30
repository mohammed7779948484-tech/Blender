"""Load every headless tool in Blender and run a short edit, check and export."""

from concurrent.futures import ThreadPoolExecutor
import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch

RUNNER = Path(__file__).resolve().parents[1] / "scripts/run_in_blender.py"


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
        with ThreadPoolExecutor(3) as pool:
            results = pool.map(lambda name: run("--tool", name, "--", "--help"), names)
            for name, (p, result) in zip(names, results):
                with self.subTest(tool=name):
                    self.assertEqual(p.returncode, 0, p.stdout[-500:] + p.stderr[-500:])
                    self.assertTrue(result.get("ok"))
                    self.assertIn("options", result)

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
