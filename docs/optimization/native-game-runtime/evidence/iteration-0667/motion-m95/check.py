"""Static verification. Argument is the closed build/native-game-runtime directory."""
import hashlib
import json
from pathlib import Path
import sys

BEFORE = '06a0159de0af6e32c8bf1928237833ef6a7c78d3701e23192a68435599f275d2'
AFTER = '58061a00bd8707dc884bed2bb76847e5b51263db775dd1f517030739ce48251f'
KEY = 'maps/training.bsp'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def guarded(data):
    if digest(data) != BEFORE:
        raise ValueError('expected E0337 controller only')
    for old, new in [
        (b'char enabled[8], data[8]', b'char enabled[MAX_QPATH+1], data[8]'),
        (b'!strcmp(enabled, "1")', b'enabled[0] && cgs.mapname[0] && !strcmp(enabled, cgs.mapname)'),
    ]:
        if data.count(old) != 1:
            raise ValueError('ambiguous site')
        data = data.replace(old, new)
    if digest(data) != AFTER:
        raise ValueError('E0598 guard mismatch')
    return data


def check(root):
    if not __debug__:
        raise RuntimeError('enable assertions')
    a = root/'iteration-0335/weapon-observer-cgame/obj'
    b = root/'iteration-0593/observer/obj'
    inc = 'inputs/src/cgame/cg_e0330_route.inc'
    before = (a/inc).read_bytes()
    after = guarded(before)
    assert after == (b/inc).read_bytes()
    for bad in (before+b' ', after):
        try:
            guarded(bad)
        except ValueError:
            continue
        raise AssertionError('drift')
    for folder, abi in ((a, 59), (b, 61)):
        src = folder/'inputs/src'
        assert f'#define COD1_ACTOR_CGAME_ABI {abi}' in (src/'game/bg_cod1_actor_runtime.h').read_text()
        assert 'char mapname[MAX_QPATH]' in (src/'cgame/cg_local.h').read_bytes().decode('latin1')
        assert b'"maps/%s.bsp", mapname' in (src/'cgame/cg_servercmds.c').read_bytes()
        assert b'#define MAX_QPATH           64' in (src/'game/q_shared.h').read_bytes()
        assert digest((src/'cgame/cg_view.c').read_bytes()) == 'a9f3de725dbfe630abeaddd8df245fb35ac232880c5897b696dc283816034d35'
    uses = []
    for p in (a/'cgame/dependencies').glob('*.json'):
        if 'cg_e0330_route.inc' in p.read_text(encoding='utf-8-sig'):
            uses.append(p.name)
    assert uses == ['cg_view.c.json']
    pair = json.loads((root/'iteration-0661/candidate/PAIR.json').read_bytes())
    assert pair['settings']['cg_e0330Route'] == '1'
    assert 'GAME_ABI=77 CGAME_ABI=59 player=1544 usercmd=40' in pair['observer_abi']['result']
    assert 'GAME=85 CGAME=61 player=1568 usercmd=40' in (root/'iteration-0596/ABI_PAIR.txt').read_text()
    assert after.index(b'if (!playable || time < nextPoll) return;') < after.index(b'trap_FS_FOpenFile')
    assert b'"e0330route/step%04u.bin", sequence + 1' in after
    # Cvar buffer holds 64 chars and NUL. The map holds 63 chars and NUL.
    def accepts(value, name):
        return bool(value and name and value[:64] == name[:63])
    assert accepts(KEY, KEY)
    assert not accepts(KEY, 'maps/us_intro.bsp') and not accepts(KEY, 'maps/pathfinder.bsp')
    assert not any(accepts(v, KEY) for v in ('1', '', 'training', KEY.upper(), KEY+'x'))
    assert not accepts('a'*64, 'a'*63)
    assert accepts('maps/us_intro.bsp', 'maps/us_intro.bsp')  # configuration must stay fixed
    names = [f'e0330route/step{i:04d}.bin' for i in (1, 9999, 10000, 2**32-1)]
    assert len(set(names)) == 4 and max(map(len, names)) == 29
    return dict(before=BEFORE, after=AFTER, unit=uses, setting=KEY, names=names)


if __name__ == '__main__':
    print(json.dumps(check(Path(sys.argv[1])), indent=2))
