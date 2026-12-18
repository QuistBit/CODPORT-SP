"""Make two sparse overlays from one audited E0658. An output root must be fresh."""
from pathlib import Path
import runpy
import sys
import io
sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import audit, HERE, HOST, ENTITY, PRIVATE, ORIGINAL, aggregate, pin, read, write


class Source:
    def __init__(self, data):
        self.data = data

    def read_bytes(self):
        return self.data


def helpers(i):
    base = HERE.parent/f"audio-a{i}"
    return runpy.run_path(str(base/("prepare.py" if i == 45 else "stage.py"))), read(base/"RESULT.json")


def make(root, dest):
    detail, source, game = audit(root)
    assert detail["stripped_lf_tree"]["sha256"] == "58c00a158605cb60447ad681beab68ba1f9163a1b6ce9ca1d38aabd6f194d807"
    s = root/"profile-src"
    common = {}
    for i, functions in [(42, ["header","dispatch"]), (43, ["header","profile","trigger"])]:
        lib, result = helpers(i)
        names = ["g_cod1_frame_profile35.h"]
        names += ["g_cod1_native_thread_frame.inc"] if i == 42 else ["g_cod1_vm_profile53.h", "g_cod1_trigger_queue_host.inc"]
        assert set(result["overlay"]) == set(names)
        for name, f in zip(names, functions):
            key = HOST+name
            old = common.get(key, (s/key).read_bytes())
            proof = result["overlay"][name]
            assert pin(old)["sha256"] == proof["old"]
            data = lib[f](old.decode().replace("\r\n","\n")).encode()
            if b"\r\n" in old:
                data = data.replace(b"\n", b"\r\n")
            assert pin(data)["sha256"] == proof["new"]
            common[key] = data
    lib45, r45 = helpers(45)
    lib46, r46 = helpers(46)
    control = (s/ORIGINAL).read_bytes()
    proposed = lib45["patch"](control)
    assert pin(proposed)["sha256"] == r45["candidate"] == r46["inputs"]["weight_A45"]
    assert pin(control)["sha256"] == r46["inputs"]["weight_E0658"]
    assert not dest.exists()
    dest.mkdir(parents=True)
    branches = {}
    graph = {}
    for k in sorted(detail["affected"]):
        names = set(detail["graph"][k]["effective"])
        if k == ENTITY:
            names.remove(ORIGINAL)
            names.add(PRIVATE)
        graph[k] = sorted(names)
    for name, weight in [("baseline",control), ("candidate",proposed)]:
        dst = dest/name
        with io.StringIO() as capture:
            import contextlib
            with contextlib.redirect_stdout(capture):
                lib46["build"](s/ENTITY, s/(HOST+"g_cod1_actor_aim_at_pos.inc"),
                               s/(HOST+"g_cod1_actor_active_prone.inc"), Source(weight), dst)
        for k,v in common.items():
            (dst/k).write_bytes(v)
        delta = {p.relative_to(dst).as_posix(): pin(p.read_bytes()) for p in dst.rglob("*") if p.is_file()}
        for k, digest in r46["staged"][name].items():
            assert delta[k]["sha256"] == digest
        assert set(delta) == (set().union(*detail["affected"].values()) - {ORIGINAL}) | {PRIVATE}
        assert all(delta[k] != source.get(k) for k in delta)
        assert all(any(k in row for row in graph.values()) for k in delta)
        future = {**game, **delta}
        del future[ORIGINAL]
        assert len(future) == len(game)
        branches[name] = dict(files=delta, predicted_game_inputs=aggregate(future),
                              predicted_source=aggregate({**source, **delta}))
    a,b = (x["files"] for x in branches.values())
    diff = sorted(k for k in a if a[k] != b[k])
    assert diff == [ENTITY, PRIVATE]
    before = {k:source.get(k) for k in a}
    summary = dict(branches=branches, before=before, pair_delta=diff,
                   expected_game=graph, profile=detail["source"])
    write(dest/"PLAN.json", summary)
    print(aggregate(summary)["sha256"])


if __name__ == "__main__":
    make(*map(Path,sys.argv[1:]))
