"""Generate optional diagnostic replacement for E0660 baseline g_main.c only."""
import hashlib
import json
from pathlib import Path
import sys

if not __debug__:
    raise RuntimeError('Assertions required')
HERE=Path(__file__).resolve().parent
sha=lambda v:hashlib.sha256(v).hexdigest()


def generate(root):
    pins=json.loads((HERE/'pins.json').read_bytes())
    main=Path('src/game/g_main.c')
    hdr=Path('src/game/gsc_host/g_cod1_frame_profile35.h')
    private=hdr.with_name('a76_main_profile.h')
    raw=(root/main).read_bytes()
    source=(root/hdr).read_bytes()
    assert sha(raw)==pins['game'] and sha(source)==pins['profile']
    assert not (root/private).exists()
    def replace(data,old,new):
        assert data.count(old)==1
        return data.replace(old,new)
    raw=replace(raw,b'#include "gsc_host/g_cod1_frame_profile35.h"',b'#include "gsc_host/a76_main_profile.h"')
    inc=(HERE/'capture.inc').read_bytes().replace(b'\r\n',b'\n')
    assert sha(inc)==pins['capture']
    assert all(x not in inc for x in (b'QueryPerformance',b'GetThreadTimes',b'trap_'))
    source=replace(source,b'} c1fp35;',b'} c1fp35;\n'+inc)
    source=replace(source,b'if(elapsed>s->maxCall)s->maxCall=elapsed;',
                   b'if(elapsed>s->maxCall)s->maxCall=elapsed;\n if(stage==C1FP35_GAME)A76Put(t.tick,elapsed);')
    source=replace(source,b' A42Report();',b' A76Flush();\n A42Report();')
    return {main:raw,private:source}


if __name__=='__main__':
    data=generate(Path(sys.argv[1]))
    if len(sys.argv)>2:
        out=Path(sys.argv[2])
        out.mkdir()
        for path,raw in data.items():
            (out/path).parent.mkdir(parents=True,exist_ok=True)
            (out/path).write_bytes(raw)
            assert raw==(out/path).read_bytes()
    print(json.dumps({k.as_posix():sha(v) for k,v in data.items()}))
