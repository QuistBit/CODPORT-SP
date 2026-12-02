"""Compare requested GAME bones with 150 archived poses, their GAME tags and native ENGINE."""
import argparse
import hashlib
import json
import re
import subprocess
import tempfile
from pathlib import Path


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checked_fixture(fixture):
    manifest = fixture / "result.json"
    expected = "4c902ca3fd6800c0fc560421cf4252d027a328c1dcd03cc9c1dc834bed5e9bb2"
    if sha(manifest) != expected:
        raise ValueError(f"Unexpected archived R237 result: {manifest}")
    report = json.loads(manifest.read_text())
    for name, row in report["assets"].items():
        if sha(fixture / "resources" / name) != row["sha256"]:
            raise ValueError(f"Original input changed: {name}")
    for name, field in [("captured_tag_cases.h", "generated_cases_sha256"),
                        ("actual_tag_native_fixture.c", "generated_source_sha256")]:
        if sha(fixture / name) != report[field]:
            raise ValueError(f"Archive fixture changed: {name}")


def relocate(source, checkout, provider, output):
    def include(match):
        path = Path(match[1])
        if not path.is_absolute():
            return match[0]
        if "src" in path.parts:
            target = checkout / Path(*path.parts[path.parts.index("src"):])
        elif path.name == "body_leaf_provider.c":
            target = output / path.name
        else:
            target = provider / path.name
        if not target.is_file():
            raise FileNotFoundError(target)
        return f'#include "{target.as_posix()}"'
    return re.sub(r'^#include "([^"]+)"', include, source, flags=re.M)


def run(checkout, fixture, provider, comparison):
    checked_fixture(fixture)
    with tempfile.TemporaryDirectory() as directory:
        temp = Path(directory)
        for path in [provider / "body_leaf_provider.c", fixture / "sparse_retained_tree.inc",
                     fixture / "actual_tag_native_fixture.c"]:
            source = relocate(path.read_text(), checkout, provider, temp)
            if path.name == "actual_tag_native_fixture.c" and comparison:
                pos = source.index("static unsigned tagCases;")
                source = source[:pos] + f'#include "{comparison.as_posix()}"\n' + source[pos:]
                point = "for(f=0;f<16;f++){double err="
                if source.count(point) != 1:
                    raise ValueError("Archived comparison site changed")
                source = source.replace(point,
                        "TestBoneQuery(n,resource,&sparseBank,sparseNodes,sparseNodeCount,"
                        "actual,&pose,&nativePose,&placed,origin,angles,gameTag,(unsigned)eye);\n    " + point)
            (temp / path.name).write_text(source)
        executable = temp / "dobj-query.exe"
        subprocess.run(["cl", "/nologo", "/std:c11", "/O2", "/MT", "/fsanitize=address", "/Z7",
                        "/D_CRT_SECURE_NO_WARNINGS", f"/I{fixture}", f"/I{provider}",
                        f"/I{checkout / 'src/qcommon'}", str(temp / "actual_tag_native_fixture.c"),
                        f"/Fe{executable}", "/link", "/DEBUG", "/STACK:16777216"], check=True, cwd=temp)
        subprocess.run([str(executable), str(fixture / "resources")], check=True, cwd=temp)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkout", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--fixture", type=Path, required=True)
    parser.add_argument("--provider", type=Path, required=True)
    parser.add_argument("--comparison", type=Path,
                        default=Path(__file__).with_name("dobj_query_retail.inc"))
    args = parser.parse_args()
    run(args.checkout.resolve(), args.fixture.resolve(), args.provider.resolve(),
        args.comparison.resolve() if args.comparison else None)
