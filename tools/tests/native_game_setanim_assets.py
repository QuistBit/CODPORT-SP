"""Private original ATR/clip inputs for the GAME SETANIM transaction replay."""
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import tempfile
import zipfile

from run_dobj_bone_query_test import ROOT
from run_xanim_face_command_test import CLIPS
from native_game_resource_suites import validate_main

PIN = ROOT / "docs/optimization/native-game-runtime/evidence/iteration-0009/input-manifest.json"
_checked_archives = {}


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def archive_receipt(path, expected):
    before = path.stat()
    key = (str(path), before.st_size, before.st_mtime_ns)
    if path.name not in expected or before.st_size != expected[path.name]["bytes"]:
        raise ValueError(f"Original archive is not the pinned Steam resource: {path.name}")
    if key not in _checked_archives:
        actual = sha(path)
        if actual != expected[path.name]["sha256"]:
            raise ValueError(f"Original archive SHA-256 differs from accepted Steam inventory: {path.name}")
        _checked_archives[key] = actual
    return {"archive": path.name, "archive_bytes": before.st_size,
            "archive_sha256": _checked_archives[key], "archive_mtime_ns": before.st_mtime_ns}


@contextmanager
def prepare_setanim_assets(main, logs, report):
    """Yield the private cwd; retain only names/hashes and cleanup receipts.

    Whole selected PK3 hashes are pinned to the already accepted Steam inventory.
    Hashing/extraction takes place before any measured native process.
    """
    main = validate_main(main)
    logs = Path(logs).resolve()
    installation = main.parent if main.name.lower() == "main" else main
    if logs == installation or logs.is_relative_to(installation):
        raise ValueError("Retained SETANIM metadata must stay outside the original installation")
    if not logs.is_dir():
        raise ValueError("Create the retained log directory before preparing SETANIM assets")
    expected = {p["name"]: p for p in json.loads(PIN.read_text(encoding="utf-8"))["original_pk3"]}
    temporary = tempfile.TemporaryDirectory(prefix="native-game-private-setanim-")
    directory = Path(temporary.name)
    receipt = {"suite": "actor-setanim-transaction", "main": str(main),
               "working_directory": str(directory), "retained_log_directory": str(logs),
               "status": "preparing", "temporary_assets_removed": False,
               "commercial_bytes_in_build_directory": False, "helper_sha256": sha(Path(__file__)),
               "archive_pin": {"path": str(PIN.relative_to(ROOT)), "sha256": sha(PIN)}, "resources": []}
    report.setdefault("resource_inputs", []).append(receipt)
    try:
        needed = {"animtrees/generic_human.atr": "generic_human.atr",
                  **{("xanim/" + name).lower(): f"{i}.clip" for i, name in enumerate(CLIPS)}}
        for path in sorted(main.glob("*.pk3"), reverse=True):
            if not needed:
                break
            with zipfile.ZipFile(path) as archive:
                matches = [(name, needed[name.lower()]) for name in archive.namelist() if name.lower() in needed]
                if not matches:
                    continue
                pinned = archive_receipt(path, expected)
                for name, local in matches:
                    if name.lower() not in needed:
                        raise ValueError(f"Ambiguous original archive entry: {name}")
                    data = archive.read(name)
                    (directory / local).write_bytes(data)
                    receipt["resources"].append({"path": name, "file": local, "bytes": len(data),
                        "sha256": hashlib.sha256(data).hexdigest(), **pinned})
                    del needed[name.lower()]
                after = path.stat()
                if after.st_size != pinned["archive_bytes"] or after.st_mtime_ns != pinned["archive_mtime_ns"]:
                    raise ValueError(f"Original archive changed during extraction: {path.name}")
        if needed:
            raise ValueError("Missing original SETANIM resources: " + ", ".join(sorted(needed)))
        receipt["status"] = "prepared"
        yield directory
        receipt["status"] = "completed"
    except BaseException as error:
        receipt["status"] = "failed"
        receipt["error"] = f"{type(error).__name__}: {error}"
        raise
    finally:
        try:
            temporary.cleanup()
        finally:
            receipt["temporary_assets_removed"] = not directory.exists()
            (logs / "setanim-inputs.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
