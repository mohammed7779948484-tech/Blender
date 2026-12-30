"""Run reviewed project code in a fresh Blender process, with logs and small receipts."""

import json, os, subprocess, tempfile, uuid, shutil
from pathlib import Path
from .common import ROOT, blender, require, read, write, sha, error, metadata, now


def run(root, action, dest, source=None, name=None):
    label = f"stage_{name}_{action}" if name else action
    log = root / "output/logs" / (label + ".log")
    log.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        receipt = Path(d) / "result.json"
        cfg = dict(
            project=str(root),
            action=action,
            stage=name,
            dest=str(dest),
            receipt=str(receipt),
            base=metadata(root)["base"],
        )
        cmd = [blender(), "--factory-startup", "--disable-autoexec", "-b"]
        if source:
            require(source.is_file(), "INPUT_MISSING", "Missing source", str(source))
            cmd.append(str(source))
        cmd += [
            "-t",
            "3",
            "--python-exit-code",
            "2",
            "-P",
            str(ROOT / "scripts/blskill/worker.py"),
            "--",
            json.dumps(cfg),
        ]
        with log.open("wb") as f:
            cp = subprocess.run(
                cmd,
                cwd=root,
                env=dict(
                    os.environ,
                    STUDIO_WORKER="5",
                    PYTHONDONTWRITEBYTECODE="1",
                    OPENBLAS_NUM_THREADS="1",
                ),
                stdout=f,
                stderr=subprocess.STDOUT,
                timeout=600,
            )
        require(
            cp.returncode == 0 and receipt.exists(),
            "BLENDER_EXIT",
            "Blender did not finish. Inspect log.",
            str(log),
        )
        result = read(receipt)
    result.update(
        log=log.relative_to(root).as_posix(), time=now(), action=action, stage=name
    )
    if not result.get("ok") and not result.get("diagnostics"):
        result["diagnostics"] = [error("CHECK_FAILED", "Operation failed", label)]
    return result


def publish(root, tmp, target):
    if target.exists():
        archive = root / "output/history" / uuid.uuid4().hex
        archive.mkdir(parents=True)
        shutil.copy2(target, archive / target.name)
    tmp.replace(target)


def mesh_report(root, file, required):
    samples = read(file)
    if required:
        require(
            bool(samples), "NO_MESH_SAMPLES", "No eligible meshes for independent check"
        )
    try:
        import trimesh
    except ImportError:
        require(
            not required,
            "TRIMESH_MISSING",
            "Install the optional host requirements first",
        )
        return dict(status="skipped", reason="Host trimesh unavailable")
    records = []
    for item in samples:
        mesh = trimesh.Trimesh(
            vertices=item["vertices"], faces=item["faces"], process=False
        )
        records.append(
            dict(
                name=item["name"],
                watertight=bool(mesh.is_watertight),
                parts=len(mesh.split(only_watertight=False)),
                volume=round(float(mesh.volume), 6) if mesh.is_watertight else None,
            )
        )
    write(
        root / "output/reports/trimesh.json",
        dict(meshes=records, samples_sha256=sha(file)),
    )
    return dict(
        status="measured",
        count=len(records),
        non_watertight=sum(not m["watertight"] for m in records),
        disconnected=sum(m["parts"] > 1 for m in records),
    )
