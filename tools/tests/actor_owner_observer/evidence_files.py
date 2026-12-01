"""Check an experiment's archived files on a clean checkout."""
import hashlib
from pathlib import Path


def verify_manifest(folder):
    folder = Path(folder)
    manifest = folder / "SHA256SUMS"
    expected = {p.relative_to(folder).as_posix() for p in folder.rglob("*")
                if p.is_file() and p != manifest and "__pycache__" not in p.parts}
    remaining = set(expected)
    for row in manifest.read_text(encoding="utf8").splitlines():
        digest, name = row.split("  ", 1)
        if name not in remaining or hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected or modified evidence file: {name}")
        remaining.remove(name)
    if remaining:
        raise ValueError(f"Unlisted evidence files: {sorted(remaining)}")
    print(f"{len(expected)} files verified in {folder.name}")
