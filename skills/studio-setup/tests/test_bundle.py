"""Portable acceptance tests. No network, user config changes or extra dependencies."""

import ast, collections, json, os, re, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "studio-setup/scripts"
TOOLKIT = ROOT / "studio-toolkit"
sys.path.insert(0, str(TOOLKIT / "scripts"))
from catalogue import rows

ARTISTIC = {
    "archviz",
    "camera-cinematography",
    "environment-artist",
    "lighting",
    "lookdev",
    "prop-artist",
    "realistic-style",
    "scene-assembly",
    "set-dressing",
    "staged-production-director",
    "vegetation-artist",
    "vehicle-artist",
}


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
                "studio-toolkit",
                "studio-projects",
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
            "studio-projects",
            "studio-toolkit",
            "studio-mcp",
            "staged-production-director",
            "blender-core",
        ):
            self.assertIn(f"skills/{skill}/SKILL.md", agents)
            self.assertIn(skill, manifest["skills"])
        self.assertIn("skills/staged-production-director/references/routing.md", agents)

    def test_director_routing(self):
        director = "staged-production-director"
        paths = (
            ROOT.parent / "AGENTS.md",
            ROOT.parent / "CLAUDE.md",
            ROOT / "studio-setup/assets/project-instructions.md",
            ROOT / "blender-core/SKILL.md",
        )
        for path in paths:
            self.assertIn(director, path.read_text("utf-8").split("## ")[0], path)
        manifest = json.loads(
            (ROOT / "studio-setup/references/distribution.json").read_text("utf-8")
        )
        routing = (ROOT / director / "references/routing.md").read_text("utf-8")
        self.assertCountEqual(
            manifest["skills"], [p.parent.name for p in ROOT.glob("*/SKILL.md")]
        )
        for skill in manifest["skills"]:
            self.assertRegex(routing, rf"(?<![\w-]){re.escape(skill)}(?![\w-])")
        pipeline = (ROOT / director / "references/pipeline.md").read_text("utf-8")
        self.assertEqual(
            re.findall(r"^\| (\d+)\. ", pipeline, re.M),
            [str(step) for step in range(1, 13)],
        )

    def test_director_examples_and_techniques(self):
        refs = ROOT / "staged-production-director/references"
        groups = (refs / "patterns.md").read_text("utf-8").split("\n## ")[1:]
        # Keep each shot pattern independently addressable, including untested ideas.
        minimums = {
            "documentary": 3,
            "case-file-series": 7,
            "astronaut-and-puppet": 3,
            "ui-widgets": 4,
            "maps-and-data": 6,
            "product-and-brand": 6,
            "archive-and-history": 5,
            "worlds-and-metaphors": 7,
        }
        for recipe, minimum in minimums.items():
            matches = [group for group in groups if f"(recipes-{recipe}.md)" in group]
            self.assertEqual(len(matches), 1, recipe)
            labels = re.findall(r"^- \*\*(.+?)\*\*", matches[0], re.M)
            self.assertGreaterEqual(len(set(labels)), minimum, recipe)
        briefs = (refs / "motion-briefs.md").read_text("utf-8")
        self.assertEqual(len(re.findall(r"^## ", briefs, re.M)), 12)
        terms = (refs / "terms.md").read_text("utf-8")
        example = terms.split("\n## ")[1]
        for technique in (
            "Noise Displacement",
            "PBR Materials",
            "Normal Maps",
            "Planar Reflections",
            "GPU Instancing",
            "Raycast Suspension",
            "Inverse Kinematics",
            "Cloth Simulation",
            "GPU Particles",
            "Volumetric Clouds",
            "Fractal Lightning",
            "Voronoi Fracture",
        ):
            self.assertIn(technique, example)
        glossary = (refs / "production-language.md").read_text("utf-8")
        # A smooth camera transition needs both velocity and acceleration checks.
        for term in ("C¹ Continuity", "C² Continuity"):
            self.assertIn(term, glossary)

    def test_english_studio_material(self):
        # User projects, query aliases and multilingual fixtures stay out of this check.
        paths = [ROOT.parent / name for name in ("README.md", "AGENTS.md", "CLAUDE.md")]
        for pattern in ("**/*.md", "**/*.html", "*/agents/openai.yaml"):
            paths.extend(ROOT.glob(pattern))
        paths.extend((TOOLKIT / "catalog").glob("*.json"))
        paths.append(TOOLKIT / "references/validation.json")
        for path in paths:
            content = path.read_text("utf-8")
            self.assertIsNone(re.search(r"[\u0600-\u06ff]", content), path)
            self.assertNotIn("%BLOCK", content, path)
        for path in (
            ROOT / "studio-setup/references/start.html",
            TOOLKIT / "references/catalogue.html",
        ):
            page = path.read_text("utf-8")
            self.assertIn('lang="en"', page)
            for dest in re.findall(r'(?:href|src)="([^"]+)"', page):
                if ":" not in dest and not dest.startswith("#"):
                    self.assertTrue((path.parent / dest).is_file(), (path, dest))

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

    def test_arabic_paths_on_legacy_code_page(self):
        with tempfile.TemporaryDirectory() as d:
            home = Path(d) / "محمد"
            env = dict(
                os.environ,
                PYTHONIOENCODING="cp1252",
                HOME=str(home),
                USERPROFILE=str(home),
                STUDIO_HOME=str(home / "state"),
            )
            shown = self.call(SCRIPTS / "project.py", "كرسي", env=env)
            self.assertIn("كرسي", shown)
            shown = self.call(
                *(SCRIPTS / "manage.py", "Uninstall", "--agent", "Both"),
                *("--skip-mcp", "--dry-run"),
                env=env,
            )
            self.assertIn("محمد", shown)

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
        search = TOOLKIT / "scripts/search.py"
        trees = json.loads(self.call(search, "tree"))
        self.assertTrue(any(row[0] == 72 for row in trees))
        self.assertEqual(trees, json.loads(self.call(search, "أشجار")))
        self.assertEqual(trees, json.loads(self.call(search, "الأشجار")))
        mixed = json.loads(self.call(search, "أشجار Sapling"))
        self.assertEqual([row[0] for row in mixed], [72])
        self.assertEqual(len({r["row"] for r in entries}), 164)
        self.assertEqual(len({r["name"].casefold() for r in entries}), 164)
        self.assertEqual(
            collections.Counter(r["route"] for r in entries),
            dict(
                background=104, ui=11, external=14, hold=17, candidate=10, reference=8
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
        self.assertTrue(all(r["access"] == "no-charge" for r in entries))
        for retired in (88, 93, 94, 95, 97, 158, 162):
            self.assertEqual(json.loads(self.call(search, str(retired))), [])
            self.call(TOOLKIT / "scripts/install.py", str(retired), ok=False)
        self.call(TOOLKIT / "scripts/install.py", "96", ok=False)
        self.call(TOOLKIT / "scripts/install.py", "210")
        self.call(TOOLKIT / "scripts/ui/verify.py", "--all")

    def test_task_queries(self):
        search = TOOLKIT / "scripts/search.py"

        def find(query, *args):
            return [r[0] for r in json.loads(self.call(search, query, *args))]

        # Ordinary briefs must reach the tool that performs the work.
        for query, row in {
            "scatter trees": 72,
            "product lighting": 210,
            "walk cycle": 17,
            "دورة مشي": 17,
            "vehicle": 201,
            "car rig": 201,
            "glass bottle": 11,
            "زجاج": 11,
            "create a building facade": 205,
        }.items():
            self.assertIn(row, find(query)[:8], query)
        self.assertEqual(find("tree")[:3], [71, 72, 98])
        self.assertEqual(find("scatter trees", "--route", "hold"), [])
        self.assertEqual(find("zeppelin"), [])

    def test_skill_references(self):
        """Guides may name only bundled skills, including outside Markdown links."""
        names = {p.parent.name for p in ROOT.glob("*/SKILL.md")}
        other = {
            "mifblender-mcp",
            "nvidia-smi",
            "query-docs",
            "reference-image-match",
            "resolve-library-id",
        }
        # Names used by the source packs for skills this studio does not include.
        absent = re.compile(
            r"(?<![\w/-])(?:asset-optimization|blender-director|character-artist"
            r"|cloth-sim|collision-proxy|creature-artist|export-pipeline"
            r"|geometry-nodes|(?:psx-)?horror-style|lod-pipeline"
            r"|lowpoly-style|procedural-modeling|qa-review|stylized-style"
            r"|uv-workflow|visual-console-eras)(?![\w-])"
        )
        for path in ROOT.rglob("*.md"):
            content = path.read_text("utf-8")
            used = set(re.findall(r"`([a-z]+(?:-[a-z]+)+)`", content))
            used |= set(re.findall(r"\b([a-z]+(?:-[a-z]+)+) skill\b", content))
            self.assertLessEqual(used, names | other, path)
            # Artistic guidance also names skills in tables and diagrams.
            if path.relative_to(ROOT).parts[0] in ARTISTIC:
                self.assertIsNone(absent.search(content), path)

    def test_reference_catalogue(self):
        refs = TOOLKIT / "references"
        with tempfile.TemporaryDirectory() as d:
            page = Path(d) / "catalogue.html"
            self.call(
                TOOLKIT / "scripts/report.py",
                "--report",
                refs / "validation.json",
                "--title",
                "Reference run on Linux with Blender 5.2.6 LTS. Recheck on your device.",
                "--out",
                page,
            )
            rendered = page.read_text("utf-8")
            self.assertEqual(rendered, (refs / page.name).read_text("utf-8"))
            self.assertEqual(rendered.count("<details "), len(rows()))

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
