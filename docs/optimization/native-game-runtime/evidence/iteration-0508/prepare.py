from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0508')
prev=w.parent/'iteration-0507'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0507/BUILD_INPUTS.json').read_bytes())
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
def span(name,left,right,repl):
    t=read(base/name)
    start=t.index(left)
    e=t.index(right,start+1)
    put(root/name,(t[:start]+repl+t[e:]).encode())
span(game+'g_cod1_actor_critical_core.h','/* Selected native 0x2004e060','/* The original wrapper',inc('queue.inc'))
span(game+'g_cod1_actor_scripted_queue_core.h','    cod1ActorCriticalState_t staged;int i,first=-1;','\n}',
     '    return Cod1ActorPlanPush(s,9);')
span(game+'g_cod1_actor_traverse_core.h',' cod1ActorCriticalState_t next;int i,first=-1;','\n}',
     ' return Cod1ActorPlanPush(s,11);')
f=h+'g_cod1_script_damage_plan.h'
t=read(base/f)
a=t.index('    int i;',t.index('static int SDQueuePlan('))
z=t.index('    *out=q;',a)
t=t[:a]+'    int result;'+t[a+10:t.index('        /* Admission starts',a)]+'''        q=*input;
        result=Cod1ActorPlanPush(&q,7);
        if(result<=0)return result<0?SD_INVALID:SD_NO_CHANGE;
    }
'''+t[z:]
put(root/f,t.encode())
edit(v+'gsc_fixture.h',
 ('GSC_ACTOR_IS_SUPPRESSED, GSC_ACTOR_CAN_ATTACK_ENEMY_NODE };','''GSC_ACTOR_IS_SUPPRESSED, GSC_ACTOR_CAN_ATTACK_ENEMY_NODE,
    GSC_ACTOR_ANIM_CUSTOM, GSC_ACTOR_PUSH_PLAYER };'''),
 ('typedef struct GscActorMethodRequest {','''/* Stable token pair and resolved VM indices, never a borrowed code address. */
typedef struct { uint64_t program, runtime; int module, function; } GscActorCallable;
typedef struct GscActorMethodRequest {'''),
 ('        GscNodeRef node;\n        int notify;', '''        GscNodeRef node;
        GscActorCallable callable;
        int push_player;
        int notify;'''))
edit(v+'gsc_fixture.c',
 ('typedef struct { uint64_t program, runtime; int module, function; } FunctionIdentity;',
  'typedef GscActorCallable FunctionIdentity;'),
 ('descriptor <= ENTITY_METHOD_ACTOR_METHOD_BASE + GSC_ACTOR_CAN_ATTACK_ENEMY_NODE',
  'descriptor <= ENTITY_METHOD_ACTOR_METHOD_BASE + GSC_ACTOR_PUSH_PLAYER'),
 ('"cantattackfromcover", "issuppressed", "canattackenemynode"};',
  '"cantattackfromcover", "issuppressed", "canattackenemynode", "animcustom", "pushplayer"};'),
 ('return actor_method_kind(descriptor)>=GSC_ACTOR_CANT_ATTACK_FROM_COVER ||',
  '''return (actor_method_kind(descriptor)>=GSC_ACTOR_CANT_ATTACK_FROM_COVER &&
                actor_method_kind(descriptor)<=GSC_ACTOR_CAN_ATTACK_ENEMY_NODE) ||'''))
edit(v+'gsc_vm_actor_methods.inc',
 ('typedef struct {char event[64],payload[128];} ActorMethodNote;',inc('boolean.inc')+'typedef struct {char event[64],payload[128];} ActorMethodNote;'),
 ('    if (request.method == GSC_SENTIENT_SET_FRIENDLY_CHAIN) {','''    if (request.method == GSC_ACTOR_ANIM_CUSTOM) {
        request.invalid_operands=argc<1 || !args || !function_value_valid(runtime,args);
        if(!request.invalid_operands)request.operand.callable=args[0].function;
    } else if (request.method == GSC_ACTOR_PUSH_PLAYER) {
        request.invalid_operands=argc<1 || !args || !actor_method_bool(args,&request.operand.push_player);
    } else if (request.method == GSC_SENTIENT_SET_FRIENDLY_CHAIN) {'''))
edit(h+'g_cod1_actor_methods_game.inc',
 ('q->method<=GSC_ACTOR_CAN_ATTACK_ENEMY_NODE &&\n        !q->invalid_operands && !q->initializing &&',
  '''q->method<=GSC_ACTOR_PUSH_PLAYER &&
        (!q->invalid_operands || q->method>=GSC_ACTOR_ANIM_CUSTOM) && !q->initializing &&'''),
 ('request->method <= GSC_ACTOR_CAN_ATTACK_ENEMY_NODE) {\n        if(request->invalid_operands){',
  '''request->method <= GSC_ACTOR_PUSH_PLAYER) {
        if(request->invalid_operands && request->method<GSC_ACTOR_ANIM_CUSTOM){'''),
 ('        if(request->method==GSC_SENTIENT_SET_FRIENDLY_CHAIN){','''        if(request->method==GSC_ACTOR_ANIM_CUSTOM || request->method==GSC_ACTOR_PUSH_PLAYER){
            why=G_Cod1ActorDirective(call.session,call.session_id,request,&call);
            reply.kind=GSC_ACTOR_METHOD_RESULT_VOID;
        }else if(request->method==GSC_SENTIENT_SET_FRIENDLY_CHAIN){'''))
edit(h+'g_cod1_actor_registry.inc',
 ('    cod1ActorQueuedState_t critical;','''    /* Stored on this allocation. Referencing a function does not start it. */
    GscActorCallable custom244;
    char customLabel248[9];
    cod1ActorQueuedState_t critical;'''))
edit(h+'g_cod1_actor_critical.inc',('int G_Cod1ActorCriticalRead(',inc('directive.inc')+'int G_Cod1ActorCriticalRead('))
edit(game+'g_cod1_node_host.h',('const char*G_Cod1ActorCover(','''const char*G_Cod1ActorDirective(GscSession*,uint64_t,const GscActorMethodRequest*,void*);
const char*G_Cod1ActorCover('''))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1937 and len(changes)==11,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
