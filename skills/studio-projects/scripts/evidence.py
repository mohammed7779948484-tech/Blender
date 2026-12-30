"""Regenerate the human-readable reference from the reviewed catalogue."""

from collections import Counter
from pathlib import Path
from projects import catalogue

TARGET = Path(__file__).resolve().parents[1] / "references/evidence.md"


def render(rows):
    results = Counter(item["level"] for item in rows)
    files = sum(item["files"] for item in rows)
    guides = sum(item["guide_count"] for item in rows)
    with_guides = sum(bool(item["guide_count"]) for item in rows)
    lines = [
        "# Project evaluation record",
        "",
        f"**{len(rows)} projects** · {results['functional']} functional checks · {results['partial']} partial checks · {results['failed']} failed operations",
        "",
        "These observations come from isolated Linux x64 runs with Blender 5.2.6 LTS, embedded Python 3.13 and separate Python 3.12 or 3.13 environments. The runs used CPU resources. Verify Windows, CUDA and full production scenes on the target machine. Only no-charge operations are in scope. [Local instructions](windows.md) · [Task map](routing.md) · [Machine-readable evidence](observations.json)",
        "",
        f"The source review covered {files:,} regular files across pinned exports. The [guide index](../catalog/guides.json) contains {guides} paths across {with_guides} repositories. The [registry](../catalog/projects.json) records setup, API entry points, checks, restrictions, SHA-256 digests and fallbacks. P046 uses its release branch because the default branch contains documentation.",
        "",
        "A **functional** result establishes one named operation. **Partial** indicates a component check, a reduced workflow or an additional failed step. **Failed** records the attempted operation and its blocker. P069, P070 and P073 now reproduce the failing prerequisite without invoking legacy installers or operators. The other failure probes attempt the operation directly. A successful source probe cannot establish the behavior of another release or the right to redistribute it.",
        "",
        "The registry retains 18 release archives checked against published digests. P051's archive included Git metadata, so its source route is used instead. Thirteen packages have a direct extension installation route. P006, P007, P008, P009, P045, P060, P063 and P078 installed into a temporary Blender extension repository on Linux. A second P063 install reused the existing version. These checks cover installation separately from activation.",
        "",
        "Open a project link for the exact upstream revision or its test link for the Studio probe. Use `show P063` with the corresponding ID for detailed instructions.",
    ]
    sections = {
        1: "Node graphs and geometry",
        12: "Environments, automation and guides",
        23: "Scientific visualization, cameras and rendering",
        30: "Materials, shading and data import",
        37: "Environments, architecture and asset construction",
        54: "Animation and previs",
        63: "Simulation, deformation and interchange",
        80: "Discovery, bridges and workflows",
    }
    for row in rows:
        number = int(row["id"][1:])
        if number in sections:
            lines += [
                "",
                "## " + sections[number],
                "",
                "| Project | Scope | Observed result | Limits and fallback |",
                "|---|---|---|---|",
            ]
        link = f"[{row['id']} · {row['repo']}](https://github.com/{row['repo']}/tree/{row['rev']})"
        scope = (
            f"{row['level'].capitalize()} · [{row['runtime']} test](../{row['probe']})"
        )
        notes = " ".join(
            filter(None, (row.get("local_scope"), row["limits"], row["fallback"]))
        )
        cells = [link, scope, row["result"], notes]
        lines.append(
            "| "
            + " | ".join(x.replace("|", "\\|").replace("\n", " ") for x in cells)
            + " |"
        )
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    TARGET.write_text(render(catalogue()), encoding="utf-8")
