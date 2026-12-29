"""Loopback, stdio and lean tools. Use the private MCP environment interpreter."""

import argparse, asyncio, json, os, sys
from pathlib import Path
from contextlib import contextmanager
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


@contextmanager
def lock():
    base = Path(
        os.environ.get(
            "STUDIO_HOME",
            Path(os.environ.get("LOCALAPPDATA", Path.home() / ".local/share"))
            / "BlenderAIStudio",
        )
    )
    base.mkdir(exist_ok=True, parents=True)
    file = base / (
        "session-" + str(int(os.getenv("MIF_BLENDER_PORT", "8792"))) + ".lock"
    )
    try:
        f = file.open("x")
    except FileExistsError:
        raise SystemExit(
            f"Session busy. Inspect owner PID in {file}. Do not retry writes."
        )
    try:
        with f:
            f.write(str(os.getpid()))
        yield
    finally:
        file.unlink(missing_ok=True)


async def run(o):
    env = dict(
        os.environ,
        MIF_TOOL_PACKS="lean",
        MIF_HINTS="off",
        MIF_GENERATIVE="off",
        MIF_BLENDER_HOST="127.0.0.1",
    )
    server = StdioServerParameters(
        command=sys.executable, args=["-m", "mifblender_mcp"], env=env
    )
    async with stdio_client(server) as (a, b), ClientSession(a, b) as ss:
        await ss.initialize()

        async def call(endpoint, **kwargs):
            result = await ss.call_tool(endpoint, kwargs)
            data = json.loads(result.content[0].text)
            if getattr(
                result, "is_error", getattr(result, "isError", False)
            ) or not data.get("ok", False):
                raise RuntimeError(str(data.get("error", "MCP call failed"))[:400])
            return data

        async def dispatch(name, params=None):
            return await call("mif_call", tool=name, args=params or {})

        tools = [x.name for x in (await ss.list_tools()).tools]
        if not {"mif_call", "find_tools"} <= set(tools):
            raise RuntimeError("Check MIF_TOOL_PACKS=lean")
        if o.find:
            return await call("find_tools", keyword=o.find, limit=5)
        status = await dispatch("bl_status")
        if not status.get("pong"):
            raise RuntimeError("No Blender ping")
        if o.check:
            return dict(
                blender=status["blenderVersionString"],
                addon=status["addonVersion"],
                tools=tools,
                objects=(await dispatch("bl_scene_stats"))["objectCount"],
            )
        before = await dispatch("bl_scene_stats")
        result = await dispatch(o.call, json.loads(o.args))
        if o.write:
            after = await dispatch("bl_scene_stats")
            return dict(
                before=before["objectCount"], after=after["objectCount"], result=result
            )
        return result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--find")
    g.add_argument("--call")
    p.add_argument("--args", default="{}")
    p.add_argument("--args-json", type=Path)
    p.add_argument(
        "--write",
        action="store_true",
        help="Allow a specific action in the open project copy",
    )
    o = p.parse_args()
    if o.args_json:
        o.args = o.args_json.read_text(encoding="utf-8-sig")
    if (
        o.call
        and o.call
        not in [
            "bl_status",
            "bl_scene_stats",
            "bl_list_addons",
            "bl_file_info",
            "bl_scene_info",
            "bl_object_info",
            "bl_list_objects",
        ]
        and not o.write
    ):
        p.error(
            "Only inspected read commands by default. Use --write for an approved change."
        )
    if not isinstance(json.loads(o.args), dict):
        p.error("Expected JSON object")
    with lock():
        print(json.dumps(asyncio.run(run(o)), ensure_ascii=True, indent=2))
