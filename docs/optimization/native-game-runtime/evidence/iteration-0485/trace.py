"""Follow-up to stable fault 6. Which gate prevents the host applying
UpdateProne after all four resource reads? Only one plain non-stack run.
Count the existing short-circuit evaluation without changing its result."""
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0485')
h=w/'candidate-src/src/game/gsc_host'
def put(p,data):
    if __name__=='verify':assert p.read_bytes()==data
    else:p.write_bytes(data)
def change(data,old,new):
    assert data.count(old)==1,old
    return data.replace(old,new)
t=w/'narrow'
if __name__!='verify':t.mkdir(exist_ok=True)
for p in (w/'traced').glob('g_cod1*'):put(t/p.name,p.read_bytes())
p=h/'g_cod1_actor_look_host.inc'
data=change(p.read_bytes(),b'ActorMapAvailable()&&TurretAnimationMapCurrent(cod1TurretAnimationReceipt)&&',
 b'ActorMapAvailable()&&(++scopeChecks,observedReceipt=cod1TurretAnimationReceipt,scopePass=TurretAnimationMapCurrent(cod1TurretAnimationReceipt))&&')
put(t/p.name,data)
p=h/'g_cod1_actor_active_prone.inc'
data=change(p.read_bytes(),b' if(!v.q.runtime_identity||!v.q.catalog_identity||!ActorLookBegin(',b' ++proneChecks; if(!v.q.runtime_identity||!v.q.catalog_identity||!ActorLookBegin(')
data=change(data,b' m=calloc(1,sizeof(*m));if(!m)goto done;',b' ++pastScope; m=calloc(1,sizeof(*m));if(!m)goto done;')
put(t/p.name,data)
data=change((w/'map.c').read_bytes(),b'for(backend=0;backend<2;backend++)for(fault=0;fault<8;fault++){wide=!!backend;run();}',b'backend=wide=0;fault=6;run();')
put(w/'trace_map.c',data)
data=change((w/'probe.c').read_bytes(),b'#include "traced/g_cod1_entity_host.c"',b'''static unsigned scopeChecks,scopePass,proneChecks,pastScope;
static unsigned long long observedReceipt;
#include "narrow/g_cod1_entity_host.c"''')
data=change(data,b'    beforeCall();',b'''    scopeChecks=proneChecks=pastScope=0;scopePass=1;observedReceipt=1;
    beforeCall();''')
data=change(data,b'    afterCall();',b'''    afterCall();
    printf("prone=%u scope=%u receipt=%llu result=%u past=%u graph=%d\\n",proneChecks,scopeChecks,observedReceipt,scopePass,pastScope,cod1GenericActors->used);
    assert(proneChecks==1&&scopeChecks==1&&!observedReceipt&&!scopePass&&!pastScope);''')
put(w/'trace_probe.c',data)
put(w/'trace_vfs.py',change(change((w/'vfs.py').read_bytes(),b'len(runs)==16',b'len(runs)==1'),b"kind in ('plain','asan')",b"kind=='trace'"))
cmd=change((w/'probe.cmd').read_bytes(),b'N=map.c probe.c',b'N=trace_map.c trace_probe.c')
put(w/'trace.cmd',change(cmd,b'python -B vfs.py',b'python -B trace_vfs.py'))
