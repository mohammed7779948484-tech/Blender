"""Internal entry. Only called in a disposable process."""

import bpy, sys, os, json, platform, importlib.util
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalogue as c

if (
    not bpy.app.background
    or bpy.data.filepath
    or os.environ.get("STUDIO_FIXTURE") != "1"
):
    raise RuntimeError(
        "Probe must be run via verify.py with factory startup in background mode."
    )
mode, report = sys.argv[sys.argv.index("--") + 1 :]
library = c.libs()
import addon_utils

addons = {m.__name__ for m in addon_utils.modules(refresh=True)}
info = dict(
    blender=bpy.app.version_string,
    exe=bpy.app.binary_path,
    python=sys.version.split()[0],
    platform=platform.system(),
    machine=platform.machine(),
    library=str(library),
    scripts=bpy.utils.user_resource("SCRIPTS"),
    python_exe=sys.executable,
)
if mode == "inventory":
    import numpy

    info["numpy"] = numpy.__version__
    info["addons"] = sorted(addons)
    info["enabled"] = sorted(bpy.context.preferences.addons.keys())
    info["modules"] = {}
    for t in c.rows():
        name = t.get("module")
        if not name or t["route"] in ["external", "reference"]:
            continue
        try:
            info["modules"][name] = (
                name in addons
                or name in sys.modules
                or bool(
                    importlib.util.find_spec(name.split(".")[0])
                    if not name.startswith("bl_ext.")
                    else False
                )
            )
        except (ValueError, ImportError):
            info["modules"][name] = False
else:
    t = c.pick(mode)
    if t["row"] in (32, 57) and (library / "typing_extensions.py").exists():
        # The isolated CAD worker needs the newer pure Python typing API.
        sys.path.insert(0, str(library))
        sys.modules.pop("typing_extensions", None)
    info.update(row=t["row"], name=t["name"])
    try:
        from probes import modeling, creation, pipeline
        from probes.extras import PROBES as extra

        checks = {**modeling.PROBES, **creation.PROBES, **pipeline.PROBES, **extra}
        mod = t.get("module")
        if (
            mod
            and mod.startswith("bl_ext.blender_org.")
            and mod not in addons
            and mod.replace("blender_org", "user_default") in addons
        ):
            mod = mod.replace("blender_org", "user_default")
        if t["route"] not in ["background", "candidate"]:
            info.update(status="skipped", reason="route " + t["route"])
        elif t["name"] not in checks:
            info.update(status="skipped", reason="dedicated fixture required")
        elif mod and mod.startswith("bl_ext.") and mod not in addons:
            info.update(status="missing", reason=mod)
        elif (
            mod
            and t["route"] == "candidate"
            and mod not in addons
            and importlib.util.find_spec(mod.split(".")[0]) is None
        ):
            # Legacy add-ons have no bl_ext prefix. Absent is not a failed operation.
            info.update(status="missing", reason=mod)
        else:
            if mod in addons and not addon_utils.check(mod)[1]:
                if not addon_utils.enable(mod, default_set=True):
                    raise RuntimeError("Cannot enable " + mod)
            evidence = checks[t["name"]]()
            if not evidence:
                raise AssertionError("no observed output")
            info.update(status="passed", evidence=str(evidence))
    except ModuleNotFoundError as e:
        info.update(status="missing", reason=str(e))
    except Exception as e:
        info.update(status="failed", reason=type(e).__name__ + ": " + str(e))
Path(report).write_text(json.dumps(info, ensure_ascii=False), encoding="utf-8")
