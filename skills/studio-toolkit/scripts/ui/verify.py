"""Opt-in Windows UI checks in disposable Blender processes. Dry run by default."""

import argparse
import datetime
import json
import os
from pathlib import Path
import secrets
import shutil
import stat
import subprocess
import sys
import tempfile
import tomllib

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent))
import catalogue

# Deliberately limited to known probes. A new catalog row cannot run arbitrary code.
TOOLS = {
    18: "Motion Tracking",
    59: "ND",
    73: "Ucupaint",
    75: "UVgami Lite",
    78: "Mat-Baker",
    83: "EdgeFlow",
    86: "Node Arrange",
    127: "Node Wrangler",
    130: "Modern Primitive",
    132: "Extra Curve Objects",
    138: "MeasureIt",
}


def default_extensions():
    if os.getenv("BLENDER_USER_EXTENSIONS"):
        return Path(os.environ["BLENDER_USER_EXTENSIONS"]) / "blender_org"
    resources = os.getenv("BLENDER_USER_RESOURCES")
    if resources:
        return Path(resources) / "extensions" / "blender_org"
    return Path(os.getenv("APPDATA", str(Path.home() / "AppData" / "Roaming"))) / (
        "Blender Foundation/Blender/5.2/extensions/blender_org"
    )


def is_link(path):
    attrs = getattr(path.lstat(), "st_file_attributes", 0)
    return path.is_symlink() or bool(attrs & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def preflight(entry, directory, helpers):
    """Describe the exact scope. Never import an installed add-on in the parent."""
    row = entry["row"]
    data = dict(
        row=row,
        name=entry["name"],
        route="ui",
        call=entry["call"],
        check=entry["check"],
        fallback=entry["fallback"],
        status="planned",
    )
    if entry["route"] != "ui" or TOOLS.get(row) != entry["name"]:
        return dict(data, status="skipped", reason="No matching UI fixture")
    if row == 75 and not helpers:
        return dict(
            data,
            status="skipped",
            reason="UVgami runs a bundled binary. Review it and use --allow-helpers.",
        )
    ext = entry["install"].get("id")
    if not ext:
        return data
    if not ext.isidentifier() or entry["module"] != "bl_ext.blender_org." + ext:
        return dict(data, status="skipped", reason="Unexpected extension identifier")
    folder = directory / ext
    manifest = folder / "blender_manifest.toml"
    if not manifest.is_file():
        return dict(
            data, status="missing", reason="Missing installed manifest " + str(manifest)
        )
    try:
        if is_link(folder) or is_link(manifest):
            return dict(
                data,
                status="skipped",
                reason="Linked extension or manifest not supported",
            )
        metadata = tomllib.loads(manifest.read_text(encoding="utf-8-sig"))
        if (
            metadata.get("id") != ext
            or metadata.get("type") != "add-on"
            or not metadata.get("version")
        ):
            return dict(
                data, status="skipped", reason="Manifest id, type or version mismatch"
            )
        return dict(data, installed_version=metadata["version"])
    except (OSError, ValueError) as error:
        return dict(data, status="failed", reason=str(error))


def isolated_environment(root, token):
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith(("BLENDER_", "PYTHON", "STUDIO_"))
    }
    for key in (
        "HOME",
        "USERPROFILE",
        "APPDATA",
        "LOCALAPPDATA",
        "TEMP",
        "TMP",
        "TMPDIR",
    ):
        env[key] = str(root)
    for suffix in ("RESOURCES", "CONFIG", "EXTENSIONS", "SCRIPTS", "DATAFILES"):
        directory = root / suffix.lower()
        directory.mkdir()
        env["BLENDER_USER_" + suffix] = str(directory)
    env.update(
        STUDIO_UI_FIXTURE=token, PYTHONDONTWRITEBYTECODE="1", OPENBLAS_NUM_THREADS="1"
    )
    return env


def run(entry, data, exe, extensions, timeout):
    with tempfile.TemporaryDirectory(prefix="studio-ui-") as tmp:
        root = Path(tmp).resolve()
        token = secrets.token_hex(16)
        env = isolated_environment(root, token)
        ext = entry["install"].get("id")
        if ext:
            source = extensions / ext
            for folder, dirs, files in os.walk(source, followlinks=False):
                if any(is_link(Path(folder) / name) for name in dirs + files):
                    return dict(
                        data,
                        status="skipped",
                        reason="Linked files in extension folder",
                    )
            shutil.copytree(
                source,
                root / "extensions" / "blender_org" / ext,
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
            )
        cmd = [
            exe,
            "--factory-startup",
            "--disable-autoexec",
            "--offline-mode",
            "--no-window-focus",
            "-t",
            "2",
            "--python-exit-code",
            "1",
            "-P",
            str(HERE / "worker.py"),
            "--",
            str(entry["row"]),
            token,
        ]
        with (root / "log.txt").open("wb") as log:
            process = subprocess.Popen(
                cmd,
                cwd=root,
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=log,
                stderr=subprocess.STDOUT,
            )
            try:
                process.wait(timeout=timeout)
            except (subprocess.TimeoutExpired, KeyboardInterrupt) as error:
                # Only this disposable child and its own helper processes.
                try:
                    taskkill = (
                        Path(os.environ["SystemRoot"]) / "System32" / "taskkill.exe"
                    )
                    subprocess.run(
                        [str(taskkill), "/PID", str(process.pid), "/T", "/F"],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        timeout=10,
                    )
                finally:
                    if process.poll() is None:
                        process.kill()
                    process.wait()
                if isinstance(error, KeyboardInterrupt):
                    raise
                return dict(
                    data,
                    status="failed",
                    reason=f"Timed out after {timeout}s. Completion not proven.",
                )
        report = root / "result.json"
        if process.returncode or not report.is_file():
            tail = (root / "log.txt").read_bytes()[-600:].decode("utf-8", "replace")
            return dict(
                data,
                status="failed",
                reason=f"No clean result. Exit {process.returncode}. {tail}",
            )
        result = json.loads(report.read_text(encoding="utf-8"))
        if (
            not isinstance(result, dict)
            or result.get("token") != token
            or result.get("row") != entry["row"]
            or result.get("status") not in {"passed", "failed", "missing", "skipped"}
            or (
                result["status"] == "passed"
                and not (
                    isinstance(result.get("evidence"), str)
                    and result["evidence"].strip()
                    and result.get("blender")
                    and result.get("platform") == "Windows"
                )
            )
        ):
            return dict(
                data, status="failed", reason="Wrong probe identity or missing evidence"
            )
        result.pop("token")
        return {**data, **result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    choose = parser.add_mutually_exclusive_group(required=True)
    choose.add_argument("--all", action="store_true", help="All 11 UI-only fixtures")
    choose.add_argument("--tool", action="append", help="Name or row ID, repeatable")
    parser.add_argument("--blender", default=os.environ.get("BLENDER_EXE", "blender"))
    parser.add_argument(
        "--extensions",
        type=Path,
        default=default_extensions(),
        help="Installed blender_org directory",
    )
    parser.add_argument(
        "--out", type=Path, help="New report file, required with --apply"
    )
    parser.add_argument("--timeout", type=int, default=150, help="Per-process seconds")
    parser.add_argument(
        "--apply", action="store_true", help="Open a new Blender UI per available tool"
    )
    parser.add_argument(
        "--allow-helpers",
        action="store_true",
        help="Allow the reviewed UVgami native engine",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Require every requested check to pass when applied",
    )
    opt = parser.parse_args()
    if not 10 <= opt.timeout <= 1800:
        parser.error("--timeout must be between 10 and 1800 seconds")
    try:
        entries = [catalogue.pick(key) for key in (TOOLS if opt.all else opt.tool)]
    except ValueError as error:
        parser.error(str(error))
    if any(entry["row"] not in TOOLS for entry in entries):
        parser.error(
            "Use scripts/verify.py for background checks. This verifier accepts only 11 UI rows."
        )
    entries = {entry["row"]: entry for entry in entries}
    opt.extensions = opt.extensions.resolve()
    data = {
        "mode": "ui" if opt.apply else "dry-run",
        "extensions": str(opt.extensions),
        "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "results": [],
    }
    if opt.apply:
        if sys.platform != "win32":
            parser.error("--apply requires a Windows desktop. No UI was launched.")
        if not opt.out or opt.out.exists():
            parser.error("--apply requires --out with a new filename")
        exe = shutil.which(opt.blender)
        if not exe or Path(exe).suffix.lower() != ".exe":
            parser.error("Set --blender to the trusted Blender executable")
        exe = str(Path(exe).resolve())
        opt.out.parent.mkdir(parents=True, exist_ok=True)
    for entry in entries.values():
        item = preflight(entry, opt.extensions, opt.allow_helpers)
        if opt.apply and item["status"] == "planned":
            try:
                item = run(entry, item, exe, opt.extensions, opt.timeout)
            except (OSError, ValueError, subprocess.SubprocessError) as error:
                item = dict(item, status="failed", reason=str(error))
        data["results"].append(item)
    if opt.apply:
        data["inventory"] = dict(
            exe=exe,
            platform="Windows",
            blender=next(
                (x["blender"] for x in data["results"] if "blender" in x), None
            ),
        )
        with opt.out.open("x", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)
    catalogue.output(data)
    if opt.apply and any(
        r["status"] == "failed" or (opt.strict and r["status"] != "passed")
        for r in data["results"]
    ):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
