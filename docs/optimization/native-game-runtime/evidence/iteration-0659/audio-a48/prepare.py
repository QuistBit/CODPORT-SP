"""Build an isolated GAME-only header from committed Git blobs."""
from pathlib import Path
import hashlib,json,runpy,subprocess,sys
if not __debug__:raise RuntimeError("assertions required")
HERE=Path(__file__).resolve().parent
REV="c84f39ca943a668ba16130e8de1b0002080ad905"
KEY="src/qcommon/cod1_actor_aim_weight14.h"
GUARD=b"#if defined(GAMEDLL) && defined(_MSC_VER) && defined(_M_IX86) && !defined(__clang__) && defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP\n"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def git(*args):
    return subprocess.check_output(["git",*args])


def select(old,new):
    a,b=old.splitlines(True),new.splitlines(True)
    assert a[:7]==b[:7] and a[13:22]==b[15:24] and a[24:]==b[26:]
    assert len(a)==47 and len(b)==49
    def choose(x,y):
        return [GUARD,*y,b"#else\n",*x,b"#endif\n"]
    return b"".join(a[:7]+choose(a[7:13],b[7:15])+a[13:22]+choose(a[22:24],b[24:26])+a[24:])


def run(directory):
    pins=json.loads((HERE/"PINS.json").read_bytes())
    raw={name:git("show",REV+":"+name) for name in pins["blobs"]}
    assert {name:sha(b) for name,b in raw.items()}==pins["blobs"]
    refs=git("grep","-n","-I","-i","-E","C1AAW14|COD1_ACTOR_AIM_WEIGHT14|actor_aim_weight14",
             REV,"--","src","tools","main","packaging","Build-Windows.cmd")
    assert sha(refs)==pins["references"]
    recipe=json.loads(raw["tools/windows-x86.json"])
    alias=json.loads(raw["tools/windows-headers.json"])
    assert not any(KEY in x or KEY in x.values() for x in alias.values())
    host="src/game/gsc_host/g_cod1_entity_host.c"
    consumers=[(m,g) for m,d in recipe.items() for g in d["compile"] if host in g["sources"]]
    assert len(consumers)==1 and consumers[0][0]=="game"
    group=consumers[0][1]
    assert not group.get("headers")
    assert {"/DGAMEDLL","/DCOD1_GSC_TEST_WIP=1","/GL","/fp:precise","/O2"}<=set(group["flags"])
    support=HERE.parent/"audio-a45"
    for name,digest in pins["helpers"].items():
        assert sha((support/name).read_bytes().replace(b"\r\n",b"\n"))==digest
    receipt=json.loads((support/"RESULT.json").read_bytes())
    patch=runpy.run_path(str(support/"prepare.py"))["patch"]
    for k,data in raw.items():
        if k.startswith("src/qcommon/"):
            assert b"\r" not in data and sha(data.replace(b"\n",b"\r\n"))==receipt["inputs"][Path(k).name]
    old=raw[KEY]
    tested=patch(old.replace(b"\n",b"\r\n"))
    assert sha(tested)==receipt["candidate"]
    clean=tested.replace(b"\r\n",b"\n")
    dst=select(old,clean)
    assert dst.count(GUARD)==2 and b"A46" not in dst
    result=dict(revision=REV,source=sha(old),target=sha(dst),
                source_crlf=sha(old.replace(b"\n",b"\r\n")),target_crlf=sha(dst.replace(b"\n",b"\r\n")),
                a45_lf=sha(clean),a45_crlf=sha(tested),flags=group["flags"])
    directory.mkdir(parents=True)
    (directory/"temp").mkdir()
    (directory/"src/qcommon").mkdir(parents=True)
    for k,data in raw.items():
        if k.startswith("src/qcommon/"):
            (directory/k).write_bytes(dst if k==KEY else data)
    (directory/"a45.h").write_bytes(clean)
    (directory/"original.h").write_bytes(old)
    (directory/"stage.json").write_bytes((json.dumps(result,sort_keys=True,indent=2)+"\n").encode())
    print(json.dumps(result,sort_keys=True))


if __name__=="__main__":
    run(Path(sys.argv[1]))
