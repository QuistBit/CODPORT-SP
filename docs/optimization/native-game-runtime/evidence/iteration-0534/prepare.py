from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0534')
prev=w.parent/'iteration-0533'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0533/BUILD_INPUTS.json').read_bytes())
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
assert aggregate(before)==b['source']['after'] and len(before)==1939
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
edit(v+'gsc_vm_arrays.inc',('in [-0x7e0000,0x7fffff] or type 2.', 'in [-0x7e0000,0x7fffff] or type 1.'))
edit(v+'gsc_fixture.h',
 ('argc==1 carries single_kind/string.', 'argc==1 carries its tag and any scalar, vector or string payload.'),
 ('GSC_ACTOR_SPAWN_FUNCTION };','GSC_ACTOR_SPAWN_FUNCTION, GSC_ACTOR_SPAWN_OTHER };'),
 ('char single_string[128]; } GscActorSpawnRequest;', '''union {
                     char single_string[128];
                     struct { int integer,exact; int32_t integer_value; float number; } scalar;
                     float single_vector[3];
                 }; } GscActorSpawnRequest;'''),
 before_line('uint64_t gsc_actor_spawn_prepare_program(', 'int gsc_actor_spawn_call_current(const GscRuntime *,const GscActorSpawnRequest *,int);\n'))
edit(v+'gsc_vm_actor_spawn.inc',
 ('case V_NUMBER:request.single_kind=GSC_ACTOR_SPAWN_NUMBER;break;', '''case V_NUMBER:
            request.single_kind=GSC_ACTOR_SPAWN_NUMBER;
            request.scalar.integer=args[0].integer;
            request.scalar.exact=args[0].integer_exact;
            request.scalar.integer_value=args[0].integer_value;
            request.scalar.number=args[0].number;
            break;'''),
 ('case V_VECTOR:request.single_kind=GSC_ACTOR_SPAWN_VECTOR;break;', '''case V_VECTOR:
            request.single_kind=GSC_ACTOR_SPAWN_VECTOR;
            memcpy(request.single_vector,args[0].vector,sizeof(request.single_vector));break;'''),
 ('default:return rfail(r,line,"invalid dospawn optional value tag");','default:request.single_kind=GSC_ACTOR_SPAWN_OTHER;break;'),
 before_line('uint64_t gsc_actor_spawn_commit_program(','''int gsc_actor_spawn_call_current(const GscRuntime*r,const GscActorSpawnRequest*q,int logical){
    return r&&r->now_ms==logical&&r->executing_task&&!r->executing_task->context_retired&&
        r->executing_task->status!=TASK_DEAD&&gsc_actor_spawn_prepare_program(r,q)&&
        gsc_projected_spawn_entry_program(r,&q->spawner);
}
'''))
edit(v+'gsc_session.h',before_line('uint64_t gsc_session_spawn_prepare_program(',
 'int gsc_session_spawn_call_current(const GscSession *,uint64_t,const GscActorSpawnRequest *,int);\n'))
edit(v+'gsc_session_spawn_entry.inc',before_line('/* Delivery/cancellation scope', '''/* The exact synchronous forwarding slot and the VM's independent saved
 * request must still agree. A copied request cannot start a second call. */
int gsc_session_spawn_call_current(const GscSession*s,uint64_t id,const GscActorSpawnRequest*q,int host){
    return s&&q&&q==s->actor_spawn_prepare_request&&s->busy&&s->runtime&&
        s->actor_spawn_preparing&&s->actor_spawners_enabled&&!s->abort_requested&&
        gsc_session_running_at(s,id,s->view.logical_ms,host)&&s->view.last_host_ms==host&&
        (!s->root_map_enabled||s->root_map.receipt==q->spawner.epoch)&&
        gsc_actor_spawn_call_current(s->runtime,q,s->view.logical_ms);
}

'''))
p=h+'g_cod1_actor_teleport.inc'
old=read(base/p)
assert old.count('ActorTeleportViewer(')==3
edit(p,(old,old.replace('ActorTeleportViewer(','ActorPlayerEye(')))
p=h+'g_cod1_actor_spawn_factory.inc'
edit(p,
 ('/* Genuine current force1 factory.','/* Common Actor factory for both original wrappers.'),
 before_line('int G_Cod1ActorFactoryPrepareSession(',inc('gate.inc')+'\n'),
 ('    !(program=gsc_session_spawn_prepare_program(s,id,&q))||','    !gsc_session_spawn_call_current(s,id,input,level.time)||\n    !(program=gsc_session_spawn_prepare_program(s,id,&q))||'),
 (block(p,' if(q.arg_count==1){',' if(g_cod1AIDisableSpawn.integer)'),''' if(!ActorFactoryTarget(&q,&request.targetname,error,cap))return 0;
'''),
 ('ok=level.time==now&&ActorFactoryPrepareCurrent(f);','ok=level.time==now&&ActorFactoryPrepareCurrent(f)&&gsc_session_spawn_call_current(s,id,input,now);'),
 (block(p,' if(q.wrapper!=GSC_ACTOR_SPAWN_STALINGRAD){',' /* Fresh native destination'),''' memset(f,0,sizeof(*f));f->busy=1;f->phase=1;f->session=s;f->id=id;f->program=program;
 f->intake=intake;f->request=q;
 if(q.wrapper==GSC_ACTOR_SPAWN_DOSPAWN){
    int admitted=ActorFactoryAdmit(f,input,&source,count.integer);
    if(admitted<=0){
        memset(f,0,sizeof(*f));
        if(!admitted)return 1;
        EntityError(error,cap,"spawn query requires a current map, caller, area and player view");return 0;
    }
 }
 if(cod1ActorFactorySerial==UINT64_MAX){memset(f,0,sizeof(*f));goto refused;}
 f->operation=++cod1ActorFactorySerial;
'''))
revision_headers=json.loads(prior(520,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==7,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
