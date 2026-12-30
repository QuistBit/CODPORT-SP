from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0480')
prev=w.parent/'iteration-0469'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0469/BUILD_INPUTS.json').read_bytes())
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
    ("static int r243_command_vm_private(const void*p,size_t n){\n return ",'''/* This borrow exists only while the VM calls the selected receiver
 * validator. It cannot certify invoke, a controller source or a frame. */
typedef struct {
 const R232ActorAnimationLease *lease;
 const GscEntityRef *borrowed;
 int (*current)(void*);
 void *context;
 uint64_t program,serial;
 GscActorPresenceHost presence;
 int depth,fn,pc;
} MapValidationInput;
static MapValidationInput *mapValidationInput;
GscActorCatalogView R232MapValidationData(const GscRuntime*r,const GscAnimationCatalog*def,
 GscMapExecutionCertificate map,const GscEntityRef*input,int(*current)(void*),void*ctx,
 const GscActorPresenceHost*presence,uint64_t serial){
 MapValidationInput *m=mapValidationInput;
 const R232ActorAnimationLease *l;
 const AnimationNamespaceCatalog *c;
 GscActorCatalogView none={0},v;
 if(!m||!r||!input||input!=m->borrowed||current!=m->current||ctx!=m->context)return none;
 l=m->lease;
 if(l->runtime!=r||!r->map_actor_animations_enabled||r->r243_source_step_active||
    l->checking||!actor_animation_scope(l)||memcmp(input,&l->entity,sizeof(*input))||
    l->task->context_retired||l->task->depth!=m->depth||
    l->task->frames[m->depth-1].fn!=m->fn||l->task->frames[m->depth-1].pc!=m->pc||
    !m->program||m->program!=gsc_runtime_program_identity(r)||r->animation_namespace_busy||
    !r->program->map_animation_names.count||r->animation_namespace.map_certificate.receipt!=map.receipt||
    r->animation_namespace.map_certificate.current!=map.current)return none;
 v=gsc_runtime_actor_catalog_view(NULL,def,m->program,map);
 c=&r->animation_namespace.catalogs[0];
 if(!v.source||v.source!=c->source_token||v.declared!=c->declared_count||
    strcmp(c->tree,"generic_human")||!c->definition.identity||!c->definition.count)return none;
 if(!presence||!presence->current||!serial||!r->actor_presence_enabled)return none;
 if(!m->serial){m->serial=serial;m->presence=*presence;}
 else if(m->serial!=serial||m->presence.current!=presence->current||
         m->presence.user!=presence->user||m->presence.read!=presence->read)return none;
 v.instance=l->instance;v.space=l->catalog;v.definition=c->definition.identity;
 v.nodes=c->definition.count;v.rows_available=v.nodes<=DYNAMIC_TREE_MAX;
 return v;
}
static int r243_command_vm_private(const void*p,size_t n){
 return Cod1ModelStringOverlap(p,n,&mapValidationInput,sizeof(mapValidationInput))||
 (mapValidationInput&&Cod1ModelStringOverlap(p,n,mapValidationInput,sizeof(*mapValidationInput)))||
 '''),
    ("    error[0]=0;ok=host.validate(host.user,&borrowed,l.instance,l.now,error,sizeof(error),call_current,call_context);error[sizeof(error)-1]=0;\n    if(!call_current(call_context))goto retired;",'''    error[0]=0;
    if(r->map_actor_animations_enabled){
        MapValidationInput m={0};Task*t=l.task;
        if(mapValidationInput||!t||t->depth<=0||t->depth>MAX_FRAMES)goto retired;
        m.lease=&l;m.borrowed=&borrowed;m.current=call_current;m.context=call_context;
        m.program=gsc_runtime_program_identity(r);m.depth=t->depth;
        m.fn=t->frames[m.depth-1].fn;m.pc=t->frames[m.depth-1].pc;
        mapValidationInput=&m;
        ok=host.validate(host.user,&borrowed,l.instance,l.now,error,sizeof(error),call_current,call_context);
        mapValidationInput=NULL;
        error[sizeof(error)-1]=0;
        if(!call_current(call_context))goto retired;
        /* The two outer current checks can retire an Actor without changing
         * its entity. Close with the exact callback-free GAME serial reader
         * selected for this map. No proof survives into invoke. */
        if(ok==1&&(!m.serial||!m.presence.current||
           m.presence.current(m.presence.user,&borrowed,m.serial)!=1))goto retired;
    }else{
        ok=host.validate(host.user,&borrowed,l.instance,l.now,error,sizeof(error),call_current,call_context);
        error[sizeof(error)-1]=0;
        if(!call_current(call_context))goto retired;
    }'''))
edit(v+'gsc_session_map_actor_animations.inc',
    ("static int session_map_actor_animation_validate(",'''/* A fresh nonce instead of an address that can recur on the next call.
 * The single validation pair expires before Session dispatches invoke. */
extern GscActorCatalogView R232MapValidationData(const GscRuntime*,const GscAnimationCatalog*,
 GscMapExecutionCertificate,const GscEntityRef*,int(*)(void*),void*,const GscActorPresenceHost*,uint64_t);
static SessionMapActorAnimationLease *sessionMapValidation;
static uintptr_t sessionMapValidationSerial;
static int session_map_validation_private(const void*p,size_t n){
 return session_animation_namespace_overlap(p,n,&sessionMapValidation,sizeof(sessionMapValidation))||
  session_animation_namespace_overlap(p,n,&sessionMapValidationSerial,sizeof(sessionMapValidationSerial))||
  (sessionMapValidation&&session_animation_namespace_overlap(p,n,sessionMapValidation,sizeof(*sessionMapValidation)));
}
static int session_map_validation_current(void*ctx){
 SessionMapActorAnimationLease*l=sessionMapValidation;
 if(!l||l->nonce!=(uintptr_t)ctx)return 0;
 if(!session_map_actor_animation_current(l)){l->cancelled=1;return 0;}
 return 1;
}
int MapSessionValidationCaller(int(*current)(void*)){
 return current==session_map_validation_current||sessionMapValidation!=NULL;
}
GscActorCatalogView MapSessionValidationView(GscSession*s,uint64_t id,uint64_t early,
 GscMapExecutionCertificate map,const GscEntityRef*input,uint64_t instance,int now,
 int(*current)(void*),void*ctx,int finish,const GscActorPresenceHost*presence,uint64_t serial){
 SessionMapActorAnimationLease*l=sessionMapValidation;
 GscActorCatalogView none={0},v;
 if(!l||!s||l->s!=s||l->id!=id||l->checking||l->borrowed||
    l->nonce!=(uintptr_t)ctx||current!=session_map_validation_current||input!=&l->forwardedOwner||
    (finish!=0&&finish!=1)||l->taken!=finish||instance!=l->instance||now!=l->hostNow||
    !session_map_actor_animation_scope(l)||!s->actor_admission_attempted||
    s->animation_namespace_map_busy||s->actor_program_busy||!s->actor_cache_ready||
    !s->script_roots_ready||!s->animation_namespace_enabled||!s->map_animation_names.count||
    !early||early!=s->actor_program.receipt||early!=s->actor_bootstrap.map_certificate.receipt||
    s->actor_program.epoch!=map.receipt||l->map.receipt!=map.receipt||l->map.current!=map.current||
    s->animation_namespace_map.receipt!=map.receipt||s->animation_namespace_map.current!=map.current)return none;
 if(!presence||!s->actor_presence_enabled||!s->map_actor_presence_enabled||
    presence->read!=s->actor_presence.read||presence->current!=s->actor_presence.current||
    presence->user!=s->actor_presence.user)return none;
 v=R232MapValidationData(l->r,s->animation_namespace_catalogs[0],map,l->input,l->current,l->context,presence,serial);
 if(!v.program||v.instance!=l->instance||v.program!=s->actor_cache_program||
    v.program!=s->script_roots_program||v.program!=gsc_program_identity(s->program))return none;
 ++l->taken;
 return v;
}
static int session_map_actor_animation_validate('''),
    (" ok=l.host.validate(l.host.user,&l.forwardedOwner,identity,l.hostNow,error,cap,session_map_actor_animation_current,&l);\n return ok==1&&session_map_actor_animation_current(&l);",''' if(sessionMapValidation||sessionMapValidationSerial==UINTPTR_MAX)return 0;
 l.nonce=++sessionMapValidationSerial;sessionMapValidation=&l;
 ok=l.host.validate(l.host.user,&l.forwardedOwner,identity,l.hostNow,error,cap,session_map_validation_current,(void*)l.nonce);
 sessionMapValidation=NULL;
 return ok==1&&l.taken==2&&session_map_actor_animation_current(&l);'''))
edit(v+'gsc_session_animation_namespace.inc',
    ("static int session_animation_namespace_private(",'''static int session_map_validation_private(const void*,size_t);
static int session_animation_namespace_private('''),
    ("return s&&(r243_critical_session_private(p,n)||",'''return s&&(session_map_validation_private(p,n)||r243_critical_session_private(p,n)||'''))
edit(h+'g_cod1_gsc_test.c',
    ("static void GscTestInitPhase( int levelTime,int early ) {",'''extern GscActorCatalogView MapSessionValidationView(GscSession*,uint64_t,uint64_t,
 GscMapExecutionCertificate,const GscEntityRef*,uint64_t,int,int(*)(void*),void*,int,const GscActorPresenceHost*,uint64_t);
GscActorCatalogView G_Cod1MapReceiverView(const cod1ActorBankOwner_t*b,const GscEntityRef*r,
 uint64_t runtime,int now,int(*current)(void*),void*ctx,int finish,uint64_t serial){
 GscMapExecutionCertificate map={G_Cod1EntityMapEpoch(),GscCampaignProgramCurrent};
 GscActorCatalogView none={0},v;
 if(!b||!r||!b->program||!b->id||b->epoch!=map.receipt||!gscTestSession||
    gscTestId!=b->id||!gscVehicleFramesSelected||gscTestStopRequested||gscTestPreparingEarly||
    !gscTestEarlyProgram.prepared||!gscTestEarlyProgram.consumed||gscTestEarlyProgram.cancelled||
    gscTestEarlyProgram.epoch!=b->epoch||gscTestEarlyProgram.id!=b->id||gscTestEarlyProgram.receipt!=b->early)return none;
 v=MapSessionValidationView(gscTestSession,b->id,b->early,map,r,runtime,now,current,ctx,finish,G_Cod1ActorPresenceHost(),serial);
 return v.program==b->program?v:none;
}
static void GscTestInitPhase( int levelTime,int early ) {'''))
edit(h+'g_cod1_actor_placed_init.inc',
    ("int G_Cod1ActorPlacedInitReturn(",'''extern GscActorCatalogView G_Cod1MapReceiverView(const cod1ActorBankOwner_t*,const GscEntityRef*,
 uint64_t,int,int(*)(void*),void*,int,uint64_t);
/* Read-only receiver validation. No tree acquisition, advancing or publication.
 * Reacquire the allocation and catalog after the last callback in this scope. */
static int ActorMapReceiverValidate(const GscEntityRef*input,uint64_t runtime,int now,
 int(*current)(void*),void*ctx){
 const cod1ActorBankOwner_t bank=cod1GenericMapOwner;
 GscEntityRef owner=*input;cod1ActorLease_t lease,after;
 GscActorCatalogView a,b;
 uint64_t peer=cod1GenericMapPeer,look=cod1GenericLookRevision,loco=cod1LocoResources.revision;
 uint64_t face=cod1FaceResources.revision,scripted=cod1ScriptedResources.revision;
 int ok;
 if(!cod1EntityReady||level.spawning||owner.epoch!=bank.epoch||cod1GenericOperation.cancelled||
    !ActorGoalLease(&owner,&lease)||!G_Cod1ActorPlacedMapDataCurrent(&bank,C1GA_COUNT-1)||
    !C1AGO14_Matches(&cod1GenericSourceOrder,C1GA_COUNT,bank.epoch,bank.program))return 0;
 a=G_Cod1MapReceiverView(&bank,input,runtime,now,current,ctx,0,lease.serial);
 if(!a.source||a.declared!=C1GA_COUNT-1||a.instance!=runtime||!a.space||!a.definition)return 0;
 cod1GenericOperation.busy=1;
 ok=current(ctx)==1&&!cod1GenericOperation.cancelled;
 cod1GenericOperation.busy=0;
 if(!ok||now!=level.time||!cod1EntityReady||level.spawning||memcmp(input,&owner,sizeof(owner))||
    peer!=cod1GenericMapPeer||look!=cod1GenericLookRevision||loco!=cod1LocoResources.revision||
    face!=cod1FaceResources.revision||scripted!=cod1ScriptedResources.revision||
    !G_Cod1ActorPlacedMapDataCurrent(&bank,a.declared)||
    !C1AGO14_Matches(&cod1GenericSourceOrder,C1GA_COUNT,bank.epoch,bank.program)||
    !ActorGoalLease(&owner,&after)||memcmp(&lease,&after,sizeof(lease)))return 0;
 b=G_Cod1MapReceiverView(&bank,input,runtime,now,current,ctx,1,after.serial);
 return a.program==b.program&&a.source==b.source&&a.instance==b.instance&&a.space==b.space&&
  a.definition==b.definition&&a.declared==b.declared&&a.nodes==b.nodes;
}
int G_Cod1ActorPlacedInitReturn('''))
edit(h+'g_cod1_actor_generic_host.inc',
    ("static int ActorGenericValidate(void *unused,",'''extern int MapSessionValidationCaller(int(*)(void*));
static int ActorMapReceiverValidate(const GscEntityRef*,uint64_t,int,int(*)(void*),void*);
static int ActorGenericValidate(void *unused,'''),
    ("ActorGenericPrivate(input,sizeof(*input))||!ActorGenericBuild())return 0;",'''ActorGenericPrivate(input,sizeof(*input)))return 0;
 if(MapSessionValidationCaller(current))return cod1GenericMapOwner.program&&ActorMapReceiverValidate(input,runtime,now,current,ctx);
 if(!ActorGenericBuild())return 0;'''))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1936 and len(changes)==6,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==b['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
