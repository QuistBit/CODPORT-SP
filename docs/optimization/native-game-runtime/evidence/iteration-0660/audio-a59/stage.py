"""Pin the exact E0661 files, retain the previous results and remap only the isolated component."""
from pathlib import Path
import hashlib, json, sys
here=Path(__file__).resolve().parent
a58=here.parent/'audio-a58'
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p: json.loads(p.read_bytes())
def check(p,h):
    b=p.read_bytes()
    assert sha(b)==h,p
    return b
targets={'src/game/gsc_host/g_cod1_actor_aim_at_pos.inc':'19598dd307e6a9b1d67d7be3c736a50992704749',
         'src/qcommon/cod1_actor_aim_weight14.h':'ae11250f01b391b60a9d87a8cf9215049349947e'}
if not __debug__:
    raise RuntimeError('Assertions required')
prior,inputs,d=map(lambda a:Path(a).resolve(),sys.argv[1:])
pins=read(a58/'expected.json')
for k in ('c1','p2'):
    check(prior/(k+'.log'),pins[k]['log'])
    for name,value in pins[k]['sources'].items():
        assert sha((prior/k/name).read_bytes().replace(b'\r\n',b'\n'))==value, name
for path,oid in targets.items():
    b=(inputs/path).read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==oid
    check(prior/'c1'/path,sha(b))
    if path.endswith('.inc'):
        old=b'c->source,c->bytes,error,cap,ActorAimFence,m,ActorAimApply,m);'
        assert b.count(old)==2
        b=b.replace(old,old[:-2]+b',0);',1)
    check(prior/'p2'/path,sha(b))
template=prior/'p2'
manifest=read(prior/'logs/prepp2.log')
assert sha((prior/'logs/prepp2.log').read_bytes())=='8388e0c89bf3cfae932839c49435f96c1f4b09cf6756fcfe2c06d497ba112fd8'
d.mkdir()
(d/'temp').mkdir()
for name,h in manifest.items():
    assert name.endswith(('.inc','.h','.c'))
    data=check(template/name,h)
    dest=d/name
    dest.parent.mkdir(parents=True,exist_ok=True)
    data=data.replace(template.as_posix().encode(),d.as_posix().encode())
    if name=='eye_head_face_fixture.inc':
        # The retained fixture first calls this observer before its static definition.
        signature=b'static int ActorFaceTagFence(C1FActorTagCall*c)'
        marker=b'static int ActorFaceTagCurrent(const C1FActorTagCall*);'
        assert data.count(signature+b'{')==data.count(marker)==1
        data=data.replace(marker,marker+b'\n'+signature+b';')
    if name=='test.c':
        data=data.split(b'static void Prone58(')[0]+(here/'cases.c').read_bytes()
    if name.endswith('/owner.inc'):
        tok=b'#include "../../qcommon/cod1_actor_aim_weight14.h"'
        assert data.count(tok)==1
        data=data.replace(tok,b'#include "alloc.h"\n'+tok+b'\n#undef malloc\n#undef free\n#undef memcpy')
    dest.write_bytes(data)
(d/'alloc.h').write_bytes((here/'alloc.h').read_bytes())
print(json.dumps({p.relative_to(d).as_posix():sha(p.read_bytes()) for p in sorted(d.rglob('*')) if p.is_file()}))
