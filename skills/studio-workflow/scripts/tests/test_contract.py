"""CLI contracts and offline API coverage; Blender acceptance runs via the same public CLI."""

import json
import subprocess
import tempfile
import sys
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[2] / "scripts/blskill_cli.py"


class ContractTests(unittest.TestCase):
    def cli(self, *args, ok=True):
        process = subprocess.run(
            [sys.executable, str(CLI), *map(str, args)],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(
            process.returncode, 0 if ok else 1, process.stderr + process.stdout
        )
        self.assertEqual(len(process.stdout.splitlines()), 1)
        payload = json.loads(process.stdout)
        self.assertEqual(set(payload), {"ok", "result", "diagnostics", "next_actions"})
        self.assertEqual(payload["ok"], ok)
        return payload

    def test_exact_api_and_discovery(self):
        for symbol, source in (
            ("bpy.ops.mesh.primitive_cube_add", "bpy_core"),
            ("bpy.ops.wm.save_as_mainfile", "bpy_core"),
            ("bpy.ops.render.render", "bpy_core"),
            ("bpy.types.Object.ray_cast", "bpy_core"),
            ("bmesh.ops.bevel", "bmesh"),
        ):
            match = self.cli("api", "--symbol", symbol)["result"]["matches"][0]
            self.assertEqual(match["source"], source)
            self.assertIn("details", match)
            self.assertIn("index_sha256", match["provenance"])
        self.assertEqual(
            self.cli("api", "--symbol", "mesh.add_beam")["result"]["matches"][0][
                "source"
            ],
            "extra_objects",
        )
        self.assertEqual(
            self.cli("api", "--search", "cut opening in wall")["result"]["matches"][0][
                "source"
            ],
            "bool_tool",
        )
        node = self.cli(
            "api",
            "--search",
            "instance objects on points",
            "--source",
            "geometry_nodes",
        )["result"]["matches"][0]
        self.assertIn("InstanceOnPoints", node["symbol"])
        self.assertEqual(
            self.cli("guide", "interior wall with door")["result"]["recommendations"][
                0
            ]["id"],
            "wall",
        )

    def test_dynamic_plan_schema_scaffold_state(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(
                self.cli(
                    "project", "init", "--name", "test_design", "--workspace", scratch
                )["result"]["project"]
            )
            spec = root / "model_spec.json"
            draft = root / "execution_draft.json"
            data = json.loads(spec.read_text())
            data["unknown_field"] = 42
            spec.write_text(json.dumps(data))
            self.assertEqual(
                self.cli("plan", "create", "--project", root, ok=False)["diagnostics"][
                    0
                ]["code"],
                "SCHEMA_UNKNOWN",
            )
            data.pop("unknown_field")
            data["openings"] = [
                {
                    "id": "entry",
                    "wall": "front",
                    "offset": 0,
                    "width": 99,
                    "height": 2.4,
                    "sill": 0,
                    "kind": "door",
                }
            ]
            spec.write_text(json.dumps(data))
            self.assertEqual(
                self.cli("plan", "create", "--project", root, ok=False)["diagnostics"][
                    0
                ]["code"],
                "SCHEMA_MIN_ITEMS",
            )
            data["elements"] = [
                {
                    "id": "custom_reception",
                    "capability": "project_specific_reception",
                    "description": "Custom reception desk",
                }
            ]
            spec.write_text(json.dumps(data))
            draft_data = {
                "schema_version": 1,
                "components": [
                    {
                        "id": "custom_reception",
                        "capability": "project_specific_reception",
                        "method": "project-authored",
                        "depends_on": [],
                        "expected_objects": ["Reception_Desk"],
                    }
                ],
                "stages": [
                    {
                        "id": "furnishing",
                        "depends_on": [],
                        "components": ["custom_reception"],
                        "method": "data solids",
                        "capability": "furniture",
                        "expected_objects": ["Reception_Desk"],
                        "validation": ["desk bounds"],
                        "preview": "top",
                    }
                ],
            }
            draft.write_text(json.dumps(draft_data))
            self.assertEqual(
                self.cli("plan", "create", "--project", root, ok=False)["diagnostics"][
                    0
                ]["code"],
                "OPENING_CONTAINMENT",
            )
            data["openings"][0]["width"] = 1.2
            spec.write_text(json.dumps(data))
            result = self.cli("plan", "create", "--project", root)["result"]
            self.assertEqual(result["stages"], ["furnishing"])
            first = self.cli("component", "sync", "--project", root)
            self.assertEqual(first["result"]["created"], ["custom_reception"])
            self.assertEqual(
                self.cli("component", "sync", "--project", root)["result"]["created"],
                [],
            )
            self.assertEqual(
                self.cli("status", "--project", root)["result"][
                    "components_in_progress"
                ]["custom_reception"],
                "scaffolded",
            )
            self.assertEqual(
                self.cli("plan", "create", "--project", root)["result"]["unchanged"],
                True,
            )
            data["name"] = "Changed office"
            spec.write_text(json.dumps(data))
            self.assertEqual(
                self.cli("stage", "build", "furnishing", "--project", root, ok=False)[
                    "diagnostics"
                ][0]["code"],
                "PLAN_STALE",
            )
            self.assertEqual(
                self.cli("plan", "create", "--project", root, ok=False)["diagnostics"][
                    0
                ]["code"],
                "PLAN_EXISTS",
            )
            self.cli("plan", "create", "--replace", "--project", root)
            self.assertEqual(
                self.cli("status", "--project", root)["result"][
                    "components_in_progress"
                ]["custom_reception"],
                "scaffolded",
            )
            self.assertEqual(
                self.cli("component", "sync", "--project", root)["result"]["existing"],
                ["custom_reception"],
            )
            self.assertNotIn(
                "completed_components",
                json.loads((root / ".blskill/state.json").read_text()),
            )


if __name__ == "__main__":
    unittest.main()
