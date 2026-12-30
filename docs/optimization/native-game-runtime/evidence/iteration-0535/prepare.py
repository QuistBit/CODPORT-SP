from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0535')
prev=w.parent/'iteration-0534'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0534/BUILD_INPUTS.json').read_bytes())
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
edit('src/game/g_main.c',
 ("vmCvar_t g_cod1AIDebugThreat,g_cod1AIDisableSpawn;",
  '''vmCvar_t g_cod1AIDebugThreat,g_cod1AIDisableSpawn;
/* Native200A52A8 is a separate constructor control. Reject unregistered use. */
vmCvar_t g_cod1SpawnAI = { -1 };'''),
 ("\t{ &g_cod1AIDisableSpawn,",
  '''	{ &g_cod1SpawnAI, "g_spawnai", "1", CVAR_LATCH | CVAR_CHEAT, 0, qfalse },
	{ &g_cod1AIDisableSpawn,'''))
edit('src/game/g_cod1_actor.h',
 ('''typedef struct {
    int staticProjected,overrideApplied;''',
  '''/* Session only. Reasons describe the constructor decision. They do
 * not authorize returning undefined without the original free and scope. */
typedef enum {
    COD1_ACTOR_BIRTH_NONE, COD1_ACTOR_BIRTH_DISABLED,
    COD1_ACTOR_BIRTH_NO_ACTOR, COD1_ACTOR_BIRTH_NO_SENTIENT
} cod1ActorBirthRefusal_t;
typedef struct {
    int staticProjected,overrideApplied;
    cod1ActorBirthRefusal_t refusal;'''))
edit(h+'g_cod1_actor_registry.inc',
 ('''static int ActorReserve( const GscEntityRef *entity, cod1ActorLease_t *out,
    int player, char *error, size_t size ) {''',
  '''static int ActorReserveSelected( const GscEntityRef *entity, cod1ActorLease_t *out,
    int player, char *error, size_t size, cod1ActorBirthRefusal_t *refusal ) {'''),
 ("if ( ai < 0 ) { EntityError( error, size, \"actor pool exhausted; native forced eviction is unsupported\" ); return 0; }",
  '''if ( ai < 0 ) {
            /* 4C226 calls eviction and retries only for flag 2. That branch
             * still requires the genuine selector and cannot publish NULL. */
            if ( refusal && !(g_entities[ref.slot].spawnflags & 2) )
                *refusal = COD1_ACTOR_BIRTH_NO_ACTOR;
            EntityError( error, size, "actor pool exhausted; native forced eviction is unsupported" ); return 0;
        }'''),
 ("        EntityError( error, size, \"sentient pool exhausted;",
  '''        if ( refusal ) *refusal = COD1_ACTOR_BIRTH_NO_SENTIENT;
        EntityError( error, size, "sentient pool exhausted;'''),
 ("int G_Cod1ActorReserve( const GscEntityRef *entity,",
  '''static int ActorReserve( const GscEntityRef *entity, cod1ActorLease_t *out,
    int player, char *error, size_t size ) {
    return ActorReserveSelected( entity, out, player, error, size, NULL );
}
int G_Cod1ActorReserve( const GscEntityRef *entity,'''))
edit(h+'g_cod1_actor_spatial.inc',
 ("cod1SpatialTraceQuery_t request;",
  "cod1SpatialTraceQuery_t request, expected;"),
 ("    status = trap_Cod1SpatialCapsuleTrace( &request, &trace );",
  '''    expected = request;
    status = trap_Cod1SpatialCapsuleTrace( &request, &trace );
    if ( memcmp( &expected, &request, sizeof( request ) ) ) {
        EntityError( error, size, "actor floor query was mutated" ); return 0;
    }'''),
 ('''int G_Cod1ActorPlaceAndLink( const cod1ActorLease_t *input,
    char *error, size_t size ) {''',
  '''static int ActorPlaceAndLinkSelected( const cod1ActorLease_t *input,
    char *error, size_t size, const cod1ActorFloorPlacement_t *prepared ) {'''),
 ("    status = G_Cod1ActorProbeFloor( &lease.entity, &placement, error, size );",
  '''    if ( prepared ) {
        placement = *prepared;
        status = ActorRefEqual( &placement.entity, &lease.entity ) &&
            VectorCompare( placement.placedOrigin, g_entities[lease.entity.slot].r.currentOrigin );
        if ( !status ) EntityError( error, size, "dynamic Actor lost its pre-reservation pose" );
    } else status = G_Cod1ActorProbeFloor( &lease.entity, &placement, error, size );'''),
 ('''"checked actor link failed or unpublished state changed; owned pose restored" );
    return 0;
}''',
  '''"checked actor link failed or unpublished state changed; owned pose restored" );
    return 0;
}
int G_Cod1ActorPlaceAndLink( const cod1ActorLease_t *input, char *error, size_t size ) {
    return ActorPlaceAndLinkSelected( input, error, size, NULL );
}'''))
edit(h+'g_cod1_actor_inherited_entry.inc',
 ("void *link_user) {",
  '''void *link_user,
    const cod1ActorFloorPlacement_t *floor,cod1ActorBirthRefusal_t *refusal) {'''),
 ("if(!G_Cod1ActorReserve(&request->destination,&lease,error,size))return 0;",
  "if(!ActorReserveSelected(&request->destination,&lease,0,error,size,refusal))return 0;"),
 ("if(!G_Cod1ActorPlaceAndLink(&lease,error,size))return 0;",
  "if(!ActorPlaceAndLinkSelected(&lease,error,size,floor))return 0;"),
 ("size,NULL,NULL,NULL,NULL);",
  "size,NULL,NULL,NULL,NULL,NULL,NULL);"))
edit(v+'gsc_fixture.h',
 ("int gsc_actor_spawn_call_current(const GscRuntime *,const GscActorSpawnRequest *,int);",
  '''int gsc_actor_spawn_call_current(const GscRuntime *,const GscActorSpawnRequest *,int);
/* Read-only. The entry privilege has been consumed and no owner was issued. */
int gsc_actor_spawn_unissued_current(const GscRuntime *,const GscActorSpawnRequest *,int,int);'''))
edit(v+'gsc_session.h',
 ("int gsc_session_spawn_call_current(const GscSession *,uint64_t,const GscActorSpawnRequest *,int);",
  '''int gsc_session_spawn_call_current(const GscSession *,uint64_t,const GscActorSpawnRequest *,int);
int gsc_session_spawn_unissued_current(const GscSession *,uint64_t,const GscEntityRef *,int,int);'''))
edit(v+'gsc_vm_actor_spawn.inc',
 ("uint64_t gsc_actor_spawn_commit_program(",
  '''/* No re-authorization. Distinguish the actual host.prepare window from
 * its unwind after the single-use grant and before any certificate. */
int gsc_actor_spawn_unissued_current(const GscRuntime*r,const GscActorSpawnRequest*q,int logical,int preparing){
    return r&&q&&(preparing==0||preparing==1)&&r->started&&r->advancing&&r->execution_budget&&
        r->now_ms==logical&&r->executing_task&&!r->executing_task->context_retired&&
        r->executing_task->status!=TASK_DEAD&&gsc_actor_spawn_prepare_program(r,q)&&
        r->actor_spawn_preparing_used&&!r->actor_spawn_init_used&&
        !r->actor_spawn_issued.serial&&!r->actor_spawn_issued.current&&
        r->entity_sequence_busy==preparing&&r->entity_prepare_busy==preparing&&
        !r->entity_certificate_busy&&!r->entity_inheritance_busy&&!r->entity_field_busy&&
        !r->entity_method_busy&&state_ref_equal(&q->spawner,&r->actor_spawn_preparing_source);
}
uint64_t gsc_actor_spawn_commit_program('''))
edit(v+'gsc_session_spawn_entry.inc',
 ("/* Delivery/cancellation scope",
  '''int gsc_session_spawn_unissued_current(const GscSession*s,uint64_t id,const GscEntityRef*source,int host,int preparing){
    const GscActorSpawnRequest*q;
    if(!s||!source||!gsc_session_spawn_entry_storage_separate(s,source,sizeof(*source))||
       !(q=s->actor_spawn_prepare_request)||!gsc_session_spawn_prepare_program(s,id,q)||
       q->spawner.epoch!=source->epoch||q->spawner.slot!=source->slot||
       q->spawner.generation!=source->generation)return 0;
    return gsc_session_running_at(s,id,s->view.logical_ms,host)&&s->view.last_host_ms==host&&
        (!s->root_map_enabled||s->root_map.receipt==source->epoch)&&
        gsc_actor_spawn_unissued_current(s->runtime,q,s->view.logical_ms,preparing);
}

/* Delivery/cancellation scope'''))
edit(h+'g_cod1_actor_projected_entry.inc',
 ("    int seedInitial;",
  '''    int seedInitial;
    GscSession *session;
    uint64_t session_id;'''),
 ("static int ActorProjectedPrepare(void *user,",
  '''extern vmCvar_t g_cod1SpawnAI;
/* Native4C1E0 on a projected dynamic allocation, after the two copies and
 * the wrapper override. Floor has a trap boundary while there is no Actor.
 * Only the same raw incarnation and caller can continue into reservation. */
static int ActorProjectedFloor(ActorProjectedEntryContext *c,const GscEntityFieldInheritance *q,
    cod1ActorFloorPlacement_t *floor,char *error,size_t size) {
    cod1EntityNativeStaticSnapshot_t current;
    uint64_t intake=G_Cod1SpawnerIntakeIdentity(&q->source);
    int now=level.time,prior=level.previousTime,frame=level.framenum;
    if(!intake||g_cod1SpawnAI.handle<0||
       !gsc_session_spawn_unissued_current(c->session,c->session_id,&q->source,now,1))goto changed;
    if(!g_cod1SpawnAI.integer) {
        c->result.refusal=COD1_ACTOR_BIRTH_DISABLED;
        EntityError(error,size,"dynamic Actor disabled by g_spawnai");return 0;
    }
    if(!G_Cod1ActorProbeFloor(&q->destination,floor,error,size))return 0;
    if(level.time!=now||level.previousTime!=prior||level.framenum!=frame||
       !ActorProjectedCopyGuard(c,q)||G_Cod1SpawnerIntakeIdentity(&q->source)!=intake||
       !gsc_session_spawn_unissued_current(c->session,c->session_id,&q->source,now,1)||
       !G_Cod1EntityCaptureNativeStaticSource(&q->source,&current,error,size)||
       memcmp(&current,&c->result.copiedStatic,sizeof(current))||
       !G_Cod1EntityCaptureNativeStaticSource(&q->destination,&current,error,size)||
       memcmp(&current,&NativeStaticFind(&q->destination)->stored,sizeof(current)))goto changed;
    G_SetOrigin(&g_entities[q->destination.slot],floor->placedOrigin);
    return 1;
changed:
    EntityError(error,size,"dynamic Actor requires current constructor, projection, map and caller");return 0;
}
static int ActorProjectedPrepare(void *user,'''),
 ("    gentity_t *e;uint32_t flags;",
  "    gentity_t *e;uint32_t flags;cod1ActorFloorPlacement_t floor;"),
 ("    record->stored.modelByte=0;",
  '''    record->stored.modelByte=0;
    if(context->session&&!ActorProjectedFloor(context,request,&floor,error,size))return 0;'''),
 ("context->seedInitial?ActorProjectedAfterLink:NULL,context);",
  '''context->seedInitial?ActorProjectedAfterLink:NULL,context,
        context->session?&floor:NULL,context->session?&context->result.refusal:NULL);'''),
 ("context.seedInitial=session!=NULL;",
  '''context.seedInitial=session!=NULL;
    context.session=session;context.session_id=session_id;'''))
edit(h+'g_cod1_actor_spawn_factory.inc',
 (" ActorOverlap(p,n,&g_cod1AIDisableSpawn,",
  ''' ActorOverlap(p,n,&g_cod1SpawnAI,sizeof(g_cod1SpawnAI))||
 ActorOverlap(p,n,&g_cod1AIDisableSpawn,'''),
 ("int G_Cod1ActorFactoryPrepareSession(",
  '''/* A normal native NULL is proven by a typed decision in this invocation,
 * no lease or entry, and actual retirement of this exact raw allocation.
 * A replacement in the same slot, even one already freed again, fails. */
static int ActorFactoryReleased(const C1ActorFactory*f,const cod1ActorSpawnPrefixResult_t*b,
 const cod1SpawnerSnapshot_t*before,int count,int now,int previous,int frame){
 const GscEntityRef*ref=&b->allocation;cod1SpawnerSnapshot_t after;GscStringCastValue value;
 if(!b->allocated||!b->retired||b->cleanupPending||!b->prefix.staticProjected||
    !b->prefix.overrideApplied||b->prefix.inherited.stage!=COD1_ACTOR_ENTRY_FIELDS||
    b->prefix.inherited.lease.serial||b->prefix.inherited.leaseRetained||
    (b->prefix.refusal!=COD1_ACTOR_BIRTH_DISABLED&&b->prefix.refusal!=COD1_ACTOR_BIRTH_NO_ACTOR&&
     b->prefix.refusal!=COD1_ACTOR_BIRTH_NO_SENTIENT))return 0;
 if(f!=&cod1ActorFactory||f->phase!=1||!f->busy||f->cancelled||!f->operation||
    f->operation!=cod1ActorFactorySerial||f->lease.serial||!ActorMapAvailable()||!cod1EntityReady||
    level.spawning||level.restarted||level.time!=now||level.previousTime!=previous||level.framenum!=frame||
    ref->epoch!=cod1EntityEpoch||!ref->generation||ref->slot<MAX_CLIENTS||ref->slot>=ENTITYNUM_MAX_NORMAL||
    ref->slot>=(uint32_t)level.num_entities||cod1EntityGeneration[ref->slot]!=ref->generation||
    cod1EntityRetired[ref->slot]||cod1ScriptReservation[ref->slot]||cod1ActorByEntity[ref->slot]||
    cod1SentientByEntity[ref->slot]||g_entities[ref->slot].inuse||g_entities[ref->slot].freetime!=now)return 0;
 return gsc_session_spawn_prepare_program(f->session,f->id,&f->request)==f->program&&
    gsc_session_spawn_unissued_current(f->session,f->id,&f->request.spawner,now,0)&&
    G_Cod1SpawnerIntakeIdentity(&f->request.spawner)==f->intake&&
    G_Cod1SpawnerRead(&f->request.spawner,&after,NULL,0)&&!memcmp(before,&after,sizeof(after))&&
    G_Cod1SpawnerCountRead(&f->request.spawner,&value,NULL,0)&&value.type==5&&value.integer==count;
}
int G_Cod1ActorFactoryPrepareSession('''),
 ("int ok=0,now;",
  "int ok=0,now,previous,frame;"),
 (" if(!ActorFactoryPrepareCurrent(f)||!G_Cod1ActorAllocateAitypePrefixSession(s,id,&request,&born,error,cap))goto failed;",
  ''' if(!ActorFactoryPrepareCurrent(f))goto failed;
 now=level.time;previous=level.previousTime;frame=level.framenum;
 if(!G_Cod1ActorAllocateAitypePrefixSession(s,id,&request,&born,error,cap)){
    if(ActorFactoryReleased(f,&born,&source,count.integer,now,previous,frame)){
        if(error&&cap)error[0]=0;
        memset(f,0,sizeof(*f));return 1;
    }
    goto failed;
 }'''),
 (" if(born.allocated&&G_Cod1EntitySameAllocation(&born.allocation))G_FreeEntity",
  " if(born.allocated&&!born.cleanupPending&&G_Cod1EntitySameAllocation(&born.allocation))G_FreeEntity"))
revision_headers=json.loads(prior(520,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==11,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
