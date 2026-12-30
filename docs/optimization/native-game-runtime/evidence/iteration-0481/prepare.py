from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0481')
prev=w.parent/'iteration-0480'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0480/BUILD_INPUTS.json').read_bytes())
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
edit(v+'gsc_vm_r232_actor_animations.inc',
    ('''/* This borrow exists only while the VM calls the selected receiver
 * validator. It cannot certify invoke, a controller source or a frame. */''','''/* Only one synchronous check can be exposed at a time. The ordinary
 * invoke checks an independent request against the previously observed
 * allocation. Neither check supplies a controller, frame or tree. */'''),
    (' const GscEntityRef *borrowed;',''' const GscEntityRef *borrowed;
 const GscActorAnimationRequest *request,*expected;'''),
    ('const GscActorPresenceHost*presence,uint64_t serial){','const GscActorPresenceHost*presence,uint64_t serial,const GscActorAnimationRequest*q){'),
    (' l=m->lease;', ''' if(q!=m->request||(q&&(!m->expected||!m->serial||input!=&q->entity||
    memcmp(q,m->expected,sizeof(*q)))))return none;
 l=m->lease;
 if(q&&(q->runtime_identity!=l->instance||q->catalog_identity!=l->catalog||
    q->now_ms!=l->now||m->current!=actor_animation_current||m->context!=l))return none;'''),
    ('    GscActorAnimationRequest q,original;R232ActorAnimationLease l;', '''    MapValidationInput m={0};
    GscActorAnimationRequest q,original;R232ActorAnimationLease l;'''),
    ('MapValidationInput m={0};Task*t=l.task;', 'Task*t=l.task;'),
    ('''    } else {
        error[0]=0;ok=host.invoke(host.user,&q,error,sizeof(error),call_current,call_context);error[sizeof(error)-1]=0;''','''    } else if(r->map_actor_animations_enabled&&!source&&!guarded) {
        if(mapValidationInput||!m.serial||m.lease!=&l)goto retired;
        m.borrowed=&q.entity;m.request=&q;m.expected=&original;
        mapValidationInput=&m;
        error[0]=0;ok=host.invoke(host.user,&q,error,sizeof(error),call_current,call_context);
        mapValidationInput=NULL;
        error[sizeof(error)-1]=0;
    } else {
        error[0]=0;ok=host.invoke(host.user,&q,error,sizeof(error),call_current,call_context);error[sizeof(error)-1]=0;'''))
edit(v+'gsc_session_map_actor_animations.inc',
    (' * The single validation pair expires before Session dispatches invoke. */',' * The receiver check expires before invoke. An ordinary invocation uses a fresh pair. */'),
    ('void*,const GscActorPresenceHost*,uint64_t);','void*,const GscActorPresenceHost*,uint64_t,const GscActorAnimationRequest*);'),
    ('GscActorCatalogView MapSessionValidationView(','''/* -1 offered, 0 exact forwarded request claimed, 1 open, 2 complete.
 * No host callback or permission to write here. */
int MapSessionBeginCommand(const GscActorAnimationRequest*q,int(*current)(void*),void*ctx){
 SessionMapActorAnimationLease*l=sessionMapValidation;
 if(!l||!l->borrowed||l->taken!=-1||l->checking||q!=&l->q||
    current!=session_map_validation_current||l->nonce!=(uintptr_t)ctx||
    !session_map_actor_animation_scope(l))return 0;
 l->taken=0;
 return 1;
}
GscActorCatalogView MapSessionValidationView('''),
    ('l->id!=id||l->checking||l->borrowed||','l->id!=id||l->checking||'),
    ('input!=&l->forwardedOwner||','input!=(l->borrowed?&l->q.entity:&l->forwardedOwner)||'),
    ('l->current,l->context,presence,serial);','l->current,l->context,presence,serial,l->borrowed);'),
    (''' }else ok=fence(fenceContext)&&l.host.invoke(l.host.user,&l.q,error,cap,fence,fenceContext)==1&&fence(fenceContext)&&(!command||l.taken);''',''' }else if(!command){
  if(!fence(fenceContext)||sessionMapValidation||sessionMapValidationSerial==UINTPTR_MAX)return 0;
  l.nonce=++sessionMapValidationSerial;l.taken=-1;sessionMapValidation=&l;
  ok=l.host.invoke(l.host.user,&l.q,error,cap,session_map_validation_current,(void*)l.nonce)==1&&l.taken==2;
  sessionMapValidation=NULL;
  ok=ok&&fence(fenceContext);
 }else ok=fence(fenceContext)&&l.host.invoke(l.host.user,&l.q,error,cap,fence,fenceContext)==1&&fence(fenceContext)&&l.taken;'''))
edit(h+'g_cod1_actor_immediate_host.inc',
    ('static int ActorImmediateInvoke(void*unused,','''extern int MapSessionBeginCommand(const GscActorAnimationRequest*,int(*)(void*),void*);
static int ActorImmediateInvoke(void*unused,'''),
    (' if(input->method==GSC_ACTOR_ANIMATION_ANIM_MODE)return ActorAnimationMotionInvoke(input,error,cap,current,ctx);',''' /* The command has its own one-shot borrow. Reacquire the live Actor
  * and resources around current() before any ordinary map dispatch.
  * The existing mutation and frame checks still apply independently. */
 if(MapSessionValidationCaller(current)){
  if(cod1GenericOperation.busy||!cod1GenericMapOwner.program||input->now_ms!=level.time||
     ActorGenericPrivate(input,sizeof(*input))||ActorGenericPrivate(error,cap)||
     !MapSessionBeginCommand(input,current,ctx)||
     !ActorMapReceiverValidate(&input->entity,input->runtime_identity,input->now_ms,current,ctx))return 0;
 }
 if(input->method==GSC_ACTOR_ANIMATION_ANIM_MODE)return ActorAnimationMotionInvoke(input,error,cap,current,ctx);'''))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1936 and len(changes)==3,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==b['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
