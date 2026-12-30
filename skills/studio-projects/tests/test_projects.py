"""Offline checks for source integrity, installation boundaries and test evidence."""

import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import evidence
import report
import projects
import runtime
import snapshots


RETIRED = {14, 32, 61, 62, 82, 84, 88}


class Projects(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.temp = Path(tmp.name)
        env = patch.dict(os.environ, STUDIO_HOME=str(self.temp / "state"))
        env.start()
        self.addCleanup(env.stop)
        self.rows = projects.catalogue()

    def cli(self, *args, fail=False, toolkit=False):
        script = (
            ROOT.parent / "studio-toolkit/scripts/search.py"
            if toolkit
            else ROOT / "scripts/projects.py"
        )
        proc = subprocess.run(
            [sys.executable, "-B", str(script), *args],
            capture_output=True,
            encoding="utf-8",
        )
        self.assertEqual(proc.returncode != 0, fail, proc.stderr + proc.stdout[:200])
        return json.loads(proc.stdout)

    def test_task_queries(self):
        def ids(query):
            return [r["id"] for r in self.cli("find", query)]

        self.assertIn("P042", ids("building facade"))
        self.assertEqual(ids("building"), ids("مبنى"))
        self.assertEqual(ids("water simulation"), ids("محاكاة الماء"))
        # Short words match whole words, so car is neither card nor carson-katri.
        self.assertEqual(ids("car"), [])
        partial = self.cli("find", "stylized trees zeppelin")
        self.assertEqual(partial[0]["id"], "P052")
        self.assertEqual(partial[0]["unmatched"], ["zeppelin"])
        self.assertNotIn("unmatched", self.cli("find", "stylized trees")[0])
        self.assertEqual(ids("zeppelin"), [])
        self.assertEqual(self.cli("find", "building", "--level", "failed"), [])

    def test_inventory_and_evidence(self):
        self.assertEqual(
            [r["id"] for r in self.rows],
            [f"P{i:03}" for i in range(1, 92) if i not in RETIRED],
        )
        self.assertEqual(len(set(p["repo"].lower() for p in self.rows)), 84)
        self.assertEqual(len({p["probe"] for p in self.rows}), 84)
        self.assertEqual(
            {
                str(p.relative_to(ROOT).as_posix())
                for p in (ROOT / "probes").glob("*.py")
            },
            {p["probe"] for p in self.rows},
        )
        observations = json.loads(
            (ROOT / "references/observations.json").read_text("utf-8")
        )["results"]
        self.assertEqual(len(observations), len(self.rows))
        for p, r in zip(self.rows, observations):
            for key in ("id", "probe", "rev", "runtime"):
                self.assertEqual(r[key], p[key])
            for key in (
                "entry",
                "setup",
                "use",
                "result",
                "limits",
                "license",
                "check",
                "fallback",
                "tags",
            ):
                self.assertTrue(p[key].strip(), (key, p["id"]))
            self.assertRegex(p["repo"], r"^[\w.-]+/[\w.-]+$")
            self.assertRegex(p["rev"], r"^[a-f0-9]{40}$")
            self.assertRegex(p["sha256"], r"^[a-f0-9]{64}$")
            self.assertTrue(p["files"] > 0 and p["size"] > 0)
            script = (ROOT / p["probe"]).read_bytes().replace(b"\r\n", b"\n")
            self.assertEqual(hashlib.sha256(script).hexdigest(), r["probe_sha256"])
            self.assertEqual(p["level"], r["reference_level"])
            self.assertIn(p["level"], ("functional", "partial", "failed"))
            self.assertEqual(p["level"] == "failed", r["status"] == "failed")
            self.assertEqual(bool(r["evidence"]), r["status"] == "passed")
            if p.get("package"):
                asset = p["package"]
                self.assertTrue(
                    asset["url"].startswith(
                        f"https://github.com/{p['repo']}/releases/download/"
                    )
                )
                self.assertRegex(asset["sha256"], r"^[a-f0-9]{64}$")
                if asset["installable"]:
                    self.assertTrue(asset["extension"] and asset["version"])
            if p["guide_count"]:
                self.assertTrue(p["guidance"])
                self.assertEqual(p["guide_count"], len(projects.guides(p, "")))
        self.assertEqual(evidence.render(self.rows), evidence.TARGET.read_text("utf-8"))

    def test_only_approved_records_are_available(self):
        full = json.loads((ROOT / "catalog/projects.json").read_text("utf-8"))
        self.assertEqual(self.rows, full)
        indexed = json.loads((ROOT / "catalog/guides.json").read_text("utf-8"))
        self.assertEqual(set(indexed), {r["id"] for r in self.rows if r["guide_count"]})
        for i in RETIRED:
            with self.assertRaises(ValueError):
                projects.select(self.rows, str(i))
        for operation in ("show", "guides", "test", "prepare", "package", "install"):
            self.cli(operation, "P062", fail=True)
        self.cli("P062", "--projects", "--details", toolkit=True, fail=True)
        self.assertFalse(snapshots.cache().exists())
        self.assertIn("file-based OSM", self.cli("test", "46")["local_scope"])
        self.assertTrue(all(r["access"] == "no-charge" for r in full))
        with patch.object(
            Path, "read_text", return_value='[{}, {"access": "unknown"}]'
        ):
            self.assertEqual(projects.catalogue(), [])

    def test_browser_matches_catalogue(self):
        self.assertEqual(report.TARGET.read_text("utf-8"), report.render(self.rows))
        self.assertEqual(report.render(self.rows).count("<details "), 84)

    def test_routes(self):
        found = self.cli("محاكاة السوائل", "--projects", toolkit=True)
        self.assertIn("P063", [p["id"] for p in found])
        self.assertEqual(
            self.cli("P042", "--projects", "--details", toolkit=True)["toolkit"], 202
        )
        self.assertEqual(self.cli("show", "nodebpy")["id"], "P001")
        self.assertEqual(self.cli("find", "63")[0]["id"], "P063")
        self.assertEqual(
            self.cli("show", "no-such-project", fail=True)["status"], "failed"
        )
        self.assertTrue(all(p["gpu"] for p in self.cli("find", "--gpu")))
        self.assertIn(
            "skills/nodebpy/SKILL.md",
            [g["path"] for g in self.cli("guides", "1", "nodebpy")],
        )
        self.cli("read-guide", "1", "../README.md", fail=True)

    def test_offline_documentation_routes(self):
        matches = self.cli("find", "--context7")
        self.assertEqual(len(matches), 13)
        self.assertEqual(
            {m["id"] for m in matches if m["context7"]["evidence"] == "docs"},
            {"P001", "P079"},
        )
        for m in matches:
            self.assertEqual(m["context7"]["library_id"], "/" + m["repo"].lower())
            self.assertTrue(m["context7"]["topic"])
        self.assertEqual(self.cli("find", "P063", "--context7"), [])
        self.assertIsNone(self.cli("docs", "P063")["context7"])
        self.assertEqual(self.cli("docs", "nodebpy")["context7"]["version"], "530.0.3")
        self.assertEqual(self.cli("docs", "79")["context7"]["version"], "1.7.0")
        self.cli("docs", "P062", fail=True)
        wrong = dict(self.rows[0], context7={"library_id": "/unrelated/repo"})
        with self.assertRaises(ValueError):
            projects.documentation(wrong)
        self.assertFalse(snapshots.cache().exists())

    def test_plans_are_inert(self):
        for command in ["prepare", "package", "install", "test"]:
            self.assertEqual(self.cli(command, "P063")["status"], "plan")
        self.cli("test", "63", "--with-deps", fail=True)
        self.cli("test", "1", "--cuda", fail=True)
        self.cli("package", "P001", fail=True)
        self.assertFalse(snapshots.cache().parent.exists())

    def archive(self, *names):
        path = self.temp / "source.tar.gz"
        with tarfile.open(path, "w:gz") as tf:
            for name in names:
                member = tarfile.TarInfo(name)
                member.size = 3
                tf.addfile(member, io.BytesIO(b"abc"))
        return path

    def fixture(self):
        d = self.temp / "fixture"
        d.mkdir()
        (d / "file.py").write_text("abc", encoding="ascii")
        return dict(id="P999", rev="f" * 40, **snapshots.digest(d))

    def test_cache_integrity_and_reuse(self):
        item = self.fixture()
        path, status = snapshots.prepare(item, archive=self.archive("repo/file.py"))
        self.assertEqual(status, "prepared")
        self.assertEqual(snapshots.prepare(item), (path, "cached"))
        self.assertEqual(snapshots.prepare(item, source=path), (path, "existing"))
        file = path / "file.py"
        file.write_text("xyz", encoding="ascii")
        with self.assertRaises(ValueError):
            snapshots.prepare(item)
        self.assertEqual(file.read_bytes(), b"xyz")

    def test_failed_install_keeps_cache_clean(self):
        item = self.fixture()
        for name in (
            "repo/../escape",
            "repo/CON.txt",
            "repo/C:/device",
            "repo/dir\\test",
            "/absolute",
            "repo/.git/config",
            "repo/other",
        ):
            with self.assertRaises(ValueError):
                snapshots.prepare(item, archive=self.archive(name))
            self.assertFalse(snapshots.location(item).exists())
        self.assertFalse((self.temp / "escape").exists())
        with self.assertRaises(ValueError):
            snapshots.prepare(
                item, archive=self.archive("repo/file.py", "repo/File.py")
            )

    def test_release_archive(self):
        src = self.temp / "download.zip"
        src.write_bytes(b"abc")
        asset = dict(
            url="https://github.com/example/repo/releases/download/v1/test.zip",
            size=3,
            sha256=hashlib.sha256(b"abc").hexdigest(),
        )
        item = dict(id="P999", package=asset)
        dest = snapshots.package(item, src)
        self.assertEqual(dest, snapshots.package(item))
        dest.write_bytes(b"xyz")
        with self.assertRaises(ValueError):
            snapshots.package(item, src)
        self.assertEqual(dest.read_bytes(), b"xyz")

    def test_preserve_installed_versions(self):
        project = projects.select(self.rows, "P063")
        addon = self.temp / "st_flip"
        addon.mkdir()
        manifest = addon / "blender_manifest.toml"

        def detect(*args):
            return subprocess.CompletedProcess(
                args, 0, "STUDIO_REPOS " + json.dumps(dict(user_default=str(self.temp)))
            )

        with (
            patch.object(runtime, "blender", return_value="blender"),
            patch.object(runtime, "command", side_effect=detect),
            patch.object(runtime, "package", side_effect=AssertionError),
        ):
            for version in (project["package"]["version"], "other"):
                manifest.write_text(
                    f'id="st_flip"\nversion="{version}"', encoding="ascii"
                )
                args = projects.parser().parse_args(["install", "63", "--apply"])
                if version == "other":
                    with self.assertRaises(ValueError):
                        runtime.install(project, args)
                else:
                    self.assertEqual(
                        runtime.install(project, args)["status"], "existing"
                    )
                self.assertIn(version, manifest.read_text("ascii"))

    def test_probe_needs_success_marker_and_exit_code(self):
        item = projects.select(self.rows, "P021")
        args = projects.parser().parse_args(["test", "21"])
        for code, marker, status in [
            (0, "", "failed"),
            (1, "STUDIO_OK", "failed"),
            (0, "STUDIO_OK 42", "passed"),
        ]:
            result = subprocess.CompletedProcess(
                [], code, "STUDIO_HOST Python\n" + marker
            )
            with patch.object(runtime, "command", return_value=result):
                self.assertEqual(
                    runtime.launch(item, self.temp, args)["status"], status
                )

    def test_existing_reports_are_preserved(self):
        out = self.temp / "saved.json"
        out.write_bytes(b"private")
        self.cli("test", "63", "--out", str(out), "--apply", fail=True)
        self.assertEqual(out.read_bytes(), b"private")
        self.assertFalse(snapshots.cache().exists())


if __name__ == "__main__":
    unittest.main()
