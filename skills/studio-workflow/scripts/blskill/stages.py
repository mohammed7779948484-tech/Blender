"""Recompute progress from files and receipts instead of trusting saved status labels."""

import uuid
from pathlib import Path
from .common import (
    ROOT,
    TOOLKIT,
    metadata,
    package,
    digest,
    sha,
    write,
    require,
    event,
    response,
    now,
)
from .planning import current
from .runtime import run, publish, mesh_report


def checkpoint(root, name):
    return root / "output/blend/stages" / (name + ".blend")


def preview(root, name):
    return root / "output/renders/stages" / (name + ".png")


def receipt(root, label):
    return root / ".blskill/receipts" / (label + ".json")


def final(root):
    return root / "output/blend/model.blend"


def proof(root, state, label, data):
    path = receipt(root, label)
    write(path, data)
    state[label] = sha(path)


def shared(root):
    info = metadata(root)
    base = Path(info["base"]) if info["base"] else None
    src = package(root) / "components"
    items = [
        p
        for p in (root / "src").rglob("*.py")
        if p.parent != src or p.name == "__init__.py"
    ]
    items += [
        p
        for p in (root / "assets").rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    ]
    files = {p.relative_to(root).as_posix(): sha(p) for p in sorted(items)}
    files.update(
        {f"toolkit/{p.name}": sha(p) for p in (TOOLKIT / "studio_tools").glob("*.py")}
    )
    files["worker"] = sha(ROOT / "scripts/blskill/worker.py")
    files["settings"] = sha(root / "studio.json")
    files["input"] = sha(base) if base else None
    return digest(files)


def fingerprint(root, stage, common):
    parts = {
        cid: sha(package(root) / "components" / (cid + ".py"))
        for cid in stage["components"]
    }
    return digest([common, parts, stage]) if all(parts.values()) else None


def record_status(root, stage, r, fp):
    name = stage["id"]
    status = r["status"]
    if status == "pending":
        return status
    if not fp or r.get("fingerprint") != fp:
        return "stale"
    if not r.get("blend_sha256") or r["blend_sha256"] != sha(checkpoint(root, name)):
        return "needs_rebuild"
    if status == "rejected":
        return status
    steps = {"built": 1, "validated": 2, "previewed": 3, "accepted": 4}
    if status not in steps:
        return "stale"
    for action in ["build", "validate", "preview", "accept"][: steps[status]]:
        label = "stage_" + name + "_" + action
        if not r.get(label) or sha(receipt(root, label)) != r[label]:
            return "stale"
        if action == "preview" and (
            not r.get("preview_sha256")
            or sha(preview(root, name)) != r["preview_sha256"]
        ):
            return "stale"
    return status


def inspect(root, plan, state):
    common = shared(root)
    result = {}
    ready = True
    for s in plan["stages"]:
        name = s["id"]
        r = state["stages"][name]
        value = record_status(root, s, r, fingerprint(root, s, common))
        result[name] = value if ready or value == "pending" else "stale"
        ready = ready and value == "accepted"
    return result


def final_state(root, state, values):
    result = {k: False for k in ["build", "validate", "qa", "review"]}
    if not all(v == "accepted" for v in values.values()):
        return result
    f = state.get("final", {})
    if not f.get("blend") or sha(final(root)) != f["blend"]:
        return result
    for key in result:
        if not f.get(key) or f[key] != sha(receipt(root, key)):
            break
        if key in ("validate", "qa"):
            paths = f.get("reports" if key == "validate" else "images", {})
            if key == "validate" and "output/reports/mesh_samples.json" not in paths:
                break
            if key == "qa" and (
                len(paths) != 4
                or {Path(x).name for x in paths}
                != {"top.png", "front.png", "clay.png", "hero.png"}
            ):
                break
            if any(
                not expected or sha(root / path) != expected
                for path, expected in paths.items()
            ):
                break
        result[key] = True
    return result


NEXT = {
    "pending": "build",
    "needs_rebuild": "build",
    "stale": "build",
    "rejected": "build",
    "built": "validate",
    "validated": "preview",
    "previewed": "accept",
}


def status(root, brief=False):
    if not (root / ".blskill/plan.json").is_file():
        return response(dict(stage="initialized"), next_actions=["plan create"])
    plan, state = current(root)
    values = inspect(root, plan, state)
    nxt = next((k for k, v in values.items() if v != "accepted"), None)
    checks = final_state(root, state, values)
    next_action = (
        "stage " + NEXT[values[nxt]] + " " + nxt
        if nxt
        else next((k for k, v in checks.items() if not v), None)
    )
    if brief and nxt:
        s = next(s for s in plan["stages"] if s["id"] == nxt)
        items = [c for c in plan["components"] if c["id"] in s["components"]]
        objects = [e for e in plan["spec"]["elements"] if e["id"] in s["components"]]
        return response(
            dict(
                deliverable=nxt,
                method=s["method"],
                components=items,
                elements=objects,
                protect=s["depends_on"],
                expected=s["expected_objects"],
                checks=s["validation"],
                preview=s["preview"],
                prior_feedback=state["stages"][nxt].get("reason"),
            ),
            next_actions=[next_action],
        )
    if brief:
        return response(
            dict(deliverable="final", checks=checks),
            next_actions=[next_action] if next_action else [],
        )
    missing = []
    progress = {}
    for c in plan["components"]:
        cid = c["id"]
        if not (package(root) / "components" / (cid + ".py")).is_file():
            missing.append(cid)
        elif values[c["stage"]] != "accepted":
            progress[cid] = (
                "scaffolded" if values[c["stage"]] == "pending" else values[c["stage"]]
            )
    return response(
        dict(
            project=str(root),
            workflow=plan["workflow"],
            stage="working" if nxt else "complete" if not next_action else "finishing",
            stages=values,
            next_stage=nxt,
            missing_components=missing,
            components_in_progress=progress,
            last_build_ok=checks["build"],
            last_validation_ok=checks["validate"],
            last_qa_ok=checks["qa"],
            reviewed=checks["review"],
        ),
        next_actions=[next_action] if next_action else [],
    )


def invalidate(plan, state, index):
    for s in plan["stages"][index + 1 :]:
        state["stages"][s["id"]] = {"status": "pending"}
    state.pop("final", None)


def perform(root, name, action, note=None):
    plan, state = current(root)
    names = [s["id"] for s in plan["stages"]]
    require(name in names, "STAGE_UNKNOWN", "Choose a planned stage", name)
    idx = names.index(name)
    stage = plan["stages"][idx]
    r = state["stages"][name]
    path = checkpoint(root, name)
    img = preview(root, name)
    values = inspect(root, plan, state)
    for dep in stage["depends_on"]:
        require(
            values[dep] == "accepted",
            "DEPENDENCY",
            "Predecessor needs current acceptance",
            dep,
        )
    allowed = {
        "validate": ("built", "validated", "previewed", "accepted"),
        "preview": ("validated", "previewed", "accepted"),
        "accept": ("previewed",),
        "reject": ("previewed", "accepted"),
    }
    if action != "build":
        require(
            values[name] in allowed[action],
            "STAGE_STALE",
            "Wrong order or stale evidence. Consult status.",
            name,
        )
    if action in ("accept", "reject"):
        require(
            note and note.strip(),
            "REVIEW_REQUIRED",
            "Inspect the PNG and record the observed result with --note",
            str(img),
        )
    label = "stage_" + name + "_" + action
    fp = fingerprint(root, stage, shared(root))
    require(
        fp,
        "COMPONENTS_MISSING",
        "Run component sync and implement missing components",
        name,
    )
    old = metadata(root)["base"]
    origin = checkpoint(root, names[idx - 1]) if idx else (Path(old) if old else None)
    if action in ("accept", "reject"):
        result = dict(
            ok=True,
            stage=name,
            note=note.strip(),
            time=now(),
            fingerprint=fp,
            preview_sha256=r["preview_sha256"],
            blend_sha256=r["blend_sha256"],
        )
        r["status"] = "accepted" if action == "accept" else "rejected"
        if action == "reject":
            r["reason"] = note.strip()
    else:
        target = {"build": path, "preview": img, "validate": None}[action]
        tmp = (
            target.with_name("temp_" + uuid.uuid4().hex + target.suffix)
            if target
            else root / "output/reports"
        )
        source = origin if action == "build" else path
        source_sha = sha(source) if source else None
        try:
            result = run(root, action, tmp, source, name)
            require(
                not source or sha(source) == source_sha,
                "SOURCE_CHANGED",
                "Input changed while Blender was running",
            )
            current(root)
            require(
                fp == fingerprint(root, stage, shared(root)),
                "SOURCE_CHANGED",
                "Project code changed during operation",
            )
            if not result["ok"]:
                write(receipt(root, label + "_failed"), result)
                event(root, "failed", stage=name, operation=action)
                if action != "build":
                    r["status"] = "rejected"
                    r["reason"] = "Failed " + action
                    invalidate(plan, state, idx)
                    write(root / ".blskill/state.json", state)
                return response(dict(log=result["log"]), result["diagnostics"])
            if target:
                publish(root, tmp, target)
        finally:
            if target:
                tmp.unlink(missing_ok=True)
        if action == "build":
            r.clear()
            r.update(status="built", fingerprint=fp, blend_sha256=sha(path))
        elif action == "validate":
            r["status"] = "validated"
            for stale in ("preview", "accept"):
                r.pop("stage_" + name + "_" + stale, None)
        else:
            r.pop("stage_" + name + "_accept", None)
            r.update(status="previewed", preview_sha256=sha(img))
            result.update(inspect=str(img), preview_sha256=sha(img))
        result.update(blend_sha256=r["blend_sha256"], fingerprint=fp)
    invalidate(plan, state, idx)
    proof(root, r, label, result)
    write(root / ".blskill/state.json", state)
    event(root, action, stage=name, blend_sha256=r["blend_sha256"], note=note)
    return response(
        dict(
            status=r["status"],
            **{k: v for k, v in result.items() if k not in ("diagnostics", "ok")},
        ),
        next_actions=status(root)["next_actions"],
    )


def finish(root, action, note=None, required=False):
    plan, state = current(root)
    values = inspect(root, plan, state)
    require(
        all(v == "accepted" for v in values.values()),
        "STAGES_INCOMPLETE",
        "Consult status and accept each current stage first",
    )
    checks = final_state(root, state, values)
    order = ["build", "validate", "qa", "review"]
    for key in order[: order.index(action)]:
        require(checks[key], "PREREQUISITE", "Run " + key + " again")
    f = state.setdefault("final", {})
    for key in order[order.index(action) :]:
        f.pop(key, None)
    target = final(root)
    if action == "review":
        require(
            note and note.strip(),
            "REVIEW_REQUIRED",
            "Inspect all four PNG files and record findings with --note",
        )
        result = dict(ok=True, time=now(), note=note.strip(), images=f["images"])
    else:
        src = (
            checkpoint(root, plan["stages"][-1]["id"]) if action == "build" else target
        )
        original = sha(src)
        if action == "qa":
            dest = root / "output/renders" / ("qa_" + uuid.uuid4().hex[:10])
            dest.mkdir()
        elif action == "build":
            dest = target.with_name("temp_" + uuid.uuid4().hex + ".blend")
        else:
            dest = root / "output/reports" / ("samples_" + uuid.uuid4().hex + ".json")
        try:
            result = run(root, "promote" if action == "build" else action, dest, src)
            current(root)
            require(
                sha(src) == original and inspect(root, plan, state) == values,
                "SOURCE_CHANGED",
                "Project changed while Blender was running",
            )
            if not result["ok"]:
                write(receipt(root, action + "_failed"), result)
                return response(dict(log=result["log"]), result["diagnostics"])
            if action == "build":
                publish(root, dest, target)
                f["blend"] = sha(target)
                result.update(blend=str(target))
            elif action == "validate":
                report = mesh_report(root, dest, required)
                sample = root / "output/reports/mesh_samples.json"
                publish(root, dest, sample)
                f["reports"] = {"output/reports/mesh_samples.json": sha(sample)}
                if report["status"] == "measured":
                    f["reports"]["output/reports/trimesh.json"] = sha(
                        root / "output/reports/trimesh.json"
                    )
                result.update(mesh_summary=report)
            else:
                images = {
                    p.relative_to(root).as_posix(): sha(p) for p in dest.glob("*.png")
                }
                require(
                    {Path(k).stem for k in images} == {"top", "front", "hero", "clay"},
                    "QA_INCOMPLETE",
                    "Missing QA views",
                )
                f["images"] = images
                result["inspect"] = list(images)
        finally:
            if action != "qa":
                dest.unlink(missing_ok=True)
            write(root / ".blskill/state.json", state)
    result["blend_sha256"] = f["blend"]
    proof(root, f, action, result)
    event(root, action, blend_sha256=f["blend"], note=note)
    write(root / ".blskill/state.json", state)
    return response(
        {k: v for k, v in result.items() if k not in ("diagnostics", "ok")},
        next_actions=status(root)["next_actions"],
    )
