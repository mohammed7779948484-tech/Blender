"""Build the offline project browser from the same records used by the CLI."""

from html import escape
from pathlib import Path
import json
from projects import catalogue
from lookup import browser_matcher

TARGET = Path(__file__).resolve().parents[1] / "references/projects.html"


def card(p, result):
    slug = p["id"]
    owner, name = p["repo"].split("/")
    level = p["level"]
    flags = [k for k in ("gpu", "wheels", "package", "rights_review") if p.get(k)]
    if p.get("guide_count"):
        flags.append("guidance")
    if p.get("package", {}).get("installable"):
        flags.append("extension")
    rows = [
        ("Local operation", p.get("local_scope")),
        ("Observed result", p["result"]),
        ("Scope and limitations", p["limits"]),
        ("Use in production", p["entry"]),
        ("Setup", p["setup"]),
        ("Acceptance check", p["check"]),
        ("Fallback", p["fallback"]),
        ("License", p["license"]),
        ("Rights review", p.get("rights_review")),
        ("Device", p.get("gpu")),
        ("Upstream guidance", p.get("guidance")),
        ("Retest scope", p.get("diagnostic")),
        ("Reference host", " ".join(result["host"])),
        ("Reference evidence", " ".join(result["evidence"]) or result.get("error")),
    ]
    if hint := p.get("context7"):
        flags.append("context7")
        label = "Public index match"
        if hint["evidence"] == "docs":
            flags.append("docs")
            label = "Documentation retrieved"
        rows.append(("Context7", f"{label} · {hint['library_id']}"))
        rows.append(("Suggested API question", hint["topic"]))
    if p.get("wheels"):
        rows.append(
            (
                "Wheel requirements",
                f"Python {p['wheel_python']} · " + ", ".join(p["wheels"]),
            )
        )
    if a := p.get("package"):
        path = "Extension installer" if a["installable"] else "Manual setup"
        rows.append(
            (
                "Release",
                f"{a['tag']} · {path} · Linux installation {a['linux_install_test']}. "
                + a.get("note", ""),
            )
        )
    fields = "".join(
        f"<dt>{escape(label)}</dt><dd>{escape(value)}</dd>"
        for label, value in rows
        if value
    )
    terms = escape(" ".join([slug, p["repo"], p["tags"], p["use"], p["entry"]]).lower())
    src = escape(f"https://github.com/{p['repo']}/tree/{p['rev']}")
    cli = "py -3 -B skills/studio-projects/scripts/projects.py "
    commands = [cli + "show " + slug, cli + "docs " + slug]
    if p.get("guide_count"):
        commands.append(cli + "guides " + slug)
    commands.append(cli + "test " + slug + (" --with-deps" if p.get("wheels") else ""))
    return f"""<details data-status="{level}" data-terms="{terms}" data-flags="{" ".join(flags)}" id="{slug}">
<summary><span class="id">{slug}</span><div class="repo"><b>{escape(name)}</b><small>{escape(owner)} · {p["runtime"].title()}</small></div>
<span class="use">{escape(p["use"])}</span><span class="status {level}">{level.title()}</span><span class="plus" aria-hidden="true"></span></summary>
<section><dl>{fields}</dl><p><a href="{src}">Source at {p["rev"][:10]}</a> · {p["files"]:,} files · {p["size"] / 1e6:.2f} MB · {p["guide_count"]} indexed guides</p>
<h3>Review from the studio root</h3><pre>{escape(chr(10).join(commands))}</pre></section></details>"""


def render(rows):
    observed = json.loads((TARGET.parent / "observations.json").read_text("utf-8"))[
        "results"
    ]
    by_id = {r["id"]: r for r in observed}
    cards = "\n".join(card(p, by_id[p["id"]]) for p in rows)
    stats = "".join(
        f'<option value="{k}">{k.title()} ({sum(p["level"] == k for p in rows)})</option>'
        for k in ("functional", "partial", "failed")
    )
    return (
        HEAD.replace("{{stats}}", stats).replace("{{count}}", str(len(rows)))
        + cards
        + TAIL.replace("{{matcher}}", browser_matcher())
    )


HEAD = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Blender AI Studio · Project browser</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f5f2;color:#152f33;font:16px/1.53 "Segoe UI",Arial,sans-serif}
header{background:#113538;color:white;border-top:6px solid #fe7347}header>div,main{max-width:1180px;width:94%;margin:auto}
header>div{padding:42px 0 34px}strong,.id,h3{font:600 13px/1.42 Consolas,monospace;text-transform:uppercase;letter-spacing:1px}
strong{color:#ffae82}h1{font-size:clamp(34px,4.6vw,57px);font-weight:550;line-height:1.07;letter-spacing:-.04em;margin:10px 0 14px}
header p{max-width:760px;margin:0;color:#d9ebe7}main{padding-bottom:66px}
form{display:flex;flex-wrap:wrap;gap:12px;align-items:end;padding:22px 0 10px}label{flex:1;min-width:173px;font-weight:600;font-size:14px}
label:first-child{flex:2}input,select,button{display:block;width:100%;border:1px solid #bed2cf;border-radius:6px;padding:0 12px;color:#152f33;background:white;height:44px;font:16px "Segoe UI",Arial,sans-serif;margin-top:5px}
button{color:white;background:#16474a;width:auto;cursor:pointer;padding:0 22px}
aside{margin:8px 0 18px;font-size:14px;color:#395757}output{font-weight:bold;color:#172e2e}
details{border-bottom:1px solid #cfddda;background:white}summary{cursor:pointer;list-style:none;padding:17px 20px;display:grid;grid-template-columns:55px minmax(0,1.15fr) minmax(0,2fr) 98px 14px;align-items:center;gap:18px}
summary::-webkit-details-marker{display:none}summary:hover,details[open] summary{background:#e8f1ee}.id,small{color:#456364}small{display:block;margin-top:2px}.repo,dd{overflow-wrap:anywhere}
.use{font-size:15px}.status{font-size:13px;font-weight:650;padding:4px 8px;text-align:center;border-radius:4px}
.functional{color:#125846;background:#daf2e7}.partial{color:#745209;background:#fcf1d3}.failed{color:#983829;background:#ffe4dd}
.plus:after{content:"+";font-size:20px}details[open] .plus:after{content:"−"}section{padding:12px 7% 26px;border-left:3px solid #ed7042}
dl{display:grid;grid-template-columns:165px 1fr;gap:12px 20px}dt{font-weight:620}dd{margin:0}a{color:#006961;text-underline-offset:3px}
pre{padding:15px;overflow:auto;background:#143438;color:#f5fcf8;border-radius:4px;font-size:14px}h3{margin:22px 0 0}
@media(max-width:750px){summary{grid-template-columns:1fr 86px 10px;padding:15px;gap:6px 12px}.repo,.use{grid-column:1/-1}.status{grid-column:2;grid-row:1}.plus{grid-column:3;grid-row:1}dl{display:block}dt{margin:12px 0 2px}section{padding:10px 4% 18px}button{width:100%}}
</style>
<header><div><strong>Blender AI Studio / 6.1</strong><h1>Project browser</h1>
<p>Only the listed no-charge operations are in scope. Expand a project for measurements, setup, license notes and a fallback. Reference tests ran on Linux and CPU. Verify Windows and GPU behavior on the target machine.</p></div></header>
<main><form id="filters">
<label>Search projects<input type="search" id="query" placeholder="Building, fluid, shader, P063…" autocomplete="off"></label>
<label>Evidence<select id="status"><option value="">All results</option>{{stats}}</select></label>
<label>Capability<select id="flag"><option value="">All capabilities</option><option value="context7">Context7 index match</option><option value="docs">Context7 docs retrieved</option><option value="guidance">Indexed guides</option><option value="gpu">GPU considerations</option><option value="extension">Extension installer</option><option value="package">Verified ZIP</option><option value="wheels">Wheel plan</option><option value="rights_review">Rights review</option></select></label>
<button type="reset">Clear filters</button></form>
<aside><output id="found" aria-live="polite">{{count}} of {{count}}</output> · Functional covers the stated operation. Partial covers a smaller component. Failed identifies a reproduced blocker.</aside>
"""
TAIL = """
<p id="none" hidden>No matching projects. Try a shorter search or clear the filters.</p>
</main>
<script>
{{matcher}}
const all = Array.from(document.querySelectorAll("details"));
const byId = id => document.getElementById(id);
function filterProjects() {
 const query = byId("query").value.trim();
 const exact = /^p?[0-9]+$/i.test(query) ? "P" + query.replace(/^p/i, "").padStart(3, "0") : "";
 const groups = exact ? [] : parseQuery(query);
 const status = byId("status").value, flag = byId("flag").value;
 const allowed = all.filter(p => (!exact || p.id === exact) &&
   (!status || p.dataset.status === status) && (!flag || p.dataset.flags.split(" ").includes(flag)));
 const scores = new Map(allowed.map(p => [p, matchedWords(groups, p.querySelector(".repo").textContent, p.dataset.terms)]));
 const best = Math.max(0, ...scores.values()), partial = best < groups.length;
 let count = 0;
 for (const project of all) {
   project.hidden = !scores.has(project) || scores.get(project) !== best || (partial && !best);
   if (!project.hidden) count++;
 }
 byId("found").textContent = count+" of "+all.length+
   (partial && best ? " · Partial match, "+best+" of "+groups.length+" words" : "");
 byId("none").hidden = count !== 0;
}
byId("filters").addEventListener("input",filterProjects);
byId("filters").addEventListener("submit",e => e.preventDefault());
byId("filters").addEventListener("reset",() => setTimeout(filterProjects,0));
const selected = all.find(el => el.id === location.hash.slice(1));
if (selected) selected.open = true;
filterProjects();
</script></html>
"""

if __name__ == "__main__":
    TARGET.write_text(render(catalogue()), encoding="utf-8")
