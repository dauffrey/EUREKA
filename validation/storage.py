"""Publish complete local runs and verify saved experiments."""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import platform
import shlex
import subprocess
from tempfile import TemporaryDirectory
from uuid import uuid4

from . import __version__
from .queue import evaluate
from .report import render
from .spec import FIXED, decode, fields, parse_spec

LIMITS = {"spec.json": 65536, "result.json": 4 * 1024**2, "report.md": 1024**2}


def read(path, limit=65536):
    if not path.is_file():
        raise ValueError(f"missing or non-regular file {path}")
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f"{path} exceeds {limit} bytes")
    return data


def encode(obj):
    # Fractions use their reduced string form, including whole numbers.
    return (json.dumps(obj, indent=2, sort_keys=True, default=str) + "\n").encode()


def revision():
    root = Path(__file__).resolve().parent.parent
    if not (root / ".git").exists():
        return "unknown"

    def git(*args):
        return subprocess.check_output(
            ["git", *args], cwd=root, stderr=subprocess.DEVNULL,
            timeout=3, text=True).strip()

    try:
        head = git("rev-parse", "--verify", "HEAD")
        dirty = git("status", "--porcelain", "--", "validation")
        return head + ("+modified" if dirty else "")
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def manifest(files, destination, result):
    # Never store absolute host paths. External runs can be relocated for replay.
    try:
        location = destination.resolve().relative_to(Path.cwd() / "runs")
        argument = shlex.quote(str(Path("runs") / location))
    except ValueError:
        argument = '"$RUN_DIR"'
    return dict(schema_version="1", engine=__version__, run_id=str(uuid4()),
                model=result["model"], model_version=result["model_version"],
                created_utc=datetime.now(timezone.utc).isoformat(),
                source_head=revision(), python=platform.python_version(),
                implementation=platform.python_implementation(),
                dependencies="Python standard library", provenance="synthetic",
                method="exact_enumeration", replay="python3 -m validation replay " + argument,
                sha256={name: sha256(data).hexdigest() for name, data in files.items()})


def require_new(path):
    if path.exists() or path.is_symlink():
        raise FileExistsError(f"destination already exists: {path}")


def run(source, destination):
    require_new(destination)
    raw = read(source)
    result = evaluate(parse_spec(raw))
    files = {"spec.json": raw, "result.json": encode(result),
             "report.md": render(result).encode()}
    files["manifest.json"] = encode(manifest(files, destination, result))
    for name, data in files.items():
        limit = LIMITS.get(name, 65536)
        if len(data) > limit:
            raise ValueError(f"{name} exceeds {limit} bytes")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as tmp:
        stage = Path(tmp) / "run"
        stage.mkdir()
        for name, contents in files.items():
            path = stage / name
            path.write_bytes(contents)
            path.chmod(0o444)
        require_new(destination)
        stage.rename(destination)
    return result


def replay(directory):
    meta = decode(read(directory / "manifest.json"))
    legacy = isinstance(meta, dict) and meta.get("engine") == "0.2.0"
    model_keys = () if legacy else ("model", "model_version")
    fields(meta, (*model_keys, "schema_version", "engine", "run_id", "created_utc", "source_head",
                  "python", "implementation", "dependencies", "provenance", "method",
                  "replay", "sha256"), "manifest")
    for key in meta.keys() - {"sha256"}:
        if not isinstance(meta[key], str) or not meta[key]:
            raise ValueError(f"invalid manifest.{key}")
    if meta["schema_version"] != "1" or meta["engine"] not in ("0.2.0", __version__):
        raise ValueError("unsupported manifest schema or engine version")
    if meta["method"] != "exact_enumeration" or meta["provenance"] != "synthetic":
        raise ValueError("unsupported manifest method or provenance")
    fields(meta["sha256"], LIMITS, "manifest.sha256")
    files = {}
    for name, limit in LIMITS.items():
        data = read(directory / name, limit)
        if sha256(data).hexdigest() != meta["sha256"][name]:
            raise ValueError(f"integrity mismatch for {name}")
        files[name] = data

    result = evaluate(parse_spec(files["spec.json"]))
    # Engine 0.2.0 omitted model fields and only supported the original queue.
    contract = FIXED if legacy else meta
    if any(contract[key] != result[key] for key in ("model", "model_version")):
        raise ValueError("unsupported manifest model or version for saved specification")
    saved = decode(files["result.json"])
    expected = decode(encode(result))
    fields(saved, expected, "result")
    for key in expected:
        if encode(saved[key]) != encode(expected[key]):
            raise ValueError(f"replay mismatch in result.{key}")
    if files["report.md"] != render(result).encode():
        raise ValueError("replay mismatch in report.md")
    return result
