"""Look up a capability without invoking Blender or assuming it is available."""

import argparse, json, subprocess, sys
from pathlib import Path
from catalogue import rows, output
from api_terms import catalogue_terms

p = argparse.ArgumentParser()
p.add_argument("query", nargs="?", default="")
p.add_argument(
    "--route",
    choices=["background", "external", "ui", "hold", "candidate", "reference"],
)
p.add_argument("--report", type=Path, action="append", default=[])
p.add_argument("--passed", action="store_true")
p.add_argument("--details", action="store_true")
p.add_argument(
    "--projects",
    action="store_true",
    help="Search the separate upstream project inventory",
)
a = p.parse_args()
if a.projects:
    if a.route or a.report or a.passed or (a.details and not a.query):
        p.error("Project search accepts a query and optional --details for one project")
    cli = Path(__file__).resolve().parents[2] / "studio-projects/scripts/projects.py"
    raise SystemExit(
        subprocess.call(
            [sys.executable, "-B", str(cli), "show" if a.details else "find", a.query]
        )
    )
if a.passed and not a.report:
    p.error("Supply a local --report before filtering passes")
status = {}
for f in a.report:
    report = json.loads(f.read_text("utf-8-sig"))
    if report.get("scope", "").startswith("Reference run"):
        p.error("Use a fresh device report, not a reference archive.")
    for r in report["results"]:
        if r.get("reason") in ("ui", "external", "hold", "reference"):
            continue
        status[r["row"]] = r
q = a.query.casefold()
# Preserve literal API names and support translated keywords in mixed queries.
terms = catalogue_terms(q)
matches = []
for t in rows():
    if a.route and a.route != t["route"]:
        continue
    if q.isdigit():
        if str(t["row"]) != q:
            continue
    else:
        fields = " ".join(
            str(t.get(c, ""))
            for c in ("name", "description", "call", "domain", "module")
        ).casefold()
        if not all(any(term in fields for term in group) for group in terms):
            continue
    r = status.get(t["row"], {})
    if a.passed and r.get("status") != "passed":
        continue
    if a.details:
        matches.append(dict(t, local=r))
    else:
        matches.append(
            [
                t["row"],
                t["name"],
                t["route"],
                r.get("status", "unknown"),
                t["description"],
            ]
        )
output(matches)
