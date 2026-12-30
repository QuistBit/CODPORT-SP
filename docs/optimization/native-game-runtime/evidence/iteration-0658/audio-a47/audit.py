"""Read the preserved E0658 inputs and MSVC receipts. No compiler or build scripts."""
from pathlib import Path
import hashlib
import json
import re
import sys

if not __debug__:
    raise RuntimeError("assertions required")
HERE = Path(__file__).resolve().parent
HOST = "src/game/gsc_host/"
ORIGINAL = "src/qcommon/cod1_actor_aim_weight14.h"
PRIVATE = "src/qcommon/cod1_actor_weight46.h"
TREE = "src/qcommon/cod1_actor_generic_tree14.h"
ENTITY = HOST+"g_cod1_entity_host.c"
TEST = HOST+"g_cod1_gsc_test.c"
MAIN = "src/game/g_main.c"


def read(p):
    return json.loads(p.read_bytes())


def pin(b):
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())


def aggregate(d):
    return pin(json.dumps(d, sort_keys=True, separators=(",", ":")).encode())


def write(p, data):
    with p.open("xb") as f:
        f.write((json.dumps(data, indent=2, sort_keys=True)+"\n").encode())


def audit(root, client=None):
    pins = read(HERE/"PINS.json")
    nr, s = root.parent, root/"profile-src"
    for name, digest in pins["helpers"].items():
        assert pin((HERE.parent/name).read_bytes().replace(b"\r\n", b"\n"))["sha256"] == digest, name
    for name, digest in pins["source"].items():
        assert pin((nr/name).read_bytes())["sha256"] == digest, name
    pair = read(root/"PAIR.json")
    game = read(root/"GAME.json")
    source = read(root/"profile-source.json")
    cg = read(root/"audio-a38/RESULT.json")
    assert pair["experiment"] == "E0658" and pair["game"] == game and pair["observed_source"] == source
    assert pair["artifacts"]["cgamex86.dll"] == cg["dll"]
    assert pair["artifacts"]["qagamex86.dll"] == game["artifacts"]["qagamex86.dll"]
    assert game["abi"] == [86, 61]
    files = {p.relative_to(s).as_posix(): pin(p.read_bytes()) for p in (s/"src").rglob("*") if p.is_file()}
    assert len(files) == 1999 and aggregate(files) == source["after"]
    assert all(files[k] == v for k,v in source["changes"].items())
    assert all(pin((s/k).read_bytes()) == v == files["src/game/q_shared.h"] for k,v in source["revision_headers"].items())
    recipe = read(s/"tools/windows-x86.json")
    aliases = read(s/"tools/windows-headers.json")
    merged = {k: read(root/(k+"-inputs.json")) for k in recipe}
    assert aggregate(merged["game"]) == game["revision_aware_inputs"]
    for k,v in merged["game"].items():
        assert pin((s/k).read_bytes()) == v, k
    changed = {ORIGINAL, ENTITY, HOST+"g_cod1_actor_active_prone.inc", HOST+"g_cod1_actor_aim_at_pos.inc"}
    for i in (42,43):
        changed.update(HOST+k for k in read(HERE.parent/f"audio-a{i}/RESULT.json")["overlay"])
    assert len(changed) == 8 and PRIVATE not in files
    assert not any(set(x) & (changed | {PRIVATE}) for x in aliases.values())
    assert all(not ((changed | {PRIVATE}) & set(v)) for k,v in merged.items() if k != "game")
    assert not ((changed | {PRIVATE}) & set(cg["inputs"]))
    groups = {src: entry.get("headers") for entry in recipe["game"]["compile"] for src in entry["sources"]}
    assert len(groups) == 60 and all(groups[src] is None for src in (ENTITY, TEST, MAIN))
    rsp = root/"game-fields/obj/game/link.rsp"
    assert pin(rsp.read_bytes()) == game["responses"]["link"]
    objects = re.findall(r'(?:"([^"]+\.obj)"|(\S+\.obj))(?=\s|$)', rsp.read_text("utf16"), re.I)
    assert len(objects) == 60
    reused = read(root/"reused.json")
    assert len(reused) == 57 and aggregate(reused) == game["reused"]
    expected = {**reused, **game["rebuilt"]}
    local, graph, affected = set(), {}, {}
    for pair_obj in objects:
        token = "".join(pair_obj).replace("\\","/")
        obj = Path(token)
        name = token[token.index("iteration-"):]
        dep = Path(name).parent/"dependencies"/(obj.stem+".c.json")
        assert dep.as_posix() in pins["source"]
        assert pin((nr/name).read_bytes()) == expected[obj.name]
        d = read(nr/dep)["Data"]
        def key(x):
            return "src/"+x.replace("\\","/").lower().rsplit("/src/",1)[1]
        src = key(d["Source"])
        assert src in groups and src not in graph and Path(src).stem == obj.stem
        trans = aliases.get(groups[src], {})
        includes = set()
        for x in [d["Source"], *d["Includes"]]:
            path = x.lower().replace("\\","/")
            if "/iteration-" not in path:
                assert "microsoft visual studio" in path or "windows kits" in path, x
                continue
            k = key(x)
            includes.add(trans.get(k,k).lower())
        local |= includes
        graph[src] = dict(origin=name, revision=groups[src], n=len(includes),
                          closure=aggregate(sorted(includes)))
        if includes & changed:
            affected[src] = sorted(includes & changed)
            graph[src]["effective"] = sorted(includes)
    assert set(graph) == set(groups) and local == set(merged["game"])
    assert set(affected) == {ENTITY, TEST, MAIN} and set.union(*(set(x) for x in affected.values())) == changed
    assert [k for k in affected if ORIGINAL in affected[k]] == [ENTITY]
    assert set(affected[MAIN]) == {HOST+"g_cod1_frame_profile35.h"}
    assert len(affected[TEST]) == 4 and len(affected[ENTITY]) == 4
    rev = aliases["572A"][TREE]
    assert rev == aliases["541A"][TREE]
    assert merged["cgame"][rev.lower()] == merged["wolf"][rev.lower()] == pin((s/rev).read_bytes())
    assert any("src/cgame/cg_ents.c" in g["sources"] and g["headers"] == "572A"
               for g in recipe["cgame"]["compile"])
    different = []
    for k,v in cg["inputs"].items():
        path = aliases["572A"].get(k,k)
        if pin((s/path).read_bytes().replace(b"\r\n",b"\n")) != v:
            different.append(k)
        if client:
            assert pin((client/k).read_bytes()) == v
    assert len(cg["inputs"]) == 100 and sorted(different) == [
        "src/cgame/cg_cod1_face_unmounted_actor.inc", "src/cgame/cg_cod1_shared_client_frame.inc",
        "src/cgame/cg_cod1_turret_actor.inc", "src/cgame/cg_ents.c"]
    assert cg["inputs"][TREE] == pin((s/rev).read_bytes().replace(b"\r\n", b"\n"))
    tree = (s/TREE).read_bytes().replace(b"\r\n", b"\n")
    for k in (3,4):
        extra = f"{{\n#ifdef COD1_A29_HOST\n  A29Phase(target,{k},forceRestart,0);\n#endif\n".encode()
        assert tree.count(extra) == 1
        tree = tree.replace(extra,b"{")
    clean = pin(tree)
    result = dict(affected=affected, game_inputs=len(local), source=source["after"], graph=graph,
                  modules={k:len(v) for k,v in merged.items()}, revisions=source["revision_headers"],
                  raw_game_tree=files[TREE], stripped_lf_tree=clean,
                  raw_541A=merged["wolf"][rev.lower()], client_tree_lf=cg["inputs"][TREE],
                  client_overrides=different, artifacts=pair["artifacts"])
    return result, files, merged["game"]


if __name__ == "__main__":
    root, dst, *client = map(Path, sys.argv[1:])
    detail, _, _ = audit(root, *client)
    write(dst, detail)
    print(json.dumps(detail["affected"], sort_keys=True))
