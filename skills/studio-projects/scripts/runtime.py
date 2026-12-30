"""Disposable probe processes and Blender's own extension installer."""

from pathlib import Path
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import tomllib

from snapshots import cache, package

ROOT = Path(__file__).resolve().parents[1]


def blender():
    exe = os.getenv("BLENDER_EXE") or shutil.which("blender")
    registry = cache().parent / "studio-v4.json"
    if not exe and registry.is_file():
        exe = json.loads(registry.read_text(encoding="utf-8")).get("blender")
    if not exe or not Path(exe).is_file():
        raise ValueError("Set BLENDER_EXE to the target Blender executable")
    return str(Path(exe).resolve())


def command(args, env, cwd, timeout):
    return subprocess.run(
        args,
        cwd=cwd,
        env=env,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        timeout=timeout,
    )


def environment():
    keys = (
        "PATH",
        "SystemRoot",
        "WINDIR",
        "COMSPEC",
        "PATHEXT",
        "TEMP",
        "TMP",
        "TMPDIR",
        "LD_LIBRARY_PATH",
        "LANG",
        "LC_ALL",
        "CUDA_PATH",
        "CUDA_HOME",
        "CUDA_VISIBLE_DEVICES",
    )
    return {k: os.environ[k] for k in keys if k in os.environ}


def launch(project, source, args):
    runtime = project["runtime"]
    probe = ROOT / project["probe"]
    with tempfile.TemporaryDirectory() as work:
        env = environment()
        env.update(
            TMPDIR=work,
            TEMP=work,
            TMP=work,
            OMP_NUM_THREADS="1",
            OPENBLAS_NUM_THREADS="1",
            HOME=work,
            USERPROFILE=work,
            APPDATA=work,
            LOCALAPPDATA=work,
            BLENDER_USER_RESOURCES=work,
            BLENDER_USER_EXTENSIONS=str(Path(work) / "extensions"),
            PYTHONDONTWRITEBYTECODE="1",
            STUDIO_SOURCE=str(source),
        )
        (Path(work) / "extensions").mkdir()
        zip_key = {"P043": "STUDIO_MTREE_ZIP", "P066": "STUDIO_MOLECULAR_ZIP"}.get(
            project["id"]
        )
        if args.package_path:
            env[zip_key] = str(args.package_path.resolve(strict=True))
        elif zip_key and os.name == "nt":
            env[zip_key] = str(package(project))
        if args.cuda:
            env["STUDIO_BACKEND"] = "cuda"
        if args.library:
            env["STUDIO_DEPENDENCIES"] = str(args.library.resolve(strict=True))
            if project["id"] == "P081":
                env["STUDIO_NODE_MODULES"] = env["STUDIO_DEPENDENCIES"]
        runner = ROOT / "scripts" / "run_probe.py"
        env["STUDIO_PROBE"] = str(probe)
        if runtime == "blender":
            cmd = [
                blender(),
                "-b",
                "-t",
                "1",
                "--factory-startup",
                "--disable-autoexec",
                "--offline-mode",
                "--python-exit-code",
                "1",
                "--python",
                str(runner),
            ]
        else:
            cmd = [
                str(args.python.absolute()) if args.python else sys.executable,
                "-I",
                "-B",
                "-X",
                "utf8",
                str(runner),
            ]
        result = command(cmd, env, work, args.timeout)
        marks = [
            line for line in result.stdout.splitlines() if line.startswith("STUDIO_OK")
        ]
        info = [
            line
            for line in result.stdout.splitlines()
            if line.startswith("STUDIO_HOST ")
        ]
        ok = bool(marks and info and result.returncode == 0)
        return dict(
            status="passed" if ok else "failed",
            reference_observation=project["result"],
            runtime=runtime,
            host=info[:1],
            exit_code=result.returncode,
            evidence=marks,
            log_tail="" if ok else result.stdout[-2000:],
        )


def devices(timeout):
    exe = blender()
    expr = """import bpy,json,sys
cycles=bpy.context.preferences.addons.get("cycles")
devices=[]
if cycles:
    cycles.preferences.refresh_devices()
    devices=[(d.name,d.type) for d in cycles.preferences.devices]
print('STUDIO_DEVICES '+json.dumps(dict(blender=bpy.app.version_string,python=sys.version,cycles=devices)))"""
    result = command(
        [
            exe,
            "-b",
            "-t",
            "1",
            "--factory-startup",
            "--disable-autoexec",
            "--offline-mode",
            "--python-exit-code",
            "1",
            "--python-expr",
            expr,
        ],
        os.environ,
        None,
        timeout,
    )
    found = [s for s in result.stdout.splitlines() if s.startswith("STUDIO_DEVICES ")]
    if not found or result.returncode:
        raise ValueError(result.stdout[-1000:])
    driver = shutil.which("nvidia-smi")
    data = json.loads(found[0].split(" ", 1)[1])
    if driver:
        r = command(
            [
                driver,
                "--query-gpu=name,driver_version,memory.total,memory.free",
                "--format=csv",
            ],
            os.environ,
            None,
            15,
        )
        data["nvidia_smi"] = r.stdout.strip()
    data.update(platform=platform.platform(), executable=exe, cache=str(cache()))
    return data


def install(project, args):
    """Reuse the local extension or install without enabling or saving preferences."""
    asset = project["package"]
    name = asset["extension"]
    if not name or not asset["installable"]:
        raise ValueError(
            "Use the package-specific instructions. No automatic extension installation."
        )
    exe = blender()
    cmd = [
        exe,
        "-b",
        "-t",
        "1",
        "--factory-startup",
        "--disable-autoexec",
        "--offline-mode",
    ]
    expr = """import bpy,json
print('STUDIO_REPOS '+json.dumps({r.module:r.directory for r in bpy.context.preferences.extensions.repos}))"""
    initial = command(
        cmd + ["--python-exit-code", "1", "--python-expr", expr],
        os.environ,
        None,
        args.timeout,
    )
    lines = [s for s in initial.stdout.splitlines() if s.startswith("STUDIO_REPOS ")]
    if initial.returncode or len(lines) != 1:
        raise ValueError("Cannot locate the Blender local repository")
    roots = json.loads(lines[0].split(" ", 1)[1])
    if not Path(roots.get("user_default", "")).is_absolute():
        raise ValueError("Ambiguous Blender local repository")
    existing = [
        Path(base) / name
        for base in roots.values()
        if base and os.path.lexists(Path(base) / name)
    ]
    if len(existing) > 1:
        raise ValueError(
            f"Multiple extension installations found. Preserving {existing}"
        )
    dest = existing[0] if existing else Path(roots["user_default"]) / name
    status = "existing"
    if not os.path.lexists(dest):
        if project["id"] in {"P023", "P024", "P030", "P043", "P066"} and (
            os.name != "nt" or platform.machine().lower() not in ("amd64", "x86_64")
        ):
            raise ValueError(
                "This locked ZIP targets Windows x64. Use a matching release for this OS."
            )
        path = package(project, args.archive)
        r = command(
            cmd
            + [
                "-c",
                "extension",
                "install-file",
                "--repo",
                "user_default",
                "--no-prefs",
                str(path),
            ],
            os.environ,
            None,
            args.timeout,
        )
        if r.returncode or not dest.is_dir():
            raise ValueError(
                "Blender installation failed. Inspect the repository before retrying. "
                + r.stdout[-1200:]
            )
        status = "installed"
    manifest = tomllib.loads((dest / "blender_manifest.toml").read_text("utf-8-sig"))
    if (manifest["id"], manifest["version"]) != (name, asset["version"]):
        raise ValueError(
            f"Different installation at {dest}. Preserved without replacement."
        )
    return dict(
        status=status,
        path=str(dest),
        extension=name,
        version=manifest["version"],
        activation="unchanged",
        validation="Manifest only. Verify activation and the requested effect separately.",
    )
