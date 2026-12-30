"""Optional review notes and evidence for the existing Studio continuity file."""

import argparse
import hashlib
import json
import os
import sys
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

KEY = "studio_reviews"


def inside(root, name):
    path = (root / name).resolve()
    if not path.is_relative_to(root):
        raise ValueError(f"Outside the project: {name}")
    return path


def fingerprint(path):
    if not path.is_file():
        return None
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def assess(root, notes):
    """Report only the most recent acceptance of each task. Keep rejected alternatives separate."""
    accepted = {}
    latest = {}
    for note in notes:
        latest[note["task"]] = note
        if note["decision"] == "accept":
            accepted[note["task"]] = note
    status = {}
    cache = {}
    # A recorded dependency can only refer to an earlier revision.
    for note in notes:
        task = note["task"]
        if accepted.get(task) is not note:
            continue
        changed = []
        for name, expected in note["files"].items():
            if name not in cache:
                cache[name] = fingerprint(inside(root, name))
            if not cache[name] or cache[name] != expected:
                changed.append(name)
        dependencies = [
            k
            for k, v in note["after"].items()
            if accepted.get(k, {}).get("id") != v
            or not status.get(k, {}).get("current")
        ]
        status[task] = dict(
            current=not changed and not dependencies,
            revision=note["id"],
            scene=note["scene"],
            evidence=note["evidence"],
            note=note["note"],
            changed=changed,
            check_first=dependencies,
        )
    return dict(
        accepted=status,
        corrections={
            k: r["note"] for k, r in latest.items() if r["decision"] == "reject"
        },
    )


def run(args):
    root = args.project.resolve()
    ledger = inside(root, "briefs/continuity.json")
    if not ledger.is_file() or not (root / "studio.json").is_file():
        raise ValueError(
            "Select an existing Studio project containing studio.json and briefs/continuity.json."
        )
    before = ledger.read_bytes()
    data = json.loads(before.decode("utf-8-sig"))
    notes = data.get(KEY, [])
    if not isinstance(notes, list):
        raise ValueError(
            "Unrecognized review history. Keep the existing ledger intact."
        )
    summary = assess(root, notes)
    if args.action == "status":
        return dict(
            next_task=data.get("next_task"), locked=data.get("locked", []), **summary
        )
    task = args.task.strip()
    if not task or not args.note.strip():
        raise ValueError("Supply the task and observed result.")
    after = {}
    for dep in args.after:
        entry = summary["accepted"].get(dep)
        if dep == task or not entry or not entry["current"]:
            raise ValueError("Review this dependency first: " + dep)
        after[dep] = entry["revision"]
    files = {}

    def track(name):
        p = inside(root, name)
        if p == ledger or p.stat().st_size == 0 or not p.is_file():
            raise ValueError("Use a nonempty versioned project file: " + name)
        key = p.relative_to(root).as_posix()
        files[key] = fingerprint(p)
        return key

    scene = track(args.scene)
    if not scene.lower().endswith(".blend"):
        raise ValueError("Use a saved .blend revision")
    evidence = [track(name) for name in args.proof]
    if scene in evidence:
        raise ValueError("The scene cannot serve as its own preview")
    for name in args.track:
        track(name)
    note = dict(
        id=uuid.uuid4().hex,
        utc=datetime.now(timezone.utc).isoformat(),
        task=task,
        decision=args.action,
        scene=scene,
        evidence=evidence,
        files=files,
        after=after,
        note=args.note.strip(),
    )
    data[KEY] = notes + [note]
    if (
        args.action == "accept"
        and not assess(root, data[KEY])["accepted"][task]["current"]
    ):
        raise ValueError(
            "This would create a circular dependency or the inputs changed during review."
        )
    lock = ledger.with_suffix(".review.lock")
    with lock.open("x") as handle:
        handle.write(str(os.getpid()))
    temp = None
    try:
        if ledger.read_bytes() != before:
            raise ValueError("Continuity changed. Read the new review before writing.")
        with tempfile.NamedTemporaryFile(
            mode="w", dir=ledger.parent, encoding="utf-8", delete=False
        ) as handle:
            temp = Path(handle.name)
            json.dump(data, handle, ensure_ascii=False, indent=2, allow_nan=False)
            handle.write("\n")
        temp.replace(ledger)
    finally:
        if temp:
            temp.unlink(missing_ok=True)
        lock.unlink(missing_ok=True)
    return note


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("status")
    for decision in ("accept", "reject"):
        cmd = commands.add_parser(decision)
        cmd.add_argument("task")
        cmd.add_argument("--scene", required=True)
        cmd.add_argument("--proof", action="append", required=True)
        cmd.add_argument("--track", action="append", default=[])
        cmd.add_argument("--after", action="append", default=[])
        cmd.add_argument("--note", required=True)
    try:
        result = run(parser.parse_args())
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
