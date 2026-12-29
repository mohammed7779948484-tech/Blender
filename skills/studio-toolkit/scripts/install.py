"""Install one selected dependency. Defaults to preview. Uses the target Blender ABI."""

import argparse, hashlib, io, json, os, shutil, subprocess, tempfile, tomllib, urllib.request, zipfile
from pathlib import Path, PurePosixPath
from catalogue import pick, output
from verify import run


def files(archive):
    for item in archive.infolist():
        if item.is_dir():
            continue
        path = PurePosixPath(item.filename)
        if (
            path.is_absolute()
            or ".." in path.parts
            or "\\" in item.filename
            or ":" in item.filename
        ):
            raise ValueError("Unsafe archive path")
        yield item, path


def unpack(t, binary, inv, exe):
    name = t["module"].split(".")[-1]
    with zipfile.ZipFile(io.BytesIO(binary)) as z:
        names = list(files(z))
        if sum(i.file_size for i, _ in names) > 512 * 1024**2:
            raise ValueError("Oversized extension")
        if t["row"] in (201, 202):
            dest = Path(inv["scripts"]) / "addons" / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            if dest.exists():
                raise FileExistsError(dest)
            with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
                folder = Path(tmp) / name
                for item, path in names:
                    file = folder.joinpath(*path.parts[1:])
                    file.parent.mkdir(parents=True, exist_ok=True)
                    file.write_bytes(z.read(item))
                if not (folder / "__init__.py").is_file():
                    raise RuntimeError("No module")
                folder.rename(dest)
            return
        manifests = [(i, p) for i, p in names if p.name == "blender_manifest.toml"]
        if len(manifests) != 1:
            raise RuntimeError("Expected a Blender extension ZIP")
        item, path = manifests[0]
        if tomllib.loads(z.read(item).decode())["id"] != name:
            raise ValueError("Extension ID mismatch")
        with tempfile.TemporaryDirectory() as d:
            output_path = Path(d) / (name + ".zip")
            with zipfile.ZipFile(
                output_path, "w", compression=zipfile.ZIP_DEFLATED
            ) as out:
                for i, p in names:
                    if p.is_relative_to(path.parent):
                        out.writestr(str(p.relative_to(path.parent)), z.read(i))
            subprocess.run(
                [
                    exe,
                    "--offline-mode",
                    "-c",
                    "extension",
                    "install-file",
                    "-r",
                    "user_default",
                    "--enable",
                    str(output_path),
                ],
                check=True,
            )


def main():
    p = argparse.ArgumentParser()
    p.add_argument("tool")
    p.add_argument("--blender", default=os.getenv("BLENDER_EXE", "blender"))
    p.add_argument("--apply", action="store_true")
    p.add_argument("--zip", type=Path)
    p.add_argument("--sha256")
    a = p.parse_args()
    t = pick(a.tool)
    i = t.get("install", {})
    origin = i.get("from")
    if t["route"] not in ("background", "candidate", "ui") or not (
        origin in ("PyPI", "extensions.blender.org") or i.get("sha256")
    ):
        p.error(
            "No automated installation for this record. Inspect --details and fallback."
        )
    if t["row"] == 62:
        p.error("No reviewed production probe for this extension")
    if a.zip and (origin == "PyPI" or not (i.get("sha256") or a.sha256)):
        p.error("Supply a trusted local extension and its --sha256")
    if origin == "PyPI" and t["module"] in ("bpy", "numpy"):
        p.error("Use the Blender distribution")
    output(dict(name=t["name"], source=i, apply=a.apply, zip=str(a.zip or "")))
    if not a.apply:
        return
    exe = shutil.which(a.blender)
    if not exe:
        p.error("Set BLENDER_EXE")
    inv = run(exe, "inventory", 60)
    if "addons" not in inv:
        raise RuntimeError(inv)
    mod = t.get("module") or ""
    available = lambda info: any(
        x == mod or x.endswith("." + mod.split(".")[-1]) for x in info["addons"]
    )
    if origin == "PyPI":
        package = i["package"]
        deps = [package] + (["onnx"] if package == "onnxruntime" else [])
        if not shutil.which("uv"):
            p.error("Install uv for binary wheel support")
        dest = Path(inv["library"])
        previous = dest / ".studio-packages.json"
        if dest.exists() and not previous.exists() and any(dest.iterdir()):
            p.error("Unmanaged library directory")
        deps = sorted(
            set(deps + (json.loads(previous.read_text()) if previous.exists() else []))
        )
        dest.parent.mkdir(exist_ok=True, parents=True)
        with tempfile.TemporaryDirectory(dir=dest.parent) as d:
            work = Path(d) / "wheels"
            subprocess.run(
                [
                    "uv",
                    "pip",
                    "install",
                    "--only-binary=:all:",
                    "--python",
                    inv["python_exe"],
                    "--target",
                    str(work),
                    "numpy==" + inv["numpy"],
                    *deps,
                ],
                check=True,
            )
            (work / previous.name).write_text(json.dumps(deps))
            backup = Path(d) / "previous"
            if dest.exists():
                dest.rename(backup)
            try:
                work.rename(dest)
                r = run(exe, t["row"], 120)
                if r["status"] != "passed":
                    raise RuntimeError(r)
            except BaseException:
                if dest.exists():
                    dest.rename(Path(d) / "failed")
                if backup.exists():
                    backup.rename(dest)
                raise
            output(r)
            return
    elif available(inv):
        print("Already installed. No files replaced.")
    elif a.zip or origin == "GitHub":
        binary = (
            a.zip.read_bytes()
            if a.zip
            else urllib.request.urlopen(i["url"], timeout=90).read()
        )
        if hashlib.sha256(binary).hexdigest() != (i.get("sha256") or a.sha256).lower():
            p.error("SHA-256 mismatch")
        unpack(t, binary, inv, exe)
    else:
        for command in [["sync"], ["install", i["id"], "--enable"]]:
            subprocess.run(
                [exe, "--online-mode", "-c", "extension", *command], check=True
            )
    if not available(run(exe, "inventory", 60)):
        p.error("Module absent after setup. Check Blender repository or use --zip.")
    if t["route"] == "ui":
        print("Installed. Use the UI verifier.")
    else:
        proof = run(exe, t["row"], 120)
        output(proof)
        if proof["status"] != "passed":
            raise SystemExit(2)


if __name__ == "__main__":
    main()
