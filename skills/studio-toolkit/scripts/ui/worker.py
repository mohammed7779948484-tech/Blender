"""Private Blender UI entry point. Never run from a user's current scene."""

import os
from pathlib import Path
import sys
import json


def main():
    import bpy

    root = Path.cwd().resolve()
    row, token = sys.argv[sys.argv.index("--") + 1 :]
    if (
        sys.platform != "win32"
        or bpy.app.background
        or bpy.data.filepath
        or not root.name.startswith("studio-ui-")
        or len(token) != 32
        or token != os.environ.get("STUDIO_UI_FIXTURE")
        or "--factory-startup" not in sys.argv
        or "--offline-mode" not in sys.argv
        or "--disable-autoexec" not in sys.argv
        or Path(bpy.utils.user_resource("CONFIG")).resolve() != root / "config"
        or Path(bpy.utils.user_resource("EXTENSIONS")).resolve() != root / "extensions"
    ):
        raise RuntimeError(
            "Run via scripts/ui/verify.py --apply in an isolated factory process only."
        )
    sys.dont_write_bytecode = True
    here = Path(__file__).resolve().parent
    sys.path[:0] = [str(here), str(here.parent)]
    import addon_utils
    import catalogue
    import checks

    # No startup file, preferences, or existing extension installations are written.
    row = int(row)
    data = catalogue.pick(row)
    if data["route"] != "ui":
        raise RuntimeError("This worker only accepts UI tasks")
    result = dict(
        row=row,
        token=token,
        blender=bpy.app.version_string,
        exe=bpy.app.binary_path,
        python=sys.version.split()[0],
        platform="Windows",
    )
    test = checks.execute(row)
    state = {}

    def prepare():
        window = bpy.context.window_manager.windows[0]
        area = max(window.screen.areas, key=lambda a: a.width * a.height)
        window.scene = bpy.data.scenes.new("Disposable")
        area.type = (
            "NODE_EDITOR"
            if row in {73, 86, 127}
            else "CLIP_EDITOR"
            if row == 18
            else "VIEW_3D"
        )
        if area.type == "NODE_EDITOR":
            area.ui_type = "ShaderNodeTree"
            area.spaces.active.shader_type = "OBJECT"
        state.update(window=window, area=area)
        module = data.get("module")
        if module:
            available = {m.__name__ for m in addon_utils.modules(refresh=True)}
            if module not in available:
                raise ModuleNotFoundError(
                    f"{module} missing or incompatible in isolated profile"
                )
            if not addon_utils.check(module)[1] and not addon_utils.enable(
                module, default_set=True
            ):
                raise RuntimeError(f"Unable to enable {module}")
            if module.startswith("bl_ext."):
                file = Path(sys.modules[module].__file__).resolve()
                if not file.is_relative_to(
                    root / "extensions" / "blender_org" / data["install"]["id"]
                ):
                    raise RuntimeError(
                        "Extension origin differs from the disposable copy"
                    )

    def tick():
        try:
            if not state:
                prepare()
                return 0.6
            area = state["area"]
            region = next((r for r in area.regions if r.type == "WINDOW"), None)
            if region is None:
                raise checks.Unproven("No window region for the requested editor")
            with bpy.context.temp_override(**state, region=region):
                try:
                    return next(test)
                except StopIteration as finished:
                    if not isinstance(finished.value, str) or not finished.value:
                        raise ValueError("No measurable result")
                    result.update(status="passed", evidence=finished.value)
        except checks.Unproven as exc:
            result.update(status="skipped", reason=str(exc))
        except ModuleNotFoundError as exc:
            result.update(status="missing", reason=str(exc))
        except Exception as exc:
            result.update(status="failed", reason=f"{type(exc).__name__}: {exc}")
        (root / "result.json").write_text(
            json.dumps(result, ensure_ascii=False), encoding="utf-8"
        )
        bpy.ops.wm.quit_blender("EXEC_DEFAULT")
        return None

    bpy.app.timers.register(tick, first_interval=0.75)


if __name__ == "__main__":
    main()
