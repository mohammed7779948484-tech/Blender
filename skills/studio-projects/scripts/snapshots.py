"""Materialize one reviewed project at a time. Never run upstream installers."""

from pathlib import Path, PureWindowsPath
import hashlib
import os
import shutil
import stat
import tarfile
import tempfile
import urllib.request


def cache():
    base = Path(os.getenv("LOCALAPPDATA", Path.home() / ".local/share"))
    return (
        Path(os.getenv("STUDIO_HOME", base / "BlenderAIStudio")).resolve() / "sources"
    )


def location(project):
    return cache() / project["id"] / project["rev"][:16]


def is_link(p):
    attrs = getattr(p.lstat(), "st_file_attributes", 0)
    return p.is_symlink() or bool(attrs & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def digest(root):
    """Match the audited, portable GitHub export. Ignore only root Git metadata."""
    if is_link(root) or not root.is_dir():
        raise ValueError(f"Expected a regular source directory at {root}")
    entries = {}
    total = 0
    for folder, dirs, names in os.walk(root, onerror=raise_error):
        path = Path(folder)
        if path == root and ".git" in dirs:
            dirs.remove(".git")
        for name in dirs + names:
            part = path / name
            if is_link(part):
                raise ValueError(f"Unexpected link at {part}")
        for name in names:
            file = path / name
            if not file.is_file():
                raise ValueError(f"Unexpected file type at {file}")
            total += file.stat().st_size
            with file.open("rb") as stream:
                entries[file.relative_to(root).as_posix()] = hashlib.file_digest(
                    stream, "sha256"
                ).digest()
    h = hashlib.sha256()
    for name in sorted(entries):
        h.update(name.encode("utf-8") + b"\0" + entries[name])
    return {"sha256": h.hexdigest(), "files": len(entries), "size": total}


def raise_error(error):
    raise error


def verify(project, folder):
    if any(value != project[k] for k, value in digest(folder).items()):
        raise ValueError(
            f"Source mismatch at {folder}. Keep local edits separate and use a clean export."
        )
    return folder


def download(url, out, limit):
    with urllib.request.urlopen(url, timeout=90) as response, out.open("xb") as dst:
        if not response.url.startswith("https://"):
            raise ValueError("Insecure download redirect")
        while chunk := response.read(1024 * 1024):
            if dst.tell() + len(chunk) > limit:
                raise ValueError("Download exceeded the expected size")
            dst.write(chunk)


def safe_parts(name):
    parts = name.split("/")
    for part in parts:
        if (
            not part
            or part in {".", ".."}
            or part.endswith((".", " "))
            or any(c in part for c in '\\:*?"<>|\0')
            or PureWindowsPath(part).is_reserved()
            or part.lower() == ".git"
        ):
            raise ValueError(f"Invalid archive member {name!r}")
    return parts


def unpack(project, archive, dst):
    """Extract regular files only, with one wrapper directory and bounded output."""
    dst.mkdir()
    top = None
    size = count = 0
    seen = set()
    with tarfile.open(archive, "r|gz") as src:
        for member in src:
            if member.isdir() or member.issym():
                continue
            if not member.isfile() or member.size < 0:
                raise ValueError("Unexpected archive member")
            prefix, *parts = safe_parts(member.name)
            top = top or prefix
            key = "/".join(parts).casefold()
            if top != prefix or not parts or key in seen:
                raise ValueError("Duplicate or ambiguous path")
            seen.add(key)
            count += 1
            size += member.size
            if count > project["files"] or size > project["size"]:
                raise ValueError("Archive exceeded the audited file count or size")
            target = dst.joinpath(*parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with src.extractfile(member) as source, target.open("xb") as out:
                shutil.copyfileobj(source, out)
    verify(project, dst)


def prepare(project, source=None, archive=None):
    if source:
        return verify(project, source.absolute()), "existing"
    target = location(project)
    if os.path.lexists(target):
        return verify(project, target), "cached"
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as temp:
        staging = Path(temp) / "export"
        if not archive:
            archive = Path(temp) / "source.tar.gz"
            url = (
                f"https://codeload.github.com/{project['repo']}/tar.gz/{project['rev']}"
            )
            download(url, archive, project["size"] + 16 * 1024**2)
        unpack(project, archive, staging)
        staging.rename(target)
    return target, "prepared"


def package(project, local=None):
    """Cache an official release separately from source. Activation is a separate step."""
    asset = project["package"]
    folder = cache() / project["id"] / "releases" / asset["sha256"][:16]
    dest = folder / asset["url"].split("/")[-1]

    def check(file):
        if is_link(file) or file.stat().st_size != asset["size"]:
            raise ValueError("Release file type or size mismatch")
        with file.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != asset["sha256"]:
                raise ValueError("Release checksum mismatch")

    if os.path.lexists(dest):
        check(dest)
    else:
        folder.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=folder) as temp:
            path = Path(temp) / "release.zip"
            if local:
                shutil.copyfile(local, path)
            else:
                download(asset["url"], path, asset["size"])
            check(path)
            path.rename(dest)
    return dest
