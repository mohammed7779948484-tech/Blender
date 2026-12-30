"""Host-only I/O, response contract and single writer for a local project."""

import json, os, hashlib, shutil, tempfile
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOLKIT = ROOT.parent / "studio-toolkit/scripts"
ARCH = "architecture_interior"


def now():
    return datetime.now(timezone.utc).isoformat()


def read(path):
    def invalid(x):
        raise ValueError("Non-finite number: " + x)

    def unique(pairs):
        if len(dict(pairs)) != len(pairs):
            raise ValueError("Duplicate JSON key")
        return dict(pairs)

    return json.loads(
        Path(path).read_text(encoding="utf-8-sig"),
        parse_constant=invalid,
        object_pairs_hook=unique,
    )


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(raw.encode())
    try:
        Path(tmp.name).replace(path)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def digest(x):
    return hashlib.sha256(
        json.dumps(x, sort_keys=True, allow_nan=False).encode()
    ).hexdigest()


def sha(p):
    if not p.is_file():
        return None
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def response(result=None, diagnostics=None, next_actions=None):
    d = diagnostics or []
    return dict(
        ok=not any(i["severity"] == "error" for i in d),
        result=result or {},
        diagnostics=d,
        next_actions=next_actions or [],
    )


def error(code, message, subject=None):
    return dict(severity="error", code=code, message=str(message), subject=subject)


class Problem(Exception):
    def __init__(self, code, message, subject=None):
        super().__init__(message)
        self.diagnostic = error(code, message, subject)


def require(ok, code, message, subject=None):
    if not ok:
        raise Problem(code, message, subject)


def metadata(root):
    p = root / ".blskill/project.json"
    require(p.is_file(), "NO_PROJECT", "Use project init or project attach first")
    info = read(p)
    require(
        info.get("schema_version") == 5 and info["workflow"] in ["scene", ARCH],
        "LEGACY_PROJECT",
        "Import the sources into a new project with project init --from-project",
    )
    return info


def package(root):
    return (
        root
        / "src"
        / (
            "architecture_model"
            if metadata(root)["workflow"] == ARCH
            else "scene_model"
        )
    )


def blender():
    configured = os.getenv("BLENDER_EXE") or os.getenv("BLSKILL_BLENDER")
    if configured:
        return configured
    state = Path(
        os.getenv(
            "STUDIO_HOME",
            Path(os.getenv("LOCALAPPDATA", Path.home() / ".local/share"))
            / "BlenderAIStudio",
        )
    )
    ledger = state / "studio-v4.json"
    if ledger.is_file():
        exe = read(ledger).get("blender")
        if exe and Path(exe).is_file():
            return exe
    return shutil.which("blender") or "blender"


def event(root, action, **kwargs):
    with (root / ".blskill/history.jsonl").open("a", encoding="utf-8") as out:
        out.write(
            json.dumps(dict(time=now(), action=action, **kwargs), ensure_ascii=False)
            + "\n"
        )


@contextmanager
def lock(root):
    path = root / ".blskill/write.lock"
    try:
        f = path.open("x")
    except FileExistsError:
        raise Problem(
            "BUSY",
            "Project in use. Inspect the lock owner PID before recovery",
            str(path),
        )
    try:
        with f:
            f.write(str(os.getpid()))
        yield
    finally:
        path.unlink(missing_ok=True)
