"""Repeat-safe studio workspace. Keep scripts split by production responsibility."""

import argparse, json, sys
from pathlib import Path
from manage import STATE, SKILLS


def create(root, agent_notes=True):
    root = root.resolve()
    for folder in (
        "references",
        "assets/models",
        "assets/materials",
        "assets/lighting",
        "scene",
        "shots",
        "cache",
        "previews",
        "renders",
        "reports",
        "delivery",
        "briefs",
    ):
        (root / folder).mkdir(exist_ok=True, parents=True)
    for part in (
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
    ):
        f = root / "src" / part
        f.mkdir(exist_ok=True, parents=True)
        if not (f / "__init__.py").exists():
            (f / "__init__.py").touch(exist_ok=False)
    for k in ["shot", "review-log"]:
        asset = SKILLS / "staged-production-director/assets" / (k + ".md")
        dest = root / "briefs" / asset.name
        if asset.is_file() and not dest.exists():
            dest.write_bytes(asset.read_bytes())
    for name, payload in [
        ("studio.json", dict(version=6, units="m", fps=24, seed=42, source=None)),
        (
            "briefs/continuity.json",
            dict(approved=[], locked=[], next_task=None, proof=[]),
        ),
    ]:
        dest = root / name
        if not dest.exists():
            with dest.open("x", encoding="utf-8") as f:
                json.dump(payload, f, indent=2)
    if agent_notes:
        template = SKILLS / "studio-setup/assets/project-instructions.md"
        for name in ["AGENTS.md", "CLAUDE.md"]:
            dest = root / name
            if not dest.exists():
                with dest.open("xb") as fh:
                    fh.write(template.read_bytes())
    print(root)


if __name__ == "__main__":
    # Redirected output on Windows defaults to a legacy code page.
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument(
        "project",
        type=Path,
        help="Absolute project path or folder name under studio projects",
    )
    p.add_argument(
        "--agent-notes",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Create missing AGENTS.md and CLAUDE.md by default. Existing files are preserved.",
    )
    a = p.parse_args()
    if not a.project.is_absolute() and (".." in a.project.parts or not a.project.name):
        p.error("Use an absolute path or a project name")
    create(STATE / "projects" / a.project, a.agent_notes)
