"""Machine-readable workflow commands shared by Codex and Claude Code."""

import argparse, json, sys, subprocess, importlib.util
from pathlib import Path
from .common import ARCH, blender, error, response, metadata, lock, Problem, ROOT
from . import projects, planning, knowledge, stages


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Problem("ARGUMENT", message)


def cli():
    p = Parser(prog="blskill")
    cmds = p.add_subparsers(dest="command", required=True)
    cmds.add_parser("doctor")
    guide = cmds.add_parser("guide")
    guide.add_argument("intent")
    api = cmds.add_parser("api")
    q = api.add_mutually_exclusive_group(required=True)
    q.add_argument("--search")
    q.add_argument("--symbol")
    for opt in ["parameter", "kind", "source", "addon"]:
        api.add_argument("--" + opt)
    api.add_argument("--all", action="store_true")
    api.add_argument("--limit", type=int, choices=range(1, 26), default=8)

    def actions(name):
        return cmds.add_parser(name).add_subparsers(dest="action", required=True)

    def local(cmd):
        cmd.add_argument("--project", type=Path, default=Path("."))
        return cmd

    project = actions("project")
    init = project.add_parser("init")
    init.add_argument("--workspace", type=Path, default=Path("."))
    init.add_argument("--name", required=True)
    for cmd in [init, local(project.add_parser("attach"))]:
        cmd.add_argument("--workflow", choices=[ARCH, "scene"])
        cmd.add_argument("--base", type=Path)
        source = cmd.add_mutually_exclusive_group()
        source.add_argument(
            "--example",
            choices=sorted(p.name for p in (ROOT / "examples").iterdir() if p.is_dir()),
        )
        source.add_argument("--recipe", type=Path)
        source.add_argument("--from-project", type=Path)
    plan = local(actions("plan").add_parser("create"))
    plan.add_argument("--spec", type=Path)
    plan.add_argument("--draft", type=Path)
    plan.add_argument("--replace", action="store_true")
    comp = actions("component")
    local(comp.add_parser("sync"))
    local(comp.add_parser("add")).add_argument("name")
    st = actions("stage")
    for action in ["build", "validate", "preview", "accept", "reject"]:
        s = local(st.add_parser(action))
        s.add_argument("name")
        if action in ("accept", "reject"):
            s.add_argument("--note", required=True)
    for key in ["build", "validate", "qa", "review", "status", "brief", "resolve"]:
        s = local(cmds.add_parser(key))
        if key == "review":
            s.add_argument("--note", required=True)
        if key == "validate":
            s.add_argument("--require-trimesh", action="store_true")
        if key == "resolve":
            s.add_argument("--component", required=True)
    return p


def main():
    a = cli().parse_args()
    key = a.command
    if key == "doctor":
        cp = subprocess.run(
            [blender(), "--version"], capture_output=True, timeout=25, check=True
        )
        version = cp.stdout.decode("utf-8", "replace").splitlines()[0]
        packs = {k: bool(importlib.util.find_spec(k)) for k in ("trimesh", "shapely")}
        diag = (
            []
            if version.startswith("Blender 5.2.6")
            else [
                dict(
                    severity="warning",
                    code="API_VERSION",
                    message="Validate unfamiliar symbols on this Blender build",
                )
            ]
        )
        return response(
            dict(
                blender=version,
                executable=blender(),
                optional_host=packs,
                api_counts={
                    k: len(v.get("symbols", v.get("operators", {})))
                    for k, v in knowledge.indexed().items()
                },
                api_version="5.2.6",
                workflows=["scene", ARCH],
            ),
            diag,
        )
    if key == "api":
        return knowledge.api(
            a.symbol, a.search, a.limit, a.source, a.kind, a.addon, a.parameter, a.all
        )
    if key == "guide":
        return knowledge.guide(a.intent)
    if key == "project":
        return projects.init(a)
    root = a.project.resolve()
    metadata(root)
    if key in ("status", "brief"):
        return stages.status(root, key == "brief")
    if key == "resolve":
        planning.current(root)
        return knowledge.resolve(root, a.component)
    with lock(root):
        if key == "plan":
            return planning.create(root, a.spec, a.draft, a.replace)
        if key == "component":
            return projects.sync(root, getattr(a, "name", None))
        if key == "stage":
            return stages.perform(root, a.name, a.action, getattr(a, "note", None))
        return stages.finish(
            root, key, getattr(a, "note", None), getattr(a, "require_trimesh", False)
        )


def entry():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        result = main()
    except Problem as e:
        result = response(diagnostics=[e.diagnostic])
    except Exception as e:
        result = response(diagnostics=[error(type(e).__name__.upper(), e)])
    print(
        json.dumps(result, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    )
    return 0 if result["ok"] else 1
