"""Public CLI regression tests. Run with BLENDER_EXE for the optional saved-scene test."""

from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts/blskill_cli.py"
ORBIT = ROOT.parent / "studio-toolkit/examples/Orbit.blend"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, value):
    path.write_text(json.dumps(value), encoding="utf-8")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Workflow(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.root = self.work / "تصميم تجريبي"

    def call(self, *args, code=None):
        result = subprocess.run(
            [sys.executable, "-B", str(CLI), *map(str, args)],
            capture_output=True,
            encoding="utf-8",
        )
        self.assertIn(result.returncode, (0, 1), result.stderr)
        body = json.loads(result.stdout)
        self.assertEqual(result.returncode, int(bool(code)), body)
        self.assertEqual(body["ok"], not code, body)
        if code:
            self.assertIn(code, [d["code"] for d in body["diagnostics"]], body)
        return body["result"]

    def job(self, *args, code=None):
        return self.call(*args, "--project", self.root, code=code)

    def make(self, *args):
        self.call(
            "project", "init", "--workspace", self.work, "--name", self.root.name, *args
        )
        self.job("plan", "create")

    def test_dictionary(self):
        records = read(ROOT / "data/provenance.json")["indices"]
        self.assertEqual(len(records), 11)
        for row in records.values():
            path = ROOT / row["path"]
            self.assertEqual(sha(path), row["sha256"])
            table = read(path)
            self.assertEqual(
                len(table.get("operators", table.get("symbols", {}))), row["count"]
            )
        self.assertEqual(sum(row["count"] for row in records.values()), 5804)
        match = self.call(
            "api", "--symbol", "bpy.ops.mesh.primitive_cube_add", "--parameter", "size"
        )["matches"][0]
        self.assertEqual(match["details"]["property"]["unit"], "LENGTH")
        self.assertEqual(
            self.call("api", "--search", "فتحة جدار", "--limit", "1")["matches"][0][
                "toolkit_row"
            ],
            58,
        )

    def test_general_guide(self):
        self.assertEqual(self.call("guide", "إضاءة منتج")["workflow"], "scene")
        self.assertEqual(
            self.call("api", "--search", "مصباح", "--limit", "1")["matches"][0][
                "symbol"
            ],
            "bpy.ops.object.light_add",
        )
        data = read(ROOT / "data/provenance.json")
        keys = set()
        for row in data["indices"].values():
            db = read(ROOT / row["path"])
            keys.update(db.get("symbols", db.get("operators", {})))
        for item in read(ROOT / "workflows/scene/capabilities.json")["capabilities"]:
            self.assertLessEqual(set(item["symbols"]), keys)

    def test_brief_order_and_lock(self):
        self.make("--example", "halo")
        brief = self.job("brief")
        self.assertEqual(brief["deliverable"], "form")
        self.assertNotIn("portrait", json.dumps(brief))
        self.job("stage", "build", "studio", code="DEPENDENCY")
        self.job("stage", "accept", "form", "--note", "x", code="STAGE_STALE")
        self.job("qa", code="STAGES_INCOMPLETE")
        lock = self.root / ".blskill/write.lock"
        lock.touch()
        self.job("component", "sync", code="BUSY")
        self.assertTrue(lock.exists())

    def test_replan_and_source_preservation(self):
        self.make("--example", "halo")
        old = self.root / "src/scene_model/components/lamp.py"
        checksum = sha(old)
        self.assertEqual(self.job("component", "sync")["created"], [])
        draft = self.root / "execution_draft.json"
        data = read(draft)
        data["stages"][0]["validation"].append("Check ring width")
        save(draft, data)
        self.job("status", code="PLAN_STALE")
        self.job("plan", "create", code="PLAN_EXISTS")
        self.job("plan", "create", "--replace")
        self.assertEqual(len(list(self.root.glob(".blskill/archive/*/state.json"))), 1)
        self.assertEqual(sha(old), checksum)
        data["stages"][0]["depends_on"] = ["studio"]
        save(draft, data)
        self.job("plan", "create", "--replace", code="STAGE_DEPENDENCY")

    def test_v4_attachment(self):
        self.root.mkdir()
        save(self.root / "studio.json", {"version": 4, "seed": 9})
        recipe = ORBIT.with_name("metro.json")
        self.job("project", "attach", "--recipe", recipe)
        self.assertEqual(len(self.job("plan", "create")["stages"]), 8)
        self.assertEqual(read(self.root / "studio.json")["seed"], 9)
        self.assertTrue((self.root / "src/scene_model/components/plant_2.py").is_file())
        self.job("project", "attach", "--recipe", recipe, code="COLLISION")

    def test_portable_name_and_recipe(self):
        for name in ["nul", "../path", "con", ""]:
            self.call(
                "project",
                "init",
                "--workspace",
                self.work,
                "--name",
                name,
                code="PROJECT_NAME",
            )
        recipe = self.work / "recipe.json"
        save(recipe, [{"op": "unsupported"}])
        self.call(
            "project",
            "init",
            "--workspace",
            self.work,
            "--name",
            self.root.name,
            "--recipe",
            recipe,
            code="BAD_RECIPE",
        )
        self.assertFalse(self.root.exists())

    def test_import_excludes_state(self):
        self.make("--from-project", ROOT / "examples/supermarket_v2")
        self.assertEqual(self.job("status")["next_stage"], "shell")
        self.assertFalse(any((self.root / "output/blend/stages").iterdir()))

    @unittest.skipUnless(
        os.environ.get("BLENDER_EXE"), "Set BLENDER_EXE to exercise background Blender"
    )
    def test_base_roundtrip_and_stale_build(self):
        base = self.work / "base.blend"
        base.write_bytes(ORBIT.read_bytes())
        recipe = self.work / "shot.json"
        save(recipe, [{"op": "camera", "args": {"name": "Extra Camera"}}])
        self.make("--base", base, "--recipe", recipe)
        result = self.job("stage", "build", "camera")
        self.assertGreater(result["objects"], 2)
        self.assertEqual(sha(ORBIT), sha(base))
        self.job("stage", "validate", "camera")
        self.assertEqual(self.job("status")["stages"]["camera"], "validated")
        config = self.root / ".blskill/state.json"
        state = read(config)
        bad = read(config)
        del bad["stages"]["camera"]["stage_camera_validate"]
        save(config, bad)
        self.assertEqual(self.job("status")["stages"]["camera"], "stale")
        save(config, state)
        base.write_bytes(b"new saved version")
        self.assertEqual(self.job("status")["stages"]["camera"], "stale")


if __name__ == "__main__":
    unittest.main(verbosity=2)
