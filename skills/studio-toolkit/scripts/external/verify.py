"""Launch isolated external probes. Does not install software or use the network."""

import argparse
from collections import Counter
import datetime
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
CATALOG = HERE.parents[1] / "catalog"


def load():
    return sorted(
        (
            entry
            for file in CATALOG.glob("*.json")
            for entry in json.loads(file.read_text(encoding="utf-8"))
            if entry["route"] == "external"
        ),
        key=lambda entry: entry["row"],
    )


def run(python, ffmpeg, item, timeout):
    row = item["row"]
    result = {"row": row, "name": item["name"]}
    with tempfile.TemporaryDirectory(prefix="studio-external-") as work:
        env = {
            k: v
            for k, v in os.environ.items()
            if k.upper()
            in {
                "PATH",
                "SYSTEMROOT",
                "WINDIR",
                "COMSPEC",
                "PATHEXT",
                "SYSTEMDRIVE",
                "PROGRAMFILES",
                "PROGRAMFILES(X86)",
                "PROGRAMW6432",
                "COMMONPROGRAMFILES",
                "LANG",
                "LC_ALL",
                "LD_LIBRARY_PATH",
                "DYLD_LIBRARY_PATH",
            }
        }
        for key in (
            "HOME",
            "USERPROFILE",
            "APPDATA",
            "LOCALAPPDATA",
            "TMP",
            "TEMP",
            "TMPDIR",
            "XDG_CACHE_HOME",
            "XDG_CONFIG_HOME",
            "HF_HOME",
            "NUMBA_CACHE_DIR",
            "MPLCONFIGDIR",
        ):
            env[key] = work
        env.update(
            STUDIO_TEST_DIR=str(Path(work).resolve()),
            HF_HUB_OFFLINE="1",
            TRANSFORMERS_OFFLINE="1",
            HF_HUB_DISABLE_TELEMETRY="1",
            HF_HUB_DISABLE_IMPLICIT_TOKEN="1",
            PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
            DO_NOT_TRACK="1",
            OMP_NUM_THREADS="1",
            OPENBLAS_NUM_THREADS="1",
        )
        if ffmpeg:
            env.update(
                STUDIO_TEST_FFMPEG=ffmpeg,
                IMAGEIO_FFMPEG_EXE=ffmpeg,
                FFMPEG_BINARY=ffmpeg,
            )
        cmd = [python, "-I", "-B", "-X", "utf8", str(HERE / "checks.py"), str(row)]
        try:
            proc = subprocess.run(
                cmd,
                cwd=work,
                env=env,
                timeout=timeout,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
            )
            report = Path(work) / "result.json"
            if proc.returncode or not report.is_file():
                return dict(
                    result,
                    status="failed",
                    reason=f"Worker exit {proc.returncode}: "
                    + proc.stderr.decode("utf8", "replace")[-280:],
                )
            result.update(json.loads(report.read_text(encoding="utf-8")))
            return result
        except subprocess.TimeoutExpired:
            return dict(result, status="failed", reason="Worker timeout")
        except (OSError, ValueError) as err:
            return dict(result, status="failed", reason=str(err)[:300])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--python", default=sys.executable, help="Local Python or venv executable"
    )
    parser.add_argument("--ffmpeg", default="ffmpeg")
    selector = parser.add_mutually_exclusive_group()
    selector.add_argument(
        "--tool", action="append", help="Repeat an external name or catalog row"
    )
    selector.add_argument(
        "--all", action="store_true", help="Check all external tools (default)"
    )
    parser.add_argument(
        "--timeout", type=int, default=60, help="Seconds per child process"
    )
    parser.add_argument("--out", type=Path, help="Unused JSON report path")
    parser.add_argument(
        "--strict", action="store_true", help="Exit 2 if any selected item is skipped"
    )
    opts = parser.parse_args()
    python = shutil.which(opts.python)
    ffmpeg = shutil.which(opts.ffmpeg)
    if not python or opts.timeout <= 0:
        parser.error("Choose an existing Python executable and a positive timeout")
    # Keep the symlink path: resolving a venv's interpreter can lose its pyvenv.cfg.
    python = os.path.abspath(python)
    if ffmpeg:
        ffmpeg = os.path.abspath(ffmpeg)
    if opts.out and opts.out.exists():
        parser.error("Choose a new report filename")
    tools = load()
    if opts.tool:
        matches = {}
        for key in opts.tool:
            selection = [
                t
                for t in tools
                if str(t["row"]) == key or t["name"].casefold() == key.casefold()
            ]
            if len(selection) != 1:
                parser.error(f"Not a unique external tool: {key}")
            matches[selection[0]["row"]] = selection[0]
        tools = list(matches.values())
    if not tools:
        parser.error("No external catalog entries")
    results = [run(python, ffmpeg, t, opts.timeout) for t in tools]
    counts = Counter(t["status"] for t in results)
    payload = {
        "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "counts": counts,
        "results": results,
    }
    if opts.out:
        opts.out.parent.mkdir(parents=True, exist_ok=True)
        with opts.out.open("x", encoding="utf-8") as file:
            json.dump(payload, file, ensure_ascii=False, indent=2)
        payload = {"report": str(opts.out), "counts": counts}
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    if counts["failed"] or (opts.strict and counts["skipped"]):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
