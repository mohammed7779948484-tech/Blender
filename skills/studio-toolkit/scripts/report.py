"""Generate a self-contained searchable catalogue from local JSON probe reports."""

import argparse, html, json
from pathlib import Path
from lookup import browser_matcher
from catalogue import rows

ROUTES = {
    "background": "Blender background",
    "ui": "Blender UI",
    "hold": "On hold",
    "external": "External process",
    "reference": "Connection reference",
    "candidate": "Candidate",
}
STATUS = {
    "passed": "Passed",
    "missing": "Unavailable",
    "skipped": "Skipped",
    "failed": "Failed",
    "planned": "Dry run",
    "unknown": "No result",
}


def esc(s):
    return html.escape(str(s or ""))


def render(records, title):
    entries = rows()
    count = sum(records.get(t["row"], {}).get("status") == "passed" for t in entries)
    candidates = sum(t["route"] == "candidate" for t in entries)
    connections = sum(t["route"] == "reference" for t in entries)
    retained = len(entries) - candidates - connections
    parts = [
        """<!doctype html><html lang="en" dir="ltr"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Blender AI Studio | Tool catalogue</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#16353b;background:#eff2ed;font:17px/1.7 "Segoe UI",Tahoma,Arial,sans-serif}
main{width:min(1020px,93%);margin:0 auto 50px}header{background:#12353b;color:white;padding:28px 5%;border-top:5px solid #ff7950;border-radius:0 0 24px 24px}
h1{font-size:clamp(1.6rem,5vw,2.4rem);line-height:1.35;margin:12px 0}p{margin:6px 0}header p{color:#d0e5e3;font-size:.95rem}
sup{font-size:.77em;letter-spacing:2px;color:#ffaf83}nav{display:flex;gap:8px;flex-wrap:wrap;position:sticky;top:0;padding:16px 0;background:#eff2ed;z-index:2}
input,select{min-width:0;border:1px solid #bed3d1;color:#153a40;background:white;border-radius:10px;padding:12px;font:inherit;font-size:.9em}input{flex:2 0 32%;width:100%}select{flex:1}
details{border-radius:14px;background:white;margin:8px 0;overflow:hidden;border:1px solid #dae3df}summary{cursor:pointer;display:grid;align-items:center;gap:12px;grid-template-columns:42px minmax(0,1fr) 150px 110px;padding:16px}
summary:hover{background:#fafcf9}summary:before{content:attr(data-index);font:14px monospace;color:#637c7c}bdi{font-size:1.07rem}small,em{display:block;color:#4b6a6e;font-size:14px;font-style:normal}
em{display:inline-block}article{padding:18px 7%;border-top:1px solid #e6eeea;background:#fcfdfc;overflow-wrap:anywhere}code{display:block;background:#193b40;color:#e5efee;padding:10px 14px;border-radius:8px;direction:ltr;white-space:pre-wrap;overflow-wrap:anywhere}
span{border-radius:28px;text-align:center;padding:5px 8px;font-size:.8rem;background:#edf2f2}span.passed{background:#d9f3e7;color:#095734}span.missing{background:#fff0d9;color:#754420}span.failed{background:#ffdfdc}a{color:#086856}#count{font-weight:bold;font-size:15px;margin:2px 6px}
@media(max-width:680px){nav{position:static}input{flex-basis:100%}summary{grid-template-columns:minmax(0,1fr) auto}summary:before,em{display:none}header{padding:22px}summary small{font-size:13px}}
</style><main><header><sup dir="ltr">BLENDER AI STUDIO &nbsp; / &nbsp; TOOLKIT</sup><h1>Blender tool catalogue</h1>""",
        f"<p>{esc(title)}</p><p>{retained} retained records · {candidates} candidates · {connections} connection references</p><p>{count} tools passed a specific check. Expand a row for evidence, requirements and a fallback. Verify the operation on your device before use.</p></header>",
        '<nav><input id="q" type="search" aria-label="Search tools" placeholder="Search by tool, task or row number"><select aria-label="Route" id="route"><option value="">All routes</option>',
        *[f'<option value="{k}">{v}</option>' for k, v in ROUTES.items()],
        '</select><select id="state" aria-label="Status"><option value="">All results</option>',
        *[f'<option value="{k}">{v}</option>' for k, v in STATUS.items()],
        '</select></nav><div id="count" aria-live="polite"></div>',
    ]
    for t in entries:
        key = t["row"]
        r = records.get(key, {})
        status = r.get("status", "unknown")
        route = t["route"]
        detail = r.get("evidence") or r.get("reason") or "No local check recorded."
        if detail in ROUTES:
            detail = ROUTES[detail]
        parts.append(
            f'<details data-route="{route}" data-status="{esc(status)}"><summary data-index="{key}"><div><bdi>{esc(t["name"])}</bdi><small>{esc(t["description"])}</small></div><em>{ROUTES[route]}</em><span class="{esc(status)}">{STATUS.get(status, "—")}</span></summary><article>'
        )
        if t["call"]:
            parts.append(f"<p>Call pattern</p><code>{esc(t['call'])}</code>")
        for title_, value in [
            ("Requirements", t["requires"]),
            ("Acceptance test", t["check"]),
            ("Probe result", detail),
            ("Fallback", t["fallback"]),
            ("Source", t.get("install", {}).get("from")),
        ]:
            parts.append(f"<p><b>{title_}</b> · <bdi>{esc(value)}</bdi></p>")
        script = {
            "background": "verify",
            "candidate": "verify",
            "external": "external/verify",
            "ui": "ui/verify",
        }.get(route)
        if script:
            command = f"py -3 scripts/{script}.py --tool {key}" + (
                "" if route == "ui" else f" --out check-{key}.json"
            )
            parts.append(f"<p>Run from studio-toolkit</p><code>{command}</code>")
        link = t.get("link")
        if link and link.startswith("https://"):
            parts.append(
                f'<a href="{esc(link)}" target="_blank" rel="noopener noreferrer">Source ↗</a>'
            )
        parts.append("</article></details>")
    parts.append("</main><script>" + browser_matcher())
    parts.append(r"""
const el=id=>document.getElementById(id),items=[...document.querySelectorAll('details')];
function filterRows(){let n=0,term=el('q').value.trim(),route=el('route').value,state=el('state').value;
 const row=/^[0-9]+$/.test(term),groups=row?[]:parseQuery(term);
 const allowed=items.filter(d=>(!route||route===d.dataset.route)&&(!state||state===d.dataset.status)&&(!row||d.firstElementChild.dataset.index===term));
 const scores=new Map(allowed.map(d=>[d,matchedWords(groups,d.querySelector('bdi').textContent,d.textContent)]));
 const best=Math.max(0,...scores.values()),partial=best<groups.length;
 for(const d of items){d.hidden=!scores.has(d)||scores.get(d)!==best||partial&&!best;if(!d.hidden)n++}
 el('count').textContent=n+' of '+items.length+' records'+(partial&&best?' · Partial match, '+best+' of '+groups.length+' words':'')}
for(const id of ['q','route','state'])el(id).addEventListener('input',filterRows);filterRows()
</script></html>""")
    return "".join(parts)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--report", type=Path, action="append", required=True)
    p.add_argument("--title", default="Selected probe reports")
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    records = {}
    for file in a.report:
        for record in json.loads(file.read_text("utf-8"))["results"]:
            records[record["row"]] = record
    with a.out.open("x", encoding="utf-8") as f:
        f.write(render(records, a.title))
