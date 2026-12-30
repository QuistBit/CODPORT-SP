from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0529')
prev=w.parent/'iteration-0528'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0528/BUILD_INPUTS.json').read_bytes())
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
assert aggregate(before)==b['source']['after'] and len(before)==1938
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    if b'\r\n' in (base/name).read_bytes():t=t.replace('\n','\r\n')
    put(root/name,t.encode())
source=Path(__file__).parent
def prior(n,f):
    p=d/f'iteration-{n:04d}'/f
    raw=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]
    return raw.decode()
def inc(name):return read(source/name).strip()+'\n'
def before_line(anchor,data):
    return anchor,data+anchor

def block(name,a,b):
    s=read(base/name);start=s.index(a)
    return s[start:s.index(b,start)]
vhead=v+'actor-float-profile.h'
edit(vhead,before_line('int R243ActorFloatRuntimeMaskCurrent(',
'''int Cod1ActorFloatGraphBound(const R243ActorFloatRequest*,uint64_t,uint64_t,void(*)(uint64_t),GscMapExecutionCertificate,int);
int G_Cod1NodeGraphPathRead(const R243ActorFloatRequest*,uint64_t);
int G_Cod1ActorFloatPathCurrent(const R243ActorFloatRequest*,uint64_t,int);
'''))
a=v+'stance-session.inc'
common=block(a,' if(s->node_graph_id!=id||',' if(!validate)return 1;')
edit(a,(common,' if(!Cod1SessionQueryGraphCurrent(s,id,receipt,retire,map))return 0;\n'),
before_line('int R243StanceGraphBound(',
'''static int Cod1SessionQueryGraphCurrent(GscSession*s,uint64_t id,uint64_t receipt,
 void(*retire)(uint64_t),GscMapExecutionCertificate map){
 if(!s||!id||!receipt||!retire||!map.receipt||!map.current)return 0;
'''+common+''' return 1;
}
'''))
a=v+'actor-float-session.inc'
edit(a,('int consumed;} R243ActorFloatSessionFrame;', 'int consumed,graphChecking;} R243ActorFloatSessionFrame;'),
('q!=&f->id.q||q->method!=R243_ACTOR_FLOAT_ENEMY||','q!=&f->id.q||f->graphChecking||!R243ActorFloatMask(q->method)||'),
before_line('static int r243_actor_float_session_validate(',inc('route_session.inc')),
('typedNumberOrUndefined1 nonemptyPathHOLD1','typedNumberOrUndefined1 retainedPathRead1'))
a='src/game/g_cod1_node_graph_stage.inc'
common=block(a,' return cod1GraphBusy&&!cod1GraphCancelled&&cod1GraphPublished&&!cod1GraphWorld&&\n  receipt&&receipt==cod1GraphReceipt&&revision&&revision==cod1GraphTopologyRevision&&','&&R243StanceGraphBound(')
physical='  (physical==-1||(unsigned)physical<cod1GraphStaged->count)&&\n'
assert physical in common
edit(a,(common,''' return Cod1PublishedRouteOwner(id,receipt,revision,map)&&
  (physical==-1||(unsigned)physical<cod1GraphStaged->count)'''),
before_line('static int StanceGraphOwner(',
'''#include "cod1_gsc/actor-float-profile.h"
static int Cod1PublishedRouteOwner(uint64_t id,uint64_t receipt,
 uint64_t revision,GscMapExecutionCertificate map){
'''+common.replace(physical,'')+''';
}
'''+inc('route_graph.inc')))
a=h+'g_cod1_actor_float.inc'
edit(a,
(block(a,'static int r243_actor_float_game_fence(','/* GAME 20068F40.'),''),
before_line('static int r243_actor_float_game_query(',inc('route_calc.inc')+inc('route_read.inc')),
(block(a,' if(!R243ActorFloatMask(q.method)||!q.program||',' memset(f,0,sizeof(*f));f->q=f->seal=q;'),
''' if(!R243ActorFloatMask(q.method)||!q.program||!q.runtime||!q.catalog||!q.call||
    !ActorFloatReceiver(&q.entity,distance,&lease))return 0;
 f=&cod1ActorFloatRead;
'''),
(block(a,' if(q.method==COD1_ACTOR_MOTION_ANGLE){\n  float angle;', ' /* The VM and Session callbacks run under the constructor read guard.'),
''' if(!distance){
  float value;
  if(!ActorFloatRoute(f,&value)){
   if(error&&cap)snprintf(error,cap,"actor route requires current movement and path ownership");
   goto done;
  }
  memcpy(&f->reply.bits,&value,sizeof(value));
  if(!ActorFloatReplyValid(q.method,f->reply))goto done;
  *out=f->reply;ok=1;goto done;
 }
'''),
('if(!distance||!G_Cod1AiDomainFenceRead(', 'if(!G_Cod1AiDomainFenceRead('),
(' if(distance){f->source=NULL;f->current=NULL;f->context=NULL;}\n else free(f);', ' f->source=NULL;f->current=NULL;f->context=NULL;'),
('static R243ActorFloatGameFrame cod1ActorFloatDistanceRead;', 'static R243ActorFloatGameFrame cod1ActorFloatRead;'),
('&cod1ActorFloatDistanceRead,sizeof(cod1ActorFloatDistanceRead)', '&cod1ActorFloatRead,sizeof(cod1ActorFloatRead)'))
edit(v+'gsc_fixture.c',('if(descriptor==R243_ACTOR_FLOAT_ENEMY)return argc>=0&&argc<=MAX_PARAMS;',
 'if(R243ActorFloatMask(descriptor))return argc>=0&&argc<=MAX_PARAMS;'))
edit(h+'g_cod1_gsc_test.c',('if(mapActors&&!gsc_session_select_r243_actor_float(gscTestSession,R243GameActorFloatHost(),error,sizeof(error))){G_Printf("[Campaign] Sentient distance selection refused:',
 'if(mapActors&&!gsc_session_select_r243_actor_float_methods(gscTestSession,R243GameActorFloatHost(),7u,error,sizeof(error))){G_Printf("[Campaign] Actor route and Sentient query selection refused:'))
revision_headers=json.loads(prior(520,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1938 and len(changes)==7,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
