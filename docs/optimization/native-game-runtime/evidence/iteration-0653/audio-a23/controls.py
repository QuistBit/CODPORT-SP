"""Read-only negative controls over the compiled source and pinned output."""
import sys
from pathlib import Path
import verify
if not __debug__:raise RuntimeError('assertions required')
def refuse(fn,*args):
    try:fn(*args)
    except (AssertionError,ValueError):return
    raise AssertionError('unexpected acceptance')
d=Path(sys.argv[1])
s=(d/'units/snd_dma/src/client/snd_cod1_loaded_owner.inc').read_text()
verify.guards(s)
checks=['r->scene.incarnation!=sldScene.incarnation','r->scene.epoch!=sldScene.epoch',
        'r->scene.server!=sldScene.server','sldEmpty.revision!=sldRevision',
        'sldEmpty.device!=s_soundtime','sldEmpty.cursor!=s_paintedtime',
        'other->last_clock!=sldEmpty.prior','!other->finite && SLD_ResourceCurrent(other)',
        'a->generation == b->generation','a->resource == b->resource','a->entity_epoch == b->entity_epoch',
        '!strcmp(a->alias,b->alias)','!SLD_ResourceCurrent(old)','!SLD_Request(&r,0)',
        'SLD_KeyEqual(&lane->request.key,&r->key) && SLD_ResourceCurrent(lane)']
for needle in checks:
    assert needle in s
    refuse(verify.guards,s.replace(needle,'0'))
r=verify.inspect(d/'bin/WolfSP.exe')
class Bytes:
    def read_bytes(self):return (d/'bin/WolfSP.exe').read_bytes()[:-1]
refuse(verify.inspect,Bytes())
assert r['operations']['link']['outputs'][0]['sha256']==r['engine']['sha256']
print('PASS',len(checks),'source guard omissions and one PE truncation')
