from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0507')
prev=w.parent/'iteration-0506'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0506/BUILD_INPUTS.json').read_bytes())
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
edit(v+'gsc_fixture.h',
 ('GSC_SENTIENT_SET_FRIENDLY_CHAIN };','''GSC_SENTIENT_SET_FRIENDLY_CHAIN,
    GSC_ACTOR_CANT_ATTACK_FROM_COVER, GSC_ACTOR_IS_SUPPRESSED, GSC_ACTOR_CAN_ATTACK_ENEMY_NODE };'''))
edit(v+'gsc_fixture.c',
 ('descriptor <= ENTITY_METHOD_ACTOR_METHOD_BASE + GSC_SENTIENT_SET_FRIENDLY_CHAIN',
  'descriptor <= ENTITY_METHOD_ACTOR_METHOD_BASE + GSC_ACTOR_CAN_ATTACK_ENEMY_NODE'),
 ('"magicgrenademanual", "setfriendlychain"};', '''"magicgrenademanual", "setfriendlychain",
                                 "cantattackfromcover", "issuppressed", "canattackenemynode"};'''),
 ('return actor_method_kind(descriptor)==GSC_ACTOR_GRENADE_CHECK ||',
  '''return actor_method_kind(descriptor)>=GSC_ACTOR_CANT_ATTACK_FROM_COVER ||
            actor_method_kind(descriptor)==GSC_ACTOR_GRENADE_CHECK ||'''))
edit(v+'gsc_vm_actor_methods.inc',
 ('    if(request.method==GSC_ACTOR_IS_DEFLECTED){','''    if(request.method>=GSC_ACTOR_CANT_ATTACK_FROM_COVER &&
       request.method<=GSC_ACTOR_CAN_ATTACK_ENEMY_NODE){
        if(reply.kind!=GSC_ACTOR_METHOD_RESULT_INTEGER || (unsigned)reply.integer>1)
            return rfail(runtime,line,"Invalid Actor cover result");
        if(out)scalar_integer(out,reply.integer);
        return 1;
    }
    if(request.method==GSC_ACTOR_IS_DEFLECTED){'''))
edit(v+'gsc_session.h',('int gsc_session_chain_graph_bound(','''int gsc_session_enemy_graph_bound(const GscSession *,uint64_t,uint64_t,
    const GscActorMethodRequest *,void (*)(uint64_t));
int gsc_session_chain_graph_bound('''))
edit(v+'gsc_session_actor_methods.inc',('int gsc_session_chain_graph_bound(',
    inc('session.inc')+'int gsc_session_chain_graph_bound('))
edit(h+'g_cod1_actor_methods_game.inc',
 (prior(506,'game.inc').strip(),inc('game.inc').strip()),
 ('''    if (request->method == GSC_SENTIENT_SET_FRIENDLY_CHAIN) {
        if(request->invalid_operands){
            if(cap)snprintf(error,cap,"SetFriendlyChain expects exactly one path node");
            return 0;
        }
        if(gscChainCall || !gsc_session_actor_method_bound(call.session,request,current,context))return 0;
        gscChainCall=&call;
        why=G_Cod1SentientSetFriendlyChain(call.session,call.session_id,request,&call);
        gscChainCall=NULL;
        reply.kind=GSC_ACTOR_METHOD_RESULT_VOID;''','''    if (request->method >= GSC_SENTIENT_SET_FRIENDLY_CHAIN &&
        request->method <= GSC_ACTOR_CAN_ATTACK_ENEMY_NODE) {
        if(request->invalid_operands){
            if(cap)snprintf(error,cap,"SetFriendlyChain expects exactly one path node");
            return 0;
        }
        if(gscSentientCall || !gsc_session_actor_method_bound(call.session,request,current,context))return 0;
        gscSentientCall=&call;
        if(request->method==GSC_SENTIENT_SET_FRIENDLY_CHAIN){
            why=G_Cod1SentientSetFriendlyChain(call.session,call.session_id,request,&call);
            reply.kind=GSC_ACTOR_METHOD_RESULT_VOID;
        }else{
            reply.kind=GSC_ACTOR_METHOD_RESULT_INTEGER;
            why=G_Cod1ActorCover(call.session,call.session_id,request,&call,&reply.integer);
        }
        gscSentientCall=NULL;'''))
edit(game+'g_cod1_node_host.h',
 ('G_Cod1GameChainTake(', 'G_Cod1GameSentientTake('),('G_Cod1GameChainCurrent(', 'G_Cod1GameSentientCurrent('),
 ('void G_Cod1NodeGraphStageDiscard(',inc('api.inc')+'void G_Cod1NodeGraphStageDiscard('))
edit(game+'bg_cod1_path_navigation.h',
 ('typedef const C1PNGraph*(*C1PNGraphBorrow)',inc('shared.inc')+'typedef const C1PNGraph*(*C1PNGraphBorrow)'),
 (''' if(!path.nearestValid||path.nearestNode<0||!graph->nodes[path.nearestNode].active){
  route.startQueries++;
  if(!C1NRNearestInner(graph->records,graph->count*116,graph->tree,request.origin,192,0xfffffffeu,64,
      request.normals,request.limits,request.planeCount,sight,context,&route.start,borrow!=NULL))return 0;
  path.nearestValid=1;
  path.nearestFallback=route.start.node<0;
  if(route.start.node>=0)path.nearestNode=route.start.node;
  else if(route.start.firstGeometric>=0)path.nearestNode=route.start.firstGeometric;
 }''',''' if(!C1PNSentientNearest(graph,request.origin,request.normals,request.limits,request.planeCount,
     sight,context,borrow!=NULL,&path.nearestNode,&path.nearestValid,&path.nearestFallback,
     &route.startQueries,&route.start))return 0;'''))
edit(game+'g_cod1_node_graph_stage.inc',
 ('static int Cod1ChainScope(','static int Cod1SentientGraphScope('),
 ('''        G_Cod1GameChainCurrent(s,id,q,context,0) &&
        gsc_session_chain_graph_bound(s,id,receipt,q,Cod1GraphSessionRetire) &&
        Cod1NodeRefCurrent(&q->operand.node) && Cod1NodePreparedOwner(cod1NodeEpoch);''',
  '''        G_Cod1GameSentientCurrent(s,id,q,context,0) && Cod1NodePreparedOwner(cod1NodeEpoch);
}
static int Cod1ChainScope(GscSession*s,uint64_t id,const GscActorMethodRequest*q,
                          void*context,uint64_t receipt,uint64_t revision){
    return Cod1SentientGraphScope(s,id,q,context,receipt,revision) &&
        gsc_session_chain_graph_bound(s,id,receipt,q,Cod1GraphSessionRetire) && Cod1NodeRefCurrent(&q->operand.node);'''),
 ('!G_Cod1GameChainCurrent(s,id,q,context,0)','!G_Cod1GameSentientCurrent(s,id,q,context,0)'),
 ('!G_Cod1GameChainCurrent(s,id,q,context,1)','!G_Cod1GameSentientCurrent(s,id,q,context,1)'),
 ('#include "g_cod1_actor_read_phase.h"',inc('graph.inc')+'#include "g_cod1_actor_read_phase.h"'))
edit(h+'g_cod1_actor_registry.inc',
 ('        if(s->chainGraph!=receipt)continue;', '''        if(s->nearestGraphReceipt==receipt){
            s->nearestGraphReceipt=0;s->observation54=0;s->observation58=s->observation59=0;
        }
        if(s->chainGraph!=receipt)continue;'''),
 ('if(!G_Cod1GameChainTake(session,id,q,context) ||','''if(!q || q->method!=GSC_SENTIENT_SET_FRIENDLY_CHAIN ||
       !G_Cod1GameSentientTake(session,id,q,context) ||'''),
 ('G_Cod1GameChainCurrent(', 'G_Cod1GameSentientCurrent('))
edit(h+'g_cod1_actor_route.inc',('static int ActorRouteTrace(',inc('actor.inc')+'static int ActorRouteTrace('))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1937 and len(changes)==11,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
