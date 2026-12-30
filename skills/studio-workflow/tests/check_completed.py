"""Exercise stale-evidence detection against a disposable copy of a reviewed project."""

from pathlib import Path
import sys, json, subprocess, tempfile, shutil

cli = Path(__file__).resolve().parents[1] / "scripts/blskill_cli.py"


def check(source):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "check"
        shutil.copytree(source, root, symlinks=True)

        def status(error=None):
            p = subprocess.run(
                [sys.executable, "-B", str(cli), "status", "--project", str(root)],
                capture_output=True,
                encoding="utf-8",
            )
            data = json.loads(p.stdout)
            if error:
                assert not data["ok"] and data["diagnostics"][0]["code"] == error, data
                return {}
            assert data["ok"], data
            return data["result"]

        s = status()
        assert s["reviewed"], "Start with a reviewed project"
        plan = json.loads((root / ".blskill/plan.json").read_text(encoding="utf-8"))
        state = json.loads((root / ".blskill/state.json").read_text(encoding="utf-8"))
        first = plan["stages"][0]["id"]
        last = plan["stages"][-1]
        pkg = (
            "architecture_model"
            if s["workflow"] == "architecture_interior"
            else "scene_model"
        )

        def probe(path, key=None, value=None, error=None, mutate=None):
            p = root / path
            assert p.resolve().is_relative_to(root.resolve()) and p.is_file()
            before = p.read_bytes()
            try:
                p.write_bytes(mutate(before) if mutate else before + b"!changed")
                result = status(error)
                if not error:
                    assert result[key] == value and not result["reviewed"], (
                        path,
                        result,
                    )
            finally:
                p.write_bytes(before)

        def change(b):
            data = json.loads(b)
            data.update(_changed=True)
            return json.dumps(data).encode()

        for name in ["model_spec.json", "execution_draft.json", ".blskill/plan.json"]:
            probe(name, error="PLAN_STALE", mutate=change)
        probe(
            f"src/{pkg}/components/{last['components'][0]}.py", "next_stage", last["id"]
        )
        probe(f"src/{pkg}/validation/project_rules.py", "next_stage", first)
        probe(f"output/blend/stages/{first}.blend", "next_stage", first)
        probe(f"output/renders/stages/{first}.png", "next_stage", first)
        for key in ("build", "validate", "preview", "accept"):
            probe(f".blskill/receipts/stage_{first}_{key}.json", "next_stage", first)
        probe("output/blend/model.blend", "last_build_ok", False)
        probe("output/reports/mesh_samples.json", "last_validation_ok", False)
        for image in state["final"]["images"]:
            probe(image, "last_qa_ok", False)
        probe(".blskill/receipts/review.json", "reviewed", False)
        assert status() == s
        print(source.name, "18 evidence changes detected, original state recovered")


if __name__ == "__main__":
    for folder in sys.argv[1:]:
        check(Path(folder))
