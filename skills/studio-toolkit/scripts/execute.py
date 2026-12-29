"""A shot recipe is a list of {op, args} records. Always save to a new path."""

import os, subprocess, argparse, shutil, json
from pathlib import Path


def main():
    p = argparse.ArgumentParser()
    p.add_argument("recipe", type=Path)
    p.add_argument("--blender", default=os.getenv("BLENDER_EXE", "blender"))
    p.add_argument("--input", type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--preview", type=Path)
    p.add_argument("--frame", type=int, default=1)
    p.add_argument("--width", type=int, default=768)
    p.add_argument("--samples", type=int, default=6)
    a = p.parse_args()
    exe = shutil.which(a.blender)
    if not exe:
        p.error("Set BLENDER_EXE")
    cmd = [exe, "--factory-startup", "--disable-autoexec", "-b", "-t", "4"]
    if a.input:
        cmd.append(str(a.input.resolve(strict=True)))
    for f, ext in [(a.out, ".blend"), (a.preview, ".png")]:
        if not f:
            continue
        if f.exists() or f.suffix.lower() != ext:
            p.error("Use a NEW " + ext + " file")
        f.parent.mkdir(parents=True, exist_ok=True)
    spec = dict(
        recipe=str(a.recipe.resolve(strict=True)),
        out=str(a.out.resolve()),
        preview=str(a.preview.resolve()) if a.preview else None,
        frame=a.frame,
        width=a.width,
        samples=a.samples,
        fresh=not a.input,
    )
    cmd += [
        "--python-exit-code",
        "1",
        "-P",
        str(Path(__file__).with_name("recipe_worker.py").resolve()),
        "--",
        json.dumps(spec),
    ]
    subprocess.run(cmd, check=True)
    if not a.out.exists() or (a.preview and not a.preview.exists()):
        raise RuntimeError("Missing output")


if __name__ == "__main__":
    main()
