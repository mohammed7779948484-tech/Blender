"""Portable acceptance tests. No network, user config changes or extra dependencies."""

import ast, collections, json, os, re, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "studio-setup/scripts"
TOOLKIT = ROOT / "studio-toolkit"
sys.path.insert(0, str(TOOLKIT / "scripts"))
from catalogue import rows


class Bundle(unittest.TestCase):
    def call(self, script, *args, ok=True, env=None):
        p = subprocess.run(
            [sys.executable, "-B", str(script), *map(str, args)],
            env=env,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
        )
        self.assertEqual(p.returncode == 0, ok, p.stderr[:500])
        return p.stdout

    def test_inventory(self):
        names = [p.parent.name for p in ROOT.glob("*/SKILL.md")]
        self.assertEqual(len(names), 44)
        self.assertEqual(sum(name.startswith("blender-") for name in names), 28)
        for name in names:
            content = (ROOT / name / "SKILL.md").read_text("utf-8")
            self.assertTrue(content.startswith("---"))
            self.assertIn("name: " + name + "\n", content)
            self.assertIn("description:", content)
            self.assertTrue((ROOT / name / "agents/openai.yaml").exists())
            if name not in (
                "studio-workflow",
                "studio-toolkit",
                "studio-mcp",
                "studio-setup",
                "staged-production-director",
            ):
                self.assertTrue((ROOT / name / "LICENSE").exists())
        tools = json.loads(
            self.call(ROOT / "blender-core/scripts/run_in_blender.py", "--list")
        )["tools"]
        self.assertEqual(len(tools), 45)

    def test_files(self):
        for p in ROOT.rglob("*.py"):
            ast.parse(p.read_text("utf-8-sig"), filename=str(p))
        for p in ROOT.rglob("*.json"):
            json.loads(p.read_text("utf-8-sig"))
        for p in ROOT.rglob("*.md"):
            for dest in re.findall(r"\]\(([^ )#]+)", p.read_text("utf-8")):
                if ":" not in dest:
                    self.assertTrue((p.parent / dest).exists(), (p, dest))

    def test_catalogue(self):
        entries = rows()
        self.assertEqual(len({r["row"] for r in entries}), 171)
        self.assertEqual(len({r["name"].casefold() for r in entries}), 171)
        self.assertEqual(
            collections.Counter(r["route"] for r in entries),
            dict(
                background=104, ui=11, external=14, hold=19, candidate=10, reference=13
            ),
        )
        report = json.loads(
            (TOOLKIT / "references/validation.json").read_text("utf-8")
        )["results"]
        self.assertEqual({r["row"] for r in entries}, {r["row"] for r in report})
        self.assertEqual(sum(r["status"] == "passed" for r in report), 90)
        self.assertEqual(
            len(
                json.loads(
                    self.call(TOOLKIT / "scripts/search.py", "--route", "candidate")
                )
            ),
            10,
        )
        self.call(TOOLKIT / "scripts/search.py", "--passed", ok=False)
        self.call(TOOLKIT / "scripts/install.py", "94", ok=False)
        self.call(TOOLKIT / "scripts/install.py", "210")
        self.call(TOOLKIT / "scripts/ui/verify.py", "--all")

    def test_project(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "Studio Project"
            self.call(SCRIPTS / "project.py", root, "--agent-notes")
            file = root / "studio.json"
            file.write_text('{"seed":7}')
            self.call(SCRIPTS / "project.py", root, "--agent-notes")
            self.assertEqual(json.loads(file.read_text()), {"seed": 7})
            self.assertTrue((root / "src/vehicles").is_dir())
            self.assertTrue((root / "briefs/shot.md").is_file())
            self.assertTrue((root / "briefs/review-log.md").is_file())
            self.assertTrue(
                (root / "CLAUDE.md").is_file() and (root / "AGENTS.md").is_file()
            )

    @unittest.skipUnless(
        os.getenv("BLENDER_EXE"), "Optional Blender checks need BLENDER_EXE"
    )
    def test_protect_source(self):
        with tempfile.TemporaryDirectory() as d:
            file = Path(d) / "keep.blend"
            file.write_bytes(b"protected")
            self.call(
                TOOLKIT / "scripts/execute.py",
                TOOLKIT / "examples/metro.json",
                "--out",
                file,
                ok=False,
            )
            self.assertEqual(file.read_bytes(), b"protected")
            cmd = [
                os.environ["BLENDER_EXE"],
                "--factory-startup",
                "--disable-autoexec",
                "-b",
                str(TOOLKIT / "examples/Orbit.blend"),
                "--python-exit-code",
                "1",
                "-P",
                str(TOOLKIT / "tests/metro_check.py"),
            ]
            subprocess.run(cmd, check=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
