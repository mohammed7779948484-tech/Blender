"""One disposable, offline Python process per external capability. No downloads."""

import importlib.metadata
import importlib.util
import json
import math
import os
from pathlib import Path
import platform
import re
import subprocess
import sys


class Unavailable(Exception):
    pass


def require(ok, description):
    if not ok:
        raise ValueError(description)


def bpy_wheel():
    import bpy

    require(
        bpy.ops.mesh.primitive_cube_add(size=3) == {"FINISHED"}, "Cube operator failed"
    )
    obj = bpy.context.object
    bpy.context.view_layer.update()
    require(
        len(obj.data.polygons) == 6 and abs(obj.dimensions.x - 3) < 1e-5,
        "Incorrect dimensions",
    )
    return f"bpy {bpy.app.version_string}, cube width 3, 6 faces. Separate in-memory scene."


def cadquery():
    import cadquery as cq

    solid = cq.Workplane("XY").box(10, 8, 2).faces(">Z").workplane().hole(2)
    volume = solid.val().Volume()
    require(abs(volume - (160 - 2 * math.pi)) < 1e-4, "Through-hole volume mismatch")
    cq.exporters.export(solid, "sample.stl")
    import struct

    raw = Path("sample.stl").read_bytes()
    (count,) = struct.unpack_from("<I", raw, 80)
    require(count > 12 and len(raw) == 84 + 50 * count, "Incomplete binary STL")
    xyz = [
        struct.unpack_from("<fff", raw, 84 + 50 * i + 12 + 12 * k)
        for i in range(count)
        for k in range(3)
    ]
    spans = [max(col) - min(col) for col in zip(*xyz)]
    require(math.dist(spans, [10, 8, 2]) < 0.001, "STL bounds differ from source")
    return f"10x8x2 binary STL, {count} triangles, solid volume {volume:.6f}. Blender scale not checked."


def ffmpeg():
    exe = os.environ.get("STUDIO_TEST_FFMPEG")
    if not exe:
        raise Unavailable("FFmpeg not found. Use --ffmpeg with its executable path.")
    cmd = [
        exe,
        "-hide_banner",
        "-nostdin",
        "-nostats",
        "-loglevel",
        "info",
        "-protocol_whitelist",
        "file,pipe",
    ]
    frames = b"".join(bytes((3 * i, 17 * i, 255 - i)) * 16 * 16 for i in range(12))
    encode = subprocess.run(
        cmd
        + [
            "-f",
            "rawvideo",
            "-pixel_format",
            "rgb24",
            "-video_size",
            "16x16",
            "-framerate",
            "12",
            "-i",
            "pipe:0",
            "-threads",
            "1",
            "-c:v",
            "ffv1",
            "-pix_fmt",
            "bgr0",
            "-n",
            "sample.mkv",
        ],
        input=frames,
        capture_output=True,
        timeout=15,
    )
    require(encode.returncode == 0, "FFV1 encode failed")
    decode = subprocess.run(
        cmd
        + [
            "-i",
            "sample.mkv",
            "-threads",
            "1",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "pipe:1",
        ],
        capture_output=True,
        timeout=15,
    )
    require(
        decode.returncode == 0 and decode.stdout == frames, "Decoded pixel mismatch"
    )
    require(
        re.search(rb"Duration:\s*00:00:01\.00", decode.stderr),
        "Expected one second in container",
    )
    return "12 lossless RGB frames, 12 fps, 1 second, pixel-exact decode"


def moviepy():
    import numpy as np

    try:
        from moviepy import ColorClip
    except ImportError:
        from moviepy.video.VideoClip import ColorClip
    clip = ColorClip(size=(16, 16), color=(9, 17, 81), duration=1)
    try:
        frames = list(clip.iter_frames(fps=8, dtype="uint8"))
        require(
            clip.duration == 1
            and len(frames) == 8
            and np.all(frames[-1] == (9, 17, 81)),
            "Frame count, duration or pixels wrong",
        )
        return "8 generated in-memory frames over 1 second, RGB verified"
    finally:
        clip.close()


def librosa():
    import numpy as np
    import librosa

    rate = 16000
    y = np.zeros(rate, dtype=np.float32)
    y[[4000, 12000]] = 1
    times = librosa.onset.onset_detect(y=y, sr=rate, hop_length=256, units="time")
    require(
        all(any(abs(float(t) - p) < 0.07 for t in times) for p in (0.25, 0.75)),
        "Two impulses not located",
    )
    return f"Onsets in seconds: {times.tolist()}"


def pytorch():
    import torch

    result = torch.tensor([[2.0, 4.0]]) @ torch.tensor([[3.0], [1.0]])
    require(result.item() == 10, "Matrix product incorrect")
    return "CPU matrix product = 10"


def transformers():
    import torch
    from transformers import BertConfig, BertModel

    config = BertConfig(
        vocab_size=16,
        hidden_size=8,
        num_hidden_layers=1,
        num_attention_heads=2,
        intermediate_size=16,
    )
    torch.manual_seed(5)
    net = BertModel(config).eval()
    with torch.inference_mode():
        hidden = net(torch.tensor([[3, 5, 1]])).last_hidden_state
    require(
        tuple(hidden.shape) == (1, 3, 8) and torch.isfinite(hidden).all(),
        "Unexpected hidden state",
    )
    return (
        "Random, local tiny BertModel hidden state (1,3,8). No pretrained model tested."
    )


def diffusers():
    import torch
    from diffusers import UNet2DModel

    torch.manual_seed(5)
    model = UNet2DModel(
        sample_size=8,
        in_channels=3,
        out_channels=3,
        block_out_channels=(8,),
        norm_num_groups=4,
        layers_per_block=1,
        down_block_types=("DownBlock2D",),
        up_block_types=("UpBlock2D",),
        add_attention=False,
    ).eval()
    with torch.inference_mode():
        sample = model(torch.ones((1, 3, 8, 8)), timestep=1).sample
    require(
        tuple(sample.shape) == (1, 3, 8, 8) and torch.isfinite(sample).all(),
        "Unexpected UNet output",
    )
    return "Random local UNet forward pass, finite (1,3,8,8). No quality evaluation."


def hub():
    from huggingface_hub import try_to_load_from_cache

    revision = "a" * 40
    path = Path("cache/models--studio--sample/snapshots") / revision / "config.json"
    path.parent.mkdir(parents=True)
    path.write_text('{"frame":24}', encoding="utf8")
    result = try_to_load_from_cache(
        "studio/sample", "config.json", revision=revision, cache_dir="cache"
    )
    require(
        isinstance(result, str)
        and json.loads(Path(result).read_text()) == {"frame": 24},
        "Local cache lookup failed",
    )
    return "Loaded generated config via local cache. No credentials, models or remote API tested."


def fastapi():
    import asyncio
    import httpx
    from fastapi import FastAPI

    app = FastAPI()

    @app.get("/scene")
    async def scene():
        return {"frame": 12}

    async def test():
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app),
            base_url="http://fixture.invalid",
            trust_env=False,
        ) as client:
            response = await client.get("/scene")
            require(
                response.status_code == 200 and response.json() == {"frame": 12},
                "ASGI response mismatch",
            )

    asyncio.run(test())
    return "In-memory ASGI GET /scene returned frame 12. Fixture data only."


def httpx():
    import httpx

    transport = httpx.MockTransport(
        lambda req: httpx.Response(200, json={"path": req.url.path})
    )
    with httpx.Client(transport=transport, trust_env=False) as client:
        response = client.get("https://fixture.invalid/scene")
    require(
        response.status_code == 200 and response.json() == {"path": "/scene"},
        "Mock transport failed",
    )
    return "In-memory request via HTTPX MockTransport. Path and status verified."


def sockets():
    from websockets.protocol import Protocol, CLIENT, SERVER

    a, b = Protocol(CLIENT), Protocol(SERVER)
    a.send_text(b"frame-12")
    b.receive_data(b"".join(a.data_to_send()))
    (event,) = b.events_received()
    b.send_text(event.data)
    a.receive_data(b"".join(b.data_to_send()))
    (echo,) = a.events_received()
    require(echo.data == b"frame-12", "WebSocket frame mismatch")
    return "WebSocket frame echo in memory via Sans-I/O. No socket or server opened."


def pytest_probe():
    import pytest

    Path("test_local.py").write_text(
        "import pytest\n"
        "def test_number():\n    assert int('12') == 12\n"
        "def test_bad_input():\n    with pytest.raises(ValueError):\n        int('bad')\n",
        encoding="utf8",
    )
    result = pytest.main(
        ["-q", "-p", "no:cacheprovider", "--confcutdir=.", "test_local.py"]
    )
    require(result == 0, "pytest exited with code " + str(result))
    return "Two fixture tests passed, including bad input rejection"


def rich():
    import io
    from rich.table import Table
    from rich.console import Console

    text = io.StringIO()
    table = Table("Item", "Count")
    table.add_row("Mesh", "27")
    Console(file=text, color_system=None, width=70).print(table)
    require(
        "Mesh" in text.getvalue() and "27" in text.getvalue(),
        "Table output missing data",
    )
    return "Rendered fixture row and count to a text stream"


PROBES = {
    31: ("cadquery", cadquery),
    38: ("torch", pytorch),
    39: ("transformers", transformers),
    40: ("diffusers", diffusers),
    42: ("huggingface_hub", hub),
    43: ("moviepy", moviepy),
    44: ("librosa", librosa),
    46: (None, ffmpeg),
    48: ("fastapi", fastapi),
    50: ("httpx", httpx),
    52: ("websockets", sockets),
    53: ("pytest", pytest_probe),
    54: ("rich", rich),
    156: ("bpy", bpy_wheel),
}


def offline(event, args):
    if event in {
        "socket.connect",
        "socket.bind",
        "socket.getaddrinfo",
        "socket.sendto",
    }:
        raise PermissionError("Offline test only")


if __name__ == "__main__":
    if os.environ.get("STUDIO_TEST_DIR") != str(Path.cwd()):
        raise RuntimeError("Run external/verify.py in the parent environment.")
    sys.addaudithook(offline)
    dist, probe = PROBES[int(sys.argv[1])]
    result = {"python": platform.python_version(), "system": platform.system()}
    try:
        if dist:
            result["version"] = importlib.metadata.version(dist)
        evidence = probe()
        result.update(status="passed", evidence=evidence)
    except (
        Unavailable,
        importlib.metadata.PackageNotFoundError,
        ModuleNotFoundError,
    ) as err:
        result.update(status="skipped", reason=str(err)[:300])
    except Exception as err:
        result.update(status="failed", reason=f"{type(err).__name__}: {err}"[:300])
    Path("result.json").write_text(
        json.dumps(result, ensure_ascii=False), encoding="utf8"
    )
