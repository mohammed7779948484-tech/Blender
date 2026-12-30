"""Install per-user directory links. Never delete an existing skill or user project."""

import argparse, json, os, shutil, subprocess, sys
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[2]
HOME = Path.home()
STATE = Path(
    os.environ.get(
        "STUDIO_HOME",
        Path(os.environ.get("LOCALAPPDATA", HOME / ".local/share")) / "BlenderAIStudio",
    )
)
# Retain the v4 ownership ledger so an Update can migrate existing links.
REG = STATE / "studio-v4.json"
MCP = (
    STATE
    / "mif-1.5.8"
    / ("Scripts/mifblender-mcp.exe" if os.name == "nt" else "bin/mifblender-mcp")
)
ROOTS = {
    "Codex": HOME / ".agents/skills",
    "Claude": Path(os.getenv("CLAUDE_CONFIG_DIR", HOME / ".claude")) / "skills",
}
CLIENTS = {"Codex": "codex", "Claude": "claude-code"}


def blender(path):
    options = [path] if path else [os.getenv("BLENDER_EXE"), shutil.which("blender")]
    if not path and os.name == "nt":
        options += sorted(
            Path(os.getenv("ProgramFiles", r"C:\Program Files")).glob(
                "Blender Foundation/Blender 5.2*/blender.exe"
            ),
            reverse=True,
        )
    for exe in options:
        if exe and Path(exe).is_file():
            exe = str(Path(exe).resolve())
            version = subprocess.check_output(
                [exe, "--version"], text=True, errors="replace"
            ).splitlines()[0]
            print(version, exe)
            if version.startswith(("Blender 5.2.", "Blender 5.3.")):
                return exe
    raise SystemExit(
        "Select Blender 5.2 LTS or 5.3 using -Blender <path to blender.exe>"
    )


def link(src, dst):
    dst.parent.mkdir(exist_ok=True, parents=True)
    if os.name == "nt":
        cmd = "New-Item -ItemType Junction -Path $env:STUDIO_DEST -Target $env:STUDIO_SRC -ErrorAction Stop | Out-Null"
        subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", cmd],
            env=dict(os.environ, STUDIO_SRC=str(src), STUDIO_DEST=str(dst)),
            check=True,
        )
    else:
        dst.symlink_to(src, target_is_directory=True)


def owned(dst, src):
    return (
        dst.is_symlink()
        or (os.name == "nt" and getattr(dst.lstat(), "st_reparse_tag", 0) == 0xA0000003)
    ) and dst.resolve() == Path(src).resolve()


def unlink(dst, src):
    if not owned(dst, src):
        raise RuntimeError("Unexpected destination " + str(dst))
    if dst.is_symlink():
        dst.unlink()
    else:
        dst.rmdir()  # junction only


def save(data):
    tmp = REG.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2), encoding="utf-8")
    tmp.replace(REG)


def configure(args, exe, clients, others):
    if args.skip_mcp or not clients:
        return
    if not MCP.exists():
        if args.action in ("Verify", "Uninstall"):
            raise SystemExit("Missing private MCP installation")
        subprocess.run([sys.executable, "-m", "venv", str(MCP.parents[1])], check=True)
        py = MCP.with_name("python.exe" if os.name == "nt" else "python")
        subprocess.run(
            [str(py), "-m", "pip", "install", "mifblender-mcp==1.5.8", "mcp==2.4.1"],
            check=True,
        )
    cmd = [
        str(MCP),
        "setup",
        "--clients",
        ",".join(CLIENTS[a] for a in clients),
        "--blender",
        exe,
    ]
    if args.action == "Verify":
        cmd += ["--check"]
    elif args.action == "Uninstall":
        cmd += ["--yes", "--uninstall"]
        if others:
            cmd += ["--no-addon"]
    else:
        folder = STATE / "projects"
        folder.mkdir(exist_ok=True)
        cmd += ["--yes", "--work-folder", str(folder)]
        if args.action == "Update":
            cmd += ["--upgrade"]
    subprocess.run(cmd, check=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["Install", "Verify", "Update", "Uninstall"])
    p.add_argument("--agent", choices=["Codex", "Claude", "Both"], default="Codex")
    p.add_argument("--blender")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--skip-mcp", action="store_true")
    a = p.parse_args()
    if sys.version_info < (3, 11):
        p.error("Use Python 3.11+ (recommended 3.12)")
    data = (
        json.loads(REG.read_text("utf-8")) if REG.exists() else {"links": {}, "mcp": []}
    )
    agents = list(ROOTS) if a.agent == "Both" else [a.agent]
    remove = a.action == "Uninstall"
    check = a.action == "Verify"
    exe = (
        blender(a.blender or data.get("blender"))
        if not (remove and (a.skip_mcp or not data["mcp"]))
        else data.get("blender")
    )
    skills = {f.parent.name: f.parent for f in sorted(SKILLS.glob("*/SKILL.md"))}
    if not remove:
        manifest = SKILLS / "studio-setup/references/distribution.json"
        expected = set(json.loads(manifest.read_text("utf-8"))["skills"])
        if expected != set(skills):
            p.error(
                f"Distribution mismatch. Missing {sorted(expected - set(skills))}, unexpected {sorted(set(skills) - expected)}"
            )
    changes = []
    for agent in agents:
        root = ROOTS[agent]
        print(a.action, agent, root)
        old = data["links"].get(agent, {})
        for name in sorted(set(old) | (set() if remove else set(skills))):
            if name in (".", "..") or Path(name).name != name:
                p.error("Bad skill name")
            dst = root / name
            src = old.get(name)
            target = None if remove or name not in skills else str(skills[name])
            if os.path.lexists(dst):
                if not src or not owned(dst, src):
                    p.error(f"Unmanaged skill, move it manually first: {dst}")
                if src == target:
                    continue
                if a.action == "Install":
                    p.error("Run Update to move an existing installation")
            else:
                src = None
            if check:
                p.error("Missing or outdated link " + str(dst))
            if src or target:
                changes.append((dst, src, target))
        if remove:
            data["links"].pop(agent, None)
        elif not check:
            data["links"][agent] = {n: str(f) for n, f in skills.items()}
    managed = set(data["mcp"])
    clients = [x for x in agents if x in managed or not (remove or check)]
    print(
        "Link changes",
        len(changes),
        "MCP",
        [] if a.skip_mcp else clients,
        "State",
        STATE,
    )
    if clients and not a.skip_mcp and not (remove or check):
        print(
            "MifBlender allows Python by default. Turn off Allow run_python in Blender preferences for typed tools only."
        )
    if a.dry_run:
        return
    if check:
        configure(a, exe, clients, managed - set(agents))
        print("Verified", len(skills), "skill paths per agent")
        return
    STATE.mkdir(exist_ok=True, parents=True)
    undo = []
    try:
        for dst, src, target in changes:
            if src:
                unlink(dst, src)
                undo.append((link, (Path(src), dst)))
            if target:
                link(Path(target), dst)
                undo.append((unlink, (dst, target)))
                if not owned(dst, target):
                    raise RuntimeError("Link verification failed")
        data["blender"] = exe
        save(data)
    except BaseException:
        for fn, params in reversed(undo):
            fn(*params)
        raise
    if not a.skip_mcp and clients:
        configure(a, exe, clients, managed - set(agents))
        data["mcp"] = sorted(managed - set(agents) if remove else managed | set(agents))
        save(data)
    print("Completed", a.action)


if __name__ == "__main__":
    # Redirected output on Windows defaults to a legacy code page.
    sys.stdout.reconfigure(encoding="utf-8")
    main()
