"""Create or attach a workflow. Only copy design files from legacy projects."""

from pathlib import Path
import os, sys, shutil, re, ast, tempfile
from .common import (
    ARCH,
    ROOT,
    TOOLKIT,
    read,
    write,
    package,
    require,
    now,
    response,
    event,
)

sys.path.insert(0, str(ROOT.parent / "studio-setup/scripts"))
from project import create as scaffold
from contextlib import redirect_stdout
from io import StringIO


def recipe(root, steps):
    module = ast.parse((TOOLKIT / "studio_tools/__init__.py").read_text())
    allowed = {
        item.id
        for n in ast.walk(module)
        if isinstance(n, ast.DictComp)
        for item in n.generators[0].iter.elts
    }
    require(
        isinstance(steps, list) and steps, "BAD_RECIPE", "Expected nonempty V4 recipe"
    )
    elements = []
    stages = []
    components = []
    for step in steps:
        require(
            isinstance(step, dict)
            and set(step) <= {"op", "args"}
            and step.get("op") in allowed
            and isinstance(step.get("args", {}), dict),
            "BAD_RECIPE",
            "Invalid operation",
            str(step)[:80],
        )
        op = step["op"]
        cid = op
        counter = 1
        while cid in {c["id"] for c in components}:
            counter += 1
            cid = f"{op}_{counter}"
        elements.append(
            dict(
                id=cid,
                capability=op,
                description="Run studio-toolkit " + op,
                parameters=step.get("args", {}),
            )
        )
        base = dict(
            id=cid,
            method="studio_tools." + op,
            capability=op,
            depends_on=[],
            expected_objects=[],
        )
        components.append(base)
        stages.append(
            dict(
                **base,
                components=[cid],
                validation=["Check scene effect of " + op],
                preview="hero" if op == "camera" else "perspective",
            )
        )
        file = root / "src/scene_model/components" / (cid + ".py")
        file.write_text(
            "from studio_tools import "
            + op
            + '\n\ndef build(spec, component):\n    params = next(e["parameters"] for e in spec["elements"] if e["id"] == component["id"])\n    '
            + op
            + "(**params)\n",
            encoding="utf-8",
        )
    write(
        root / "model_spec.json",
        dict(
            schema_version=5,
            workflow="scene",
            name=root.name,
            intent="Adapted V4 recipe",
            elements=elements,
        ),
    )
    write(
        root / "execution_draft.json",
        dict(schema_version=1, components=components, stages=stages),
    )


def init(args):
    attach = args.action == "attach"
    if attach:
        root = args.project.resolve()
        require(
            (root / "studio.json").is_file(),
            "INVALID_WORKSPACE",
            "Attach needs a Studio workspace",
        )
    else:
        require(
            re.fullmatch(r"[\w][\w -]{0,63}", args.name)
            and args.name == args.name.strip()
            and not reserved(args.name),
            "PROJECT_NAME",
            "Choose a single safe directory name",
        )
        root = args.workspace.resolve() / args.name
        require(
            not root.exists(),
            "PROJECT_EXISTS",
            "Choose a new project directory",
            str(root),
        )
    source = ROOT / "examples" / args.example if args.example else args.from_project
    workflow = args.workflow or ("scene" if args.recipe or args.base else ARCH)
    if source:
        source = source.resolve()
        workflow = read(source / "model_spec.json")["workflow"]
        require(
            not args.workflow or args.workflow == workflow,
            "WORKFLOW",
            "Example and workflow differ",
        )
    require(
        workflow in ("scene", ARCH)
        and (workflow == "scene" or not (args.recipe or args.base)),
        "WORKFLOW",
        "Use scene for base files or recipes",
    )
    if args.base:
        require(
            args.base.is_file() and args.base.suffix.lower() == ".blend",
            "BASE",
            "Expected a saved Blender file",
        )
    pkg = "architecture_model" if workflow == ARCH else "scene_model"
    for target in [
        ".blskill",
        "model_spec.json",
        "execution_draft.json",
        "src/" + pkg,
        "output",
        "blender_project.toml",
        "pyproject.toml",
    ]:
        require(
            not os.path.lexists(root / target),
            "COLLISION",
            "Workflow will not overwrite existing files. Use a new project.",
            target,
        )
    root.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root.parent) as d:
        draft = Path(d) / root.name
        if workflow == ARCH:
            shutil.copytree(
                ROOT / "workflows" / ARCH / "template",
                draft,
                ignore=shutil.ignore_patterns("__pycache__"),
            )
        else:
            for sub in ("", "components", "validation"):
                p = draft / "src" / pkg / sub
                p.mkdir(parents=True, exist_ok=True)
                (p / "__init__.py").touch()
            (p / "project_rules.py").write_text(
                'def run(plan, stage=None):\n    """Return diagnostic dicts. stage=None means the final reopened file."""\n    return []\n',
                encoding="utf-8",
            )
            write(
                draft / "model_spec.json",
                dict(
                    schema_version=5,
                    workflow="scene",
                    name=root.name,
                    intent="Describe the shot and required effects",
                    elements=[],
                ),
            )
            write(
                draft / "execution_draft.json",
                dict(schema_version=1, components=[], stages=[]),
            )
        if source:
            for f in ["model_spec.json", "execution_draft.json"]:
                write(draft / f, read(source / f))
            # Design data only, never import prior checkpoints, runners, approvals or environments.
            direct = source / "src" / pkg
            files = [
                *sorted((direct / "components").glob("*.py")),
                direct / "validation/project_rules.py",
            ]
            for f in files:
                if f.is_file():
                    require(
                        f.resolve().is_relative_to(source),
                        "OUTSIDE_SOURCE",
                        "Refusing external source link",
                    )
                    shutil.copyfile(f, draft / f.relative_to(source))
        elif args.recipe:
            recipe(draft, read(args.recipe))
        for f in [
            "output/blend/stages",
            "output/renders/stages",
            "output/reports",
            "output/logs",
            ".blskill/receipts",
        ]:
            (draft / f).mkdir(parents=True, exist_ok=True)
        info = dict(
            schema_version=5,
            name=root.name,
            workflow=workflow,
            created_at=now(),
            base=str(args.base.resolve()) if args.base else None,
        )
        write(draft / ".blskill/project.json", info)
        write(
            draft / ".blskill/state.json",
            dict(phase="initialized", stages={}, components={}),
        )
        if attach:
            (root / "src").mkdir(exist_ok=True)
            for path in sorted(draft.iterdir()):
                if path.name == "src":
                    (path / pkg).rename(root / "src" / pkg)
                else:
                    path.rename(root / path.name)
        else:
            with redirect_stdout(StringIO()):
                scaffold(draft, True)
            draft.rename(root)
    event(root, "initialize", workflow=workflow)
    return response(
        dict(
            project=str(root),
            workflow=workflow,
            source_imported=bool(source),
            base=info["base"],
        ),
        next_actions=[
            "Review model_spec.json and execution_draft.json, then plan create"
        ],
    )


def reserved(name):
    return re.fullmatch(r"(?i:con|prn|aux|nul|com[0-9]|lpt[0-9])", name)


def sync(root, only=None):
    from .planning import current

    plan, state = current(root)
    ids = [c["id"] for c in plan["components"]]
    if only:
        require(only in ids, "COMPONENT_UNKNOWN", "Choose a planned component", only)
        ids = [only]
    created = []
    existing = []
    for cid in ids:
        file = package(root) / "components" / (cid + ".py")
        if file.exists():
            existing.append(cid)
        else:
            with file.open("x", encoding="utf-8") as f:
                f.write(
                    f'def build(spec, component):\n    raise NotImplementedError("Implement {cid} before building")\n'
                )
            created.append(cid)
        state["components"].setdefault(cid, "scaffolded")
    write(root / ".blskill/state.json", state)
    return response(dict(created=created, existing=existing))
