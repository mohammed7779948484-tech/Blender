"""One serialized checkpoint chain for both workflows, with explicit dependency checks."""

from .common import (
    ARCH,
    ROOT,
    read,
    write,
    response,
    error,
    metadata,
    now,
    digest,
    require,
    event,
    package,
)
from .contracts import validate
from .projects import reserved
from workflows.architecture_interior.planner import inspect
from shutil import copytree
import uuid


def create(root, spec_path=None, draft_path=None, replace=False):
    info = metadata(root)
    workflow = info["workflow"]
    spec = read(spec_path or root / "model_spec.json")
    draft = read(draft_path or root / "execution_draft.json")
    base = ROOT / "workflows"
    issues = validate(spec, base / workflow / "model_spec.schema.json") + validate(
        draft, base / ARCH / "execution_draft.schema.json"
    )
    if issues:
        return response(diagnostics=issues)
    if workflow == ARCH:
        inspect(spec, issues)
    elements = {e["id"]: e for e in spec["elements"]}
    components = {c["id"]: c for c in draft["components"]}
    if len(elements) != len(spec["elements"]) or len(components) != len(
        draft["components"]
    ):
        issues.append(error("DUPLICATE_ID", "Repeated element or component"))
    if set(elements) != set(components):
        issues.append(
            error(
                "COMPONENT_COVERAGE",
                "Each element needs one component",
                str(sorted(set(elements) ^ set(components))),
            )
        )
    seen = set()
    ordered = []
    out = []
    assigned = set()
    for stage in draft["stages"]:
        name = stage["id"]
        if name in seen:
            issues.append(error("DUPLICATE_ID", "Repeated stage", name))
        if any(dep not in seen for dep in stage["depends_on"]):
            issues.append(error("STAGE_DEPENDENCY", "Dependency must be earlier", name))
        deps = list(
            dict.fromkeys(
                stage["depends_on"] + ([ordered[-1]["id"]] if ordered else [])
            )
        )
        objects = list(stage["expected_objects"])
        for cid in stage["components"]:
            if cid in assigned or cid not in components:
                issues.append(
                    error("STAGE_COVERAGE", "Duplicate or unknown component", cid)
                )
                continue
            item = components[cid]
            if any(d not in assigned for d in item["depends_on"]):
                issues.append(
                    error(
                        "COMPONENT_DEPENDENCY",
                        "Dependency must be in a prior stage",
                        cid,
                    )
                )
            if cid in elements and item["capability"] != elements[cid]["capability"]:
                issues.append(
                    error("CAPABILITY_MISMATCH", "Spec and draft differ", cid)
                )
            out.append(dict(item, stage=name))
            objects.extend(item["expected_objects"])
        assigned.update(stage["components"])
        ordered.append(
            dict(
                stage,
                depends_on=deps,
                owner="Stage_" + name,
                expected_objects=list(dict.fromkeys(objects)),
            )
        )
        seen.add(name)
    if assigned != set(components) or len(out) != len(components):
        issues.append(error("STAGE_COVERAGE", "Assign every component exactly once"))
    for key in seen | set(components):
        if reserved(key) or len(key) > 48:
            issues.append(
                error("IDENTIFIER", "Use portable IDs up to 48 characters", key)
            )
    if issues:
        return response(diagnostics=issues)
    plan = dict(
        schema_version=2 if workflow == ARCH else 5,
        workflow=workflow,
        created_at=now(),
        spec=spec,
        spec_sha256=digest(spec),
        stages=ordered,
        components=out,
        validation=[
            "fresh_reopen",
            "expected_objects",
            "finite_geometry",
            "mesh_validate",
            "project_rules",
            "qa_render",
        ],
        assumptions=list(
            dict.fromkeys(spec.get("assumptions", []) + draft.get("assumptions", []))
        ),
    )
    if workflow == ARCH:
        issues = validate(plan, base / ARCH / "execution_plan.schema.json")
        if issues:
            return response(diagnostics=issues)
    store = root / ".blskill"
    old = store / "plan.json"
    inputs = digest([info, spec, draft])
    prior = read(store / "state.json")
    if old.exists():
        if not replace:
            if (
                prior.get("inputs") == inputs
                and digest(read(old)) == prior.get("plan_hash")
                and read(root / "model_spec.json") == spec
                and read(root / "execution_draft.json") == draft
            ):
                return response(dict(unchanged=True, stages=[s["id"] for s in ordered]))
            return response(
                diagnostics=[
                    error(
                        "PLAN_EXISTS",
                        "Review changes, then plan create --replace to archive old progress",
                    )
                ]
            )
        history = store / "archive" / uuid.uuid4().hex
        history.mkdir(parents=True)
        for p in ("plan.json", "state.json", "inputs.json"):
            write(history / p, read(store / p))
        copytree(store / "receipts", history / "receipts")
    write(root / "model_spec.json", spec)
    write(root / "execution_draft.json", draft)
    write(store / "inputs.json", dict(project=info, spec=spec, draft=draft))
    write(old, plan)
    state = dict(
        phase="planned",
        plan_hash=digest(plan),
        inputs=inputs,
        stages={s["id"]: {"status": "pending"} for s in ordered},
        components={
            cid: "scaffolded"
            for cid in components
            if (package(root) / "components" / (cid + ".py")).is_file()
        },
    )
    write(store / "state.json", state)
    event(root, "plan", plan_hash=state["plan_hash"], replace=replace)
    result = dict(
        stages=list(state["stages"]),
        components=list(components),
        assumptions=plan["assumptions"],
    )
    if workflow == ARCH:
        result["area_m2"] = round(
            spec["envelope"]["width"] * spec["envelope"]["depth"], 3
        )
    return response(result, next_actions=["component sync"])


def current(root):
    store = root / ".blskill"
    require((store / "plan.json").exists(), "PLAN_REQUIRED", "Run plan create first")
    plan = read(store / "plan.json")
    state = read(store / "state.json")
    require(
        digest(plan) == state.get("plan_hash")
        and digest(
            [
                metadata(root),
                read(root / "model_spec.json"),
                read(root / "execution_draft.json"),
            ]
        )
        == state.get("inputs"),
        "PLAN_STALE",
        "Spec, draft, metadata or plan changed. Review and run plan create --replace.",
    )
    return plan, state
