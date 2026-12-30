"""Pin every excerpt to the ordinary checkout. Never write into src."""
from pathlib import Path
import hashlib
import json
import runpy
import subprocess
import sys

if not __debug__:
    raise RuntimeError("assertions required")
HERE = Path(__file__).parent
A48 = HERE.parent/'audio-a48'
A45 = HERE.parent/'audio-a45'
V = runpy.run_path(str(A48/'prepare.py'))
H = 'src/game/gsc_host/g_cod1_actor_'
Q = 'src/qcommon/'
AIM = H+'aim_at_pos.inc'
INLINE = H+'private_weight.inc'
KEY = V['KEY']


def sha(b):
    return hashlib.sha256(b).hexdigest()


def read(k, pin):
    raw = subprocess.check_output(['git', 'show', V['REV']+':'+k])
    assert sha(raw) == pin
    return raw


def extract(raw):
    def part(k, start, end):
        return b''.join(raw[k].splitlines(True)[start-1:end])
    def line(k, end):
        row, = [l for l in raw[k].splitlines(True) if l.strip().endswith(end)]
        return row
    fixture = 'src/game/cod1_gsc/gsc_fixture.h'
    generic = H+'generic_host.inc'
    prone = H+'active_prone.inc'
    locomotion = H+'locomotion_resources.inc'
    end = line(fixture, b'} GscActorAnimationRequest;')
    pos = raw[fixture].splitlines(True).index(end)+1
    types = (line(fixture, b'} GscEntityRef;')+part('src/game/g_cod1_actor.h', 46, 50)
             +line(fixture, b'} GscAnimationLengthRequest;')+part(fixture, pos-2, pos)
             +line(fixture, b'} GscActorLookRequest;')+part('src/game/bg_cod1_active_prone14.h', 8, 11)
             +line(Q+'cod1_actor_flagged_leaf14.h', b'} c1afl14State_t;')
             +part(generic, 14, 14)+part(generic, 18, 24)+part(generic, 55, 55)
             +part(prone, 4, 4)+part(locomotion, 123, 123)+part(H+'notify_names.inc', 5, 14)
             +raw[H+'clone_storage45.h'])
    return {'types.inc': types, 'apply.inc': part(AIM, 16, 40)+part(prone, 16, 34),
            'fence.inc': part(generic, 557, 561), 'commit.inc': part(generic, 583, 583)}


def stage(out):
    assert not out.exists() and Path('src').resolve() not in out.resolve().parents
    pins = json.loads((A48/'PINS.json').read_bytes())
    for name, pin in pins['helpers'].items():
        assert sha((A45/name).read_bytes().replace(b'\r\n', b'\n')) == pin
    pins['blobs'].update(json.loads((HERE/'owner-pins.json').read_bytes()))
    raw = {k: read(k, v) for k, v in pins['blobs'].items()}
    public = raw[KEY]
    clean = runpy.run_path(str(A45/'prepare.py'))['patch'](public.replace(b'\n', b'\r\n'))
    clean = clean.replace(b'\r\n', b'\n')
    assert sha(clean) == '91b00eb43f9aa67768f0c08596f3f11755c58516bd74f1aa86452c3c94aec687'
    assert sha(V['select'](public, clean)) == json.loads((A48/'RESULT.json').read_bytes())['target']
    # The private build input is generated once from the tested transformation.
    # Preserve the original include at the same line in every fallback build.
    inc = b'#include "../../qcommon/cod1_actor_aim_weight14.h"\n'
    assert raw[AIM].count(inc) == 1
    selected = b'#include "g_cod1_actor_private_weight.inc"\n'
    private = (V['GUARD']+clean.replace(b'"cod1_actor_generic_tree14.h"',
                                        b'"../../qcommon/cod1_actor_generic_tree14.h"')
               +b'#else\n'+inc+b'#endif\n')
    edits = {AIM: raw[AIM].replace(inc, selected), INLINE: private}
    probe = {k: b for k, b in raw.items() if k.startswith(Q)}
    probe.update(extract(raw))
    result = dict(revision=V['REV'], delta={k: sha(b) for k, b in edits.items()},
                  unchanged={k: sha(raw[k]) for k in (KEY, 'tools/tests/xanim_commands_test.c')})
    out.mkdir(parents=True)
    (out/'temp').mkdir()
    for k, b in {**edits, **probe}.items():
        path = out/k
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b)
    print(json.dumps(result))


if __name__ == '__main__':
    stage(Path(sys.argv[1]))
