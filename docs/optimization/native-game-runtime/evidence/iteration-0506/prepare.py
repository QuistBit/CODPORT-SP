from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0506')
prev=w.parent/'iteration-0505'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0505/BUILD_INPUTS.json').read_bytes())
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
assert aggregate(before)==b['source']['after'] and len(before)==1937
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
game='src/game/'
f=v+'gsc_fixture.h'
t=read(base/f)
node='typedef struct {uint64_t epoch;uint32_t index,generation;} GscNodeRef;'
t=sub(t,node+'\n','')
t=sub(t,'enum { GSC_ACTOR_GRENADE_CHECK',node+'\nenum { GSC_ACTOR_GRENADE_CHECK')
t=sub(t,'GSC_ACTOR_MAGIC_MANUAL };','GSC_ACTOR_MAGIC_MANUAL, GSC_SENTIENT_SET_FRIENDLY_CHAIN };')
t=sub(t,'        int notify;\n    } operand;', '        GscNodeRef node;\n        int notify;\n    } operand;')
put(root/f,t.encode())
edit(v+'gsc_fixture.c',
 ('descriptor <= ENTITY_METHOD_ACTOR_METHOD_BASE + GSC_ACTOR_MAGIC_MANUAL','descriptor <= ENTITY_METHOD_ACTOR_METHOD_BASE + GSC_SENTIENT_SET_FRIENDLY_CHAIN'),
 ('"isdeflected", "magicgrenademanual"};', '"isdeflected", "magicgrenademanual", "setfriendlychain"};'))
edit(v+'gsc_vm_actor_methods.inc',
 ('    if (request.method == GSC_ACTOR_MAGIC_MANUAL) {','''    if (request.method == GSC_SENTIENT_SET_FRIENDLY_CHAIN) {
        request.invalid_operands=argc!=1 || !args || !node_value_valid(runtime,args);
        if(!request.invalid_operands)request.operand.node=args[0].node;
    } else if (request.method == GSC_ACTOR_MAGIC_MANUAL) {'''))
edit(v+'gsc_session.h',('int gsc_session_prediction_graph_bound(','''int gsc_session_chain_graph_bound(const GscSession *,uint64_t,uint64_t,
    const GscActorMethodRequest *,void (*)(uint64_t));
int gsc_session_chain_graph_ref(GscSession *,uint64_t,uint64_t,
    const GscActorMethodRequest *,void (*)(uint64_t),GscMapExecutionCertificate,GscNodeScriptRef);
int gsc_session_prediction_graph_bound('''))
edit(v+'gsc_session_actor_methods.inc',
 ('''int gsc_session_prediction_graph_bound(const GscSession *s,uint64_t id,uint64_t receipt,
    const GscActorMethodRequest *q,void (*retire)(uint64_t)) {''',
  '''static int session_method_graph_bound(const GscSession *s,uint64_t id,uint64_t receipt,
    const GscActorMethodRequest *q,void (*retire)(uint64_t),int method) {'''),
 ('q==&l->forwarded && q->method==GSC_ACTOR_PREDICT_ORIGIN_ANGLES &&','q==&l->forwarded && q->method==method &&'),
 ('int gsc_session_prediction_graph_refs(',inc('session.inc')+'int gsc_session_prediction_graph_refs('))
edit(h+'g_cod1_actor_methods_game.inc',
 ('static int GscActorMethodGameInvoke(',inc('game.inc')+'static int GscActorMethodGameInvoke('),
 ('    if (request->method == GSC_ACTOR_BEGIN_PREDICTION ||','''    if (request->method == GSC_SENTIENT_SET_FRIENDLY_CHAIN) {
        if(request->invalid_operands){
            if(cap)snprintf(error,cap,"SetFriendlyChain expects exactly one path node");
            return 0;
        }
        if(gscChainCall || !gsc_session_actor_method_bound(call.session,request,current,context))return 0;
        gscChainCall=&call;
        why=G_Cod1SentientSetFriendlyChain(call.session,call.session_id,request,&call);
        gscChainCall=NULL;
        reply.kind=GSC_ACTOR_METHOD_RESULT_VOID;
    } else if (request->method == GSC_ACTOR_BEGIN_PREDICTION ||'''))
edit(game+'g_cod1_node_host.h',
 ('void G_Cod1NodeGraphStageDiscard(',inc('api.inc')+'void G_Cod1NodeGraphStageDiscard('))
edit(game+'g_cod1_node_graph_stage.inc',
 ('static void Cod1GraphRelease(void){\n Cod1RouteGraphClear();','''static uint64_t cod1ChainRetiring;
int G_Cod1NodeRetiringChain(uint64_t receipt){return receipt && receipt==cod1ChainRetiring;}
static void Cod1GraphRelease(void){
 if(cod1GraphReceipt){
    cod1ChainRetiring=cod1GraphReceipt;
    G_Cod1SentientGraphReleased(cod1ChainRetiring);
    cod1ChainRetiring=0;
 }
 Cod1RouteGraphClear();'''),
 ('#include "g_cod1_actor_read_phase.h"',inc('graph.inc')+'#include "g_cod1_actor_read_phase.h"'))
edit(h+'g_cod1_actor_registry.inc',
 ('    /* Lifetime-owned nearest node shared with the perception snapshot.', '''    /* Selected chain and optional destination use one graph incarnation. */
    uint64_t chainGraph;
    uint32_t node0044;
    /* Lifetime-owned nearest node shared with the perception snapshot.'''),
 ('#include "g_cod1_actor_observation.inc"',inc('actor.inc')+'#include "g_cod1_actor_observation.inc"'))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1937 and len(changes)==9,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
