"""Run functional checks in separate processes. Never reset a current project."""

import argparse, concurrent.futures, datetime, json, os, shutil, subprocess, tempfile
from pathlib import Path
from catalogue import ROOT, rows, pick, output


def run(exe, key, timeout):
    with tempfile.TemporaryDirectory(prefix="studio-") as d:
        path = Path(d) / "result.json"
        cmd = [
            exe,
            "--factory-startup",
            "--disable-autoexec",
            "-b",
            "-t",
            "2",
            "--python-exit-code",
            "1",
            "-P",
            str(ROOT / "scripts/blender_probe.py"),
            "--",
            str(key),
            str(path),
        ]
        env = dict(
            os.environ,
            STUDIO_FIXTURE="1",
            PYTHONDONTWRITEBYTECODE="1",
            OPENBLAS_NUM_THREADS="1",
            OMP_NUM_THREADS="1",
            TMPDIR=d,
            TMP=d,
            TEMP=d,
        )
        failed = {
            "row": key,
            "status": "failed",
            "name": pick(key)["name"] if key != "inventory" else key,
        }
        try:
            cp = subprocess.run(
                cmd,
                cwd=d,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                timeout=timeout,
            )
            if cp.returncode or not path.is_file():
                return dict(
                    failed,
                    reason=cp.stdout.decode("utf-8", "replace")[-600:]
                    or f"exit {cp.returncode}",
                )
            return json.loads(path.read_text(encoding="utf-8"))
        except subprocess.TimeoutExpired:
            return dict(failed, reason="timeout")


def main(action="verify"):
    p = argparse.ArgumentParser()
    p.add_argument("--blender", default=os.getenv("BLENDER_EXE", "blender"))
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--tool", action="append")
    p.add_argument("--all", action="store_true")
    p.add_argument("--jobs", type=int, choices=[1, 2, 3, 4], default=1)
    p.add_argument("--timeout", type=int, default=90)
    p.add_argument(
        "--strict", action="store_true", help="Require every selected probe to pass"
    )
    opt = p.parse_args()
    exe = shutil.which(opt.blender)
    if not exe:
        p.error("Set BLENDER_EXE to the Blender executable")
    if opt.out.exists():
        p.error("Please choose a new report filename")
    inv = run(str(Path(exe).resolve()), "inventory", opt.timeout)
    if "blender" not in inv:
        raise RuntimeError(inv)
    data = {
        "inventory": inv,
        "results": [],
        "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    if action == "verify":
        selected = (
            [pick(x) for x in opt.tool]
            if opt.tool
            else rows()
            if opt.all
            else [
                pick(x)
                for x in [
                    "bpy",
                    "bmesh",
                    "Geometry Nodes",
                    "Shader Nodes",
                    "Drivers",
                    "NumPy",
                    "Rigid Body",
                    "Cycles",
                    "glTF Import/Export",
                ]
            ]
        )
        ids = [t["row"] for t in selected if t["route"] in ("background", "candidate")]
        with concurrent.futures.ThreadPoolExecutor(opt.jobs) as pool:
            data["results"] = list(pool.map(lambda i: run(exe, i, opt.timeout), ids))
        data["results"] += [
            dict(name=t["name"], row=t["row"], status="skipped", reason=t["route"])
            for t in selected
            if t["row"] not in ids
        ]
    opt.out.parent.mkdir(parents=True, exist_ok=True)
    with opt.out.open("x", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    from collections import Counter

    counts = Counter(r["status"] for r in data["results"])
    output(dict(report=str(opt.out), blender=inv["blender"], counts=counts))
    if counts["failed"] or (opt.strict and counts["passed"] != len(data["results"])):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
