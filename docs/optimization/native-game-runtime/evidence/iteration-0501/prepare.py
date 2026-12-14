from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0501')
prev=w.parent/'iteration-0499'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0499/BUILD_INPUTS.json').read_bytes())
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():pin(p.read_bytes()) for p in (folder/'src').rglob('*') if p.is_file()}
def read(p):return p.read_text(encoding="utf-8-sig")
def put(p,data):
    if __name__=='verify':assert p.read_bytes()==data,p
    elif not p.exists() or p.read_bytes()!=data:p.write_bytes(data)
def sub(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
before=scan(base)
assert aggregate(before)==b['source']['after'] and len(before)==1936
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    put(root/name,t.encode())
source=Path(__file__).parent
def prior(n,f):
    p=d/f'iteration-{n:04d}'/f
    raw=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]
    return raw.decode()
def inc(name):return read(source/name).strip()+'\n'
ground=prior(472,'g_cod1_actor_ground6.h')
# Use the common geometry only. The state 6 entry policy, timers, tick
# advancement and linking are not a body conversion.
ground=ground[ground.index('#include'):ground.index('static int Ground6Build')]
ground=ground[:ground.index('typedef struct {\n c1apr14State_t pose;\n int setTimers')]+ground[ground.index('typedef struct {\n const Ground6Request *live;'):]
ground='/* Original 2004D310 terrain sampling shared by state 6 and the transferred row. */\n'+ground
put(root/h/'g_cod1_pose_ground.inc',ground.encode())
edit(h+'g_cod1_actor_generic_host.inc',
 ('} C1BodyModel;', '''} C1BodyModel;
enum { C1BODY_POSE_CAPTURED=1, C1BODY_POSE_READY=2 };
typedef struct {
 uint32_t cells[6];
 int tick;
 unsigned char phase,support;
 uint64_t model,topology;
} C1BodyPose;'''),
 (' C1BodyModel models[C1MAP_BODY_COUNT];',''' C1BodyModel models[C1MAP_BODY_COUNT];
 C1BodyPose pose[C1MAP_BODY_COUNT];
 int poseBusy,poseCancelled;'''),
 (' memset(cod1MapTrees.models,0,sizeof(cod1MapTrees.models));',''' memset(cod1MapTrees.models,0,sizeof(cod1MapTrees.models));
 if(cod1MapTrees.poseBusy)cod1MapTrees.poseCancelled=1;
 memset(cod1MapTrees.pose,0,sizeof(cod1MapTrees.pose));'''))
marker='static int ActorMapBodyReady(const C1MapBodyMove*q){'
owner='/* Private storage consumer only.'
edit(h+'g_cod1_entity_host.c',
 (' cod1MapTrees.detached[i]=1;',' memset(cod1MapTrees.pose+i,0,sizeof(C1BodyPose));\n cod1MapTrees.detached[i]=1;'),
 (marker,inc('capture.inc')+'\n'+marker),
 (' if(a->alive||!a->nativeDataInitialized||!a->dataInitialized||a->modelBusy||a->modelMethodBusy||',
  ''' if(cod1MapTrees.poseBusy||!BodyPoseUnattached(&q->lease.entity)||
    a->alive||!a->nativeDataInitialized||!a->dataInitialized||a->modelBusy||a->modelMethodBusy||'''),
 (' C1MapBodySnapshot*s;',' C1MapBodySnapshot*s;\n C1BodyPose captured;'),
 (' if(!ActorMapBodyReady(&q))return 0;', ''' if(!ActorMapBodyReady(&q)||!BodyPoseCapture(cod1Actors+q.lease.actorIndex,q.now,&captured))return 0;'''),
 (' cod1MapTrees.body[q.slot]=*r;', ' cod1MapTrees.body[q.slot]=*r;\n cod1MapTrees.pose[q.slot]=captured;'),
 ('static int BodyMapClose(void){\n unsigned i;', '''static int BodyMapClose(void){
 unsigned i;
 if(cod1MapTrees.poseBusy){cod1MapTrees.poseCancelled=1;return 0;}'''),
 (owner,'#include "g_cod1_pose_ground.inc"\n'+inc('owner.inc')+'\n'+owner))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1937 and len(changes)==3,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
