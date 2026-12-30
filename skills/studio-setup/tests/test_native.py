"""Regression tests for the Studio workspace, optional reviews and local API search."""

from pathlib import Path
import tempfile, unittest, sys, subprocess, json, shutil

SKILLS = Path(__file__).resolve().parents[2]
API = SKILLS / "studio-toolkit/scripts/api.py"
DIRECTOR = SKILLS / "staged-production-director/scripts/review.py"
SETUP = SKILLS / "studio-setup/scripts/project.py"


class Native(unittest.TestCase):
    def command(self, *args, fail=False):
        result = subprocess.run(
            [sys.executable, "-B", *map(str, args)],
            capture_output=True,
            encoding="utf-8",
        )
        self.assertEqual(
            result.returncode != 0, fail, result.stderr + result.stdout[:200]
        )
        if not fail and args[0] != SETUP:
            return json.loads(result.stdout)

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.job = Path(temp.name) / "تجربة استوديو"
        self.command(SETUP, self.job, "--agent-notes")
        self.file = self.job / "briefs/continuity.json"
        self.data = json.loads(self.file.read_text(encoding="utf-8"))
        self.data.update(locked=["lens"], next_task="light", custom={"keep": 42})
        self.file.write_text(json.dumps(self.data), encoding="utf-8")
        for suffix, folder in [("blend", "scene"), ("png", "previews")]:
            shutil.copyfile(
                SKILLS / ("studio-toolkit/examples/Orbit." + suffix),
                self.job / folder / ("orbit." + suffix),
            )

    def review(self, *args, fail=False):
        return self.command(DIRECTOR, "--project", self.job, *args, fail=fail)

    def record(self, name, *extra, choice="accept", fail=False):
        return self.review(
            choice,
            name,
            "--scene",
            "scene/orbit.blend",
            "--proof",
            "previews/orbit.png",
            "--note",
            "test fixture",
            *extra,
            fail=fail,
        )

    def test_workspace_and_legacy_fields(self):
        skills = {p.parent.name for p in SKILLS.glob("*/SKILL.md")}
        manifest = json.loads(
            (SKILLS / "studio-setup/references/distribution.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(skills, set(manifest["skills"]))
        self.assertEqual(len(skills), 44)
        self.assertEqual(
            {name for name in skills if name.startswith("studio-")},
            {"studio-setup", "studio-projects", "studio-toolkit", "studio-mcp"},
        )
        self.record("shot")
        self.command(SETUP, self.job)
        after = json.loads(self.file.read_text(encoding="utf-8"))
        for k, v in self.data.items():
            self.assertEqual(after[k], v)
        self.assertEqual(
            {entry.name for entry in self.job.iterdir()},
            {
                "AGENTS.md",
                "CLAUDE.md",
                "studio.json",
                "src",
                "briefs",
                "references",
                "assets",
                "scene",
                "shots",
                "cache",
                "previews",
                "renders",
                "reports",
                "delivery",
            },
        )
        self.assertEqual(
            {entry.name for entry in (self.job / "src").iterdir() if entry.is_dir()},
            {
                "architecture",
                "props",
                "vehicles",
                "vegetation",
                "shading",
                "lighting",
                "traffic",
                "rigging",
                "camera",
                "compositing",
                "validation",
            },
        )

    def test_targeted_review(self):
        path = self.job / "src/props/fixture.py"
        path.write_text("v1", encoding="utf-8")
        self.record("props", "--track", "src/props/fixture.py")
        self.record("lighting", "--after", "props")
        self.record("camera")
        path.write_text("v2", encoding="utf-8")
        states = self.review("status")["accepted"]
        self.assertEqual(states["props"]["changed"], ["src/props/fixture.py"])
        self.assertTrue(states["camera"]["current"])
        self.assertEqual(states["lighting"]["check_first"], ["props"])
        self.record("bad", "--after", "lighting", fail=True)
        self.record("props", "--track", "src/props/fixture.py")
        self.assertFalse(self.review("status")["accepted"]["lighting"]["current"])
        self.record("lighting", "--after", "props")
        self.record("props", "--after", "lighting", fail=True)
        self.assertTrue(self.review("status")["accepted"]["lighting"]["current"])

    def test_decisions_and_proof(self):
        accepted = self.record("تصوير")
        self.record("تصوير", choice="reject")
        view = self.review("status")
        self.assertEqual(view["corrections"]["تصوير"], "test fixture")
        self.assertEqual(view["accepted"]["تصوير"]["revision"], accepted["id"])
        (self.job / "previews/orbit.png").write_bytes(b"edited")
        self.assertFalse(self.review("status")["accepted"]["تصوير"]["current"])

    def test_failures_preserve_ledger(self):
        before = self.file.read_bytes()
        self.record("outside", "--track", "../other.py", fail=True)
        self.record("empty", "--note", " ", fail=True)
        self.file.with_suffix(".review.lock").touch()
        self.record("busy", fail=True)
        self.assertEqual(self.file.read_bytes(), before)

    def test_api(self):
        counts = self.command(API, "--check")
        self.assertEqual(sum(counts.values()), 5804)
        self.assertEqual(len(counts), 11)
        detail = self.command(
            API, "--symbol", "bpy.ops.mesh.primitive_cube_add", "--parameter", "size"
        )
        self.assertEqual(detail["details"]["property"]["unit"], "LENGTH")
        for query in ("light source", "مصباح"):
            self.assertEqual(
                self.command(API, "--search", query)[0]["symbol"],
                "bpy.ops.object.light_add",
            )
        for query in ("instance objects on points", "توزيع عناصر على نقاط"):
            self.assertIn(
                "InstanceOnPoints",
                self.command(API, "--search", query, "--source", "geometry_nodes")[0][
                    "symbol"
                ],
            )
        for query in ("wall opening", "فتحة جدار"):
            rows = self.command(API, "--search", query)
            self.assertTrue(
                any(
                    r.get("toolkit_row") == 58 and r.get("local") == "unknown"
                    for r in rows
                )
            )
        self.command(API, "--symbol", "not.an.operator", fail=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
