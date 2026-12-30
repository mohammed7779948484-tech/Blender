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
        self.assertEqual(len(names), 43)
        self.assertEqual(sum(name.startswith("blender-") for name in names), 28)
        for name in names:
            content = (ROOT / name / "SKILL.md").read_text("utf-8")
            self.assertTrue(content.startswith("---"))
            self.assertIn("name: " + name + "\n", content)
            self.assertIn("description:", content)
            self.assertTrue((ROOT / name / "agents/openai.yaml").exists())
            if name not in (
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
        guides = [
            ROOT.parent / name for name in ("README.md", "AGENTS.md", "CLAUDE.md")
        ]
        for p in [*guides, *ROOT.rglob("*.md")]:
            for dest in re.findall(r"\]\(([^ )#]+)", p.read_text("utf-8")):
                if ":" not in dest:
                    self.assertTrue((p.parent / dest).exists(), (p, dest))

    def test_repository_entrypoints(self):
        repo = ROOT.parent
        agents = (repo / "AGENTS.md").read_text("utf-8")
        claude = (repo / "CLAUDE.md").read_text("utf-8")
        readme = (repo / "README.md").read_text("utf-8")
        self.assertIn("@AGENTS.md", claude.splitlines())
        self.assertIn("](AGENTS.md)", readme)
        self.assertIn("](CLAUDE.md)", readme)
        manifest = json.loads(
            (ROOT / "studio-setup/references/distribution.json").read_text("utf-8")
        )
        self.assertIn("v" + manifest["version"], readme)
        for skill in (
            "studio-setup",
            "studio-toolkit",
            "studio-mcp",
            "staged-production-director",
            "blender-core",
        ):
            self.assertIn(f"skills/{skill}/SKILL.md", agents)
            self.assertIn(skill, manifest["skills"])
        self.assertIn("skills/staged-production-director/references/routing.md", agents)

    def test_default_project_rules(self):
        template = (ROOT / "studio-setup/assets/project-instructions.md").read_bytes()
        self.assertIn(b"staged-production-director", template)
        self.assertIn(b"briefs/continuity.json", template)
        self.assertNotEqual(template, (ROOT.parent / "AGENTS.md").read_bytes())
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "منتج تجريبي"
            self.call(SCRIPTS / "project.py", root)
            for name in ("AGENTS.md", "CLAUDE.md"):
                self.assertEqual((root / name).read_bytes(), template)

    def test_preserve_custom_project_rules(self):
        for custom, missing in (("AGENTS.md", "CLAUDE.md"), ("CLAUDE.md", "AGENTS.md")):
            with self.subTest(custom=custom), tempfile.TemporaryDirectory() as d:
                root = Path(d) / "Existing project"
                self.call(SCRIPTS / "project.py", root, "--no-agent-notes")
                self.assertFalse((root / custom).exists())
                self.assertFalse((root / missing).exists())
                (root / custom).write_bytes(b"Project-specific instructions")
                self.call(SCRIPTS / "project.py", root)
                self.assertEqual(
                    (root / custom).read_bytes(), b"Project-specific instructions"
                )
                self.assertIn(
                    "staged-production-director", (root / missing).read_text("utf-8")
                )
                (root / missing).write_bytes(b"Another custom instruction")
                self.call(SCRIPTS / "project.py", root, "--agent-notes")
                self.assertEqual(
                    (root / missing).read_bytes(), b"Another custom instruction"
                )
                self.assertEqual(
                    (root / custom).read_bytes(), b"Project-specific instructions"
                )

    def test_catalogue(self):
        entries = rows()
        self.assertTrue(json.loads(self.call(TOOLKIT / "scripts/search.py", "أشجار")))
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
