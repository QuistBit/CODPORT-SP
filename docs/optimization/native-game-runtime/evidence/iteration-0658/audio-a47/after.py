"""Check a future staged tree and its three MSVC /sourceDependencies JSON files."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit import aggregate, read, pin


def check_dependencies(root, plan, data):
    expected = plan["expected_game"]
    matched = set()
    for entry in data:
        source = Path(entry["Source"]).resolve().relative_to(root).as_posix().lower()
        assert source in expected and source not in matched
        actual = {source}
        for path in entry["Includes"]:
            item = Path(path).resolve()
            if item.is_relative_to(root):
                actual.add(item.relative_to(root).as_posix().lower())
            else:
                assert "microsoft visual studio" in path.lower() or "windows kits" in path.lower(), path
        assert sorted(actual) == expected[source], (source, sorted(actual ^ set(expected[source])))
        matched.add(source)
    assert matched == set(expected)


def check(plan, variant, root, deps):
    root = root.resolve()
    desc = plan["branches"][variant]
    files = {f.relative_to(root).as_posix():pin(f.read_bytes()) for f in (root/"src").rglob("*") if f.is_file()}
    assert len(files) == 2000 and aggregate(files) == desc["predicted_source"]
    assert all(files[k] == v for k,v in desc["files"].items())
    check_dependencies(root, plan, [read(p)["Data"] for p in deps.glob("*.json")])
    print("verified",variant,desc["predicted_source"]["sha256"])


if __name__ == "__main__":
    p, variant, root, deps = sys.argv[1:]
    check(read(Path(p)),variant,Path(root),Path(deps))
