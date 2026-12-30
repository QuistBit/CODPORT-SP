from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0514')
prev=w.parent/'iteration-0513'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0513/BUILD_INPUTS.json').read_bytes())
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
vm=v+'gsc_vm_actor_critical.inc'
edit(vm,
 before_line('static int actor_critical_read_label(',inc('vm-owner.inc')),
 before_line(' if(c->label.kind!=V_STRING||',inc('vm-cast.inc')))
session=v+'gsc_session_r243_critical.inc'
part=block(session,'static int r243_critical_session_scope(','static int r243_critical_session_current(')
edit(session,
 ('''typedef struct {
 SessionTurretAnimationLease lease;GscActorCriticalHost host;''','''typedef struct {
 GscRuntime*r;uint64_t id,instance,program;int logical,hostNow;
 GscMapExecutionCertificate root,bootstrap;
} CriticalMapOwner;
typedef struct {
 union {SessionTurretAnimationLease lease;CriticalMapOwner map;};
 GscSession*session;int mapped;GscActorCriticalHost host;'''),
 (part,inc('scope.inc')),
 ('&&r243_critical_session_scope(c);c->checking=0;', '''&&r243_critical_session_scope(c);
 if(ok&&c->mapped)ok=session_actor_program_current(c->session)&&r243_critical_session_scope(c)&&
    session_r237_frame_resources_current(c->session)&&r243_critical_session_scope(c);
 c->checking=0;'''),
 ('session_animation_namespace_private(c->lease.session,out,cap)||session_animation_namespace_private(c->lease.session,error,size)',
  'session_animation_namespace_private(c->session,out,cap)||session_animation_namespace_private(c->session,error,size)'),
 ('int R243CriticalSessionTake(const GscEntityRef*e,uint32_t method,const GscActorCriticalCall*q){',
 'int R243CriticalSessionTake(const GscEntityRef*e,uint32_t method,const GscActorCriticalCall*q,uint64_t epoch,int now){'),
 ('if(!c||!e||!q||c->taken||method!=c->method||','''if(!c||!e||!q||c->taken||method!=c->method||
    (c->mapped&&(e!=&c->entity||q!=&c->forwarded||now!=c->map.hostNow||epoch!=c->map.root.receipt))||
    '''),
 ('memset(&c,0,sizeof(c));session_turret_animation_lease(s,&c.lease,q->current,q->context);c.host=s->critical_provider;',
 'memset(&c,0,sizeof(c));\n'+inc('bind.inc')+' c.host=s->critical_provider;'),
 before_line('int gsc_session_select_r243_critical(',inc('selection.inc')),
 before_line(' h=*input;if(!session_enter(s,error,cap))return 0;',' if(s->map_actor_animations_enabled)return session_map_critical_select(s,input,error,cap);\n'))
game=h+'g_cod1_actor_critical.inc'
take=block(game,'extern int R243CriticalSessionTake(','const GscActorCriticalHost*G_Cod1ActorCriticalSessionHost(')
kernel=block(game,'int G_Cod1ActorCriticalInvoke(','static int ActorCriticalHostInvoke(')
repl=sub(kernel,'int status,ok=0,read=0;', 'int now=level.time,status,ok=0,read=0;')
assert repl.count('call.current(call.context)!=1||!ActorLeaseValid(&lease)')==3
repl=repl.replace('call.current(call.context)!=1||!ActorLeaseValid(&lease)','!ActorCriticalCallCurrent(&lease,now,&call)')
edit(game,(take,inc('actor.inc')),(kernel,inc('current.inc')+repl))
edit(h+'g_cod1_gsc_test.c',before_line('            if(mapActors&&!GscMapSelectActorDrop(','''            if(mapActors&&!gsc_session_select_r243_critical(gscTestSession,G_Cod1ActorCriticalSessionHost(),error,sizeof(error))){G_Printf("[Campaign] Actor critical selection refused: %s\\n",error);GscTestDrop();GscTestLeave();return;}
'''))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1938 and len(changes)==4,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
