"""Private original-resource inputs for the accepted DObj component replays.

Only metadata leaves this context. Commercial model/parts/clip bytes are
extracted outside the retained build tree and removed on success or failure.
The golden resources are the already accepted iteration-0008 receipts.
"""

from contextlib import contextmanager
import gzip
import hashlib
import json
from pathlib import Path
import re
import struct
import tempfile
import zipfile

from run_dobj_bone_query_test import EVIDENCE, ROOT, extract


RESOURCE_SUITES = ("dobj-bone-witness", "dobj-group-provider")
ACCEPTED = ROOT / "docs/optimization/native-game-runtime/evidence/iteration-0008/original-resources.json"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def validate_main(main):
    main = Path(main).resolve()
    if not main.is_dir() or not (main / "pak0.pk3").is_file() or not list(main.glob("*.pk3")):
        raise ValueError("--main requires the original Main directory with pak0.pk3 and PK3 resources")
    return main


def expected_inputs():
    """Use explicit checks: Python -O must retain every integrity gate."""
    accepted = json.loads(ACCEPTED.read_text(encoding="utf-8"))
    replay_path = EVIDENCE / "replay.json"
    replay = json.loads(replay_path.read_text(encoding="utf-8"))
    witness_path = EVIDENCE / "active-witness.bin.gz"
    witness = gzip.decompress(witness_path.read_bytes())
    if hashlib.sha256(witness).hexdigest() != replay["witness_sha256"]:
        raise ValueError("Archived Training witness SHA-256 differs from its accepted replay receipt")
    if len(witness) < 160 + 16 * 128:
        raise ValueError("Archived Training witness is truncated")
    magic, tick, slot, generation, kind, models, bone, bones = struct.unpack_from("<8I", witness)
    if (magic, tick, slot, generation, kind, models, bone, bones) != (0x31574154, 25000, 199, 228, 3, 4, 77, 104):
        raise ValueError("Archived Training witness header differs from the accepted four-model pose")
    tag = witness[32:160].split(b"\0", 1)[0].decode("ascii")
    if tag != "TAG_EYE":
        raise ValueError("Archived Training witness tag differs from the accepted pose")
    model_parts = accepted["model_parts_receipt"]
    expected_models = {name: data for name, data in replay["resources"].items()
                       if name.startswith(("xmodel/", "xmodelparts/"))}
    if accepted["status"] != "passed" or len(model_parts) != 8 or model_parts != expected_models:
        raise ValueError("Accepted model/parts receipts disagree")
    files = []
    for kind_, prefix, offset in (("model", "xmodel", 160), ("parts", "xmodelparts", 160 + 8 * 128)):
        for index in range(models):
            name = prefix + "/" + witness[offset + 128 * index:offset + 128 * (index + 1)].split(b"\0", 1)[0].decode("ascii")
            if name not in model_parts:
                raise ValueError(f"No accepted receipt for witness resource {name}")
            files.append({"file": f"{index}.{kind_}", "path": name, **model_parts[name]})
    clips = {entry["path"].lower(): entry for entry in accepted["clips"]}
    if len(accepted["clips"]) != 84 or len(clips) != 84:
        raise ValueError("Accepted group receipt must contain 84 distinct stock clips")
    for entry in [*files, *clips.values()]:
        if (Path(entry["archive"]).name != entry["archive"] or
                not entry["archive"].endswith(".pk3") or
                not re.fullmatch(r"[0-9a-f]{64}", entry["sha256"])):
            raise ValueError("Malformed accepted resource metadata")
    return {"files": files, "clips": clips, "witness_sha256": replay["witness_sha256"],
            "witness_bytes": len(witness), "witness": {"tick": tick, "slot": slot,
                "generation": generation, "tag": tag, "bone": bone, "bones": bones},
            "receipt_sources": [{"path": str(path.relative_to(ROOT)), "sha256": digest(path)}
                for path in (ACCEPTED, replay_path, witness_path)]}


def verify_output(suite, text):
    """Exit 0 also occurs for synthetic-only bone runs; require real evidence."""
    if suite == "dobj-bone-witness":
        expression = (r"^Training tick=25000 owner=199/228 TAG_EYE index=77: "
                      r"9 cold rows, 0 on repeat, 104/104 model rows and recorded world matrix bit-exact$")
        if len(re.findall(expression, text, re.MULTILINE)) != 1:
            raise RuntimeError("Missing or mismatched genuine Training DObj witness result")
        return {"passed": True, "oracle": "accepted Training witness", "physical_bones": 104, "cold_rows": 9}
    if suite == "dobj-group-provider":
        expression = (r"^3 GAME providers, 8 poses x 104 physical bones, 84 stock clips: "
                      r"bit-exact model q/matrices and world tags; fire-only phase changed 103 "
                      r"matrices with identical generic weights$")
        if len(re.findall(expression, text, re.MULTILINE)) != 1:
            raise RuntimeError("Missing or mismatched genuine original-resource group provider result")
        return {"passed": True, "oracle": "accepted original-resource group replay", "providers": 3,
                "poses": 8, "physical_bones": 104, "stock_clips": 84, "changed_matrices": 103}
    raise ValueError(f"Not an original-resource suite: {suite}")


def extract_clips(directory, main, names, expected):
    needed = {("xanim/" + name).lower(): index for index, name in enumerate(names)}
    if len(names) != 84 or len(needed) != 84 or set(needed) != set(expected):
        raise ValueError("Group --names must match the 84 distinct accepted original clips")
    resources = []
    for pak in sorted(main.glob("*.pk3"), reverse=True):
        if not needed:
            break
        with zipfile.ZipFile(pak) as archive:
            for name in archive.namelist():
                index = needed.pop(name.lower(), None)
                if index is None:
                    continue
                content = archive.read(name)
                golden = expected[name.lower()]
                actual_hash = hashlib.sha256(content).hexdigest()
                if (pak.name != golden["archive"] or len(content) != golden["bytes"] or
                        actual_hash != golden["sha256"]):
                    raise ValueError(f"Original clip differs from accepted receipt: {name} in {pak.name}")
                filename = f"{index}.clip"
                (directory / filename).write_bytes(content)
                resources.append({"file": filename, "path": name, "archive": pak.name,
                                  "bytes": len(content), "sha256": actual_hash})
    if needed:
        raise ValueError("Missing original clips: " + ", ".join(sorted(needed)))
    return sorted(resources, key=lambda entry: entry["path"].lower())


@contextmanager
def prepare_resources(suite, main, executable, logs, report, measure, api):
    """Retain metadata/logs while keeping all extracted bytes temporary."""
    temporary = tempfile.TemporaryDirectory(prefix="native-game-private-resources-")
    directory = Path(temporary.name)
    receipt = {"suite": suite, "main": str(main), "status": "preparing",
               "working_directory": str(directory), "retained_log_directory": str(logs),
               "commercial_bytes_in_build_directory": False, "temporary_assets_removed": False,
               "helper_sha256": digest(Path(__file__)),
               "extract_runner_sha256": digest(Path(__file__).with_name("run_dobj_bone_query_test.py")),
               "resources": []}
    report.setdefault("resource_inputs", []).append(receipt)
    try:
        expected = expected_inputs()
        receipt.update(receipt_sources=expected["receipt_sources"], witness=expected["witness"],
                       witness_sha256=expected["witness_sha256"], witness_bytes=expected["witness_bytes"])
        # Reuse the accepted extractor, then independently verify every byte it
        # produced, including when its old assert statements are disabled.
        extract(directory, main, EVIDENCE)
        witness = directory / "witness.bin"
        if digest(witness) != expected["witness_sha256"] or witness.stat().st_size != expected["witness_bytes"]:
            raise ValueError("Extracted Training witness differs from accepted receipt")
        for entry in expected["files"]:
            path = directory / entry["file"]
            if digest(path) != entry["sha256"]:
                raise ValueError(f"Original model/parts differs from accepted receipt: {entry['path']}")
            receipt["resources"].append({**entry, "bytes": path.stat().st_size})
        if suite == "dobj-group-provider":
            names_run = measure([str(executable), "--names"], logs, "resource-names", api, cwd=directory)
            names_run.update(suite=suite, phase="prepare", purpose="original clip names")
            report["steps"].append(names_run)
            if names_run["exit_code"]:
                raise RuntimeError("Original group --names failed; see retained resource-names logs")
            names = Path(names_run["stdout"]).read_text(encoding="utf-8").splitlines()
            receipt["resources"].extend(extract_clips(directory, main, names, expected["clips"]))
        elif suite not in ("dobj-bone-witness", "actor-face-resource"):
            raise ValueError(f"Not an original-resource suite: {suite}")
        receipt["status"] = "prepared"
        yield {"cwd": directory, "arguments": ["--witness"] if suite == "dobj-bone-witness" else []}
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
            (logs / "resource-inputs.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
