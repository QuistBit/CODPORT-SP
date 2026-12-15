/* A real Game component. Engine replies and small GSC programs are supplied.
 * Read state at trap boundaries. No success certificate is produced here. */
#define G_Cod1DirectFogVisibility TestFog
#include "g_cod1_entity_host.c"
#include <assert.h>
#include <stdio.h>
#include <stdarg.h>
#include "sample.h"
/* The port reserves 128 client indices. Leave 31 disjoint non-client
 * filler slots in addition to the genuine placed actor and the spawner. */
enum { BORN_SLOT=176 };
void setup_player(void);
void setup_spawner(int);
int stamp(void);
void retire_stamp(void);
void dllEntry(int (QDECL *)(int,...));
static const Sample *p;
static GscSession *session;
static uint64_t sid;
static GscEntityRef placed,source,destination;
static const GscActorSpawnRequest *borrowed;
static int grow,trace_count,links,freed,cleaned,finishes,unissued,host_rc,triggered,certified;
static int before,after,clock0,clock1,actor,scans,views;
static float floor_z,free_z;
static int type,model,flags;
static uint64_t serial;
static int current(uint64_t n){return n&&n==cod1EntityEpoch&&cod1EntityReady;}
int validate(const GscEntityRef*r){return r&&G_Cod1EntitySameAllocation(r);}
qboolean TestFog(cod1DirectFogVisibility_t*out){
    memset(out,0,sizeof(*out));out->squared=1.0e8f;return qtrue;
}
static void replacement(void){
    gentity_t*e=g_entities+BORN_SLOT;
    assert(G_Cod1EntitySameAllocation(&destination)&&G_Cod1EntityFree(&destination));
    memset(e,0,sizeof(*e));e->s.number=BORN_SLOT;e->inuse=qtrue;
    G_Cod1EntityBorn(e);
    assert(!G_Cod1EntitySameAllocation(&destination));
    e->health=19;e->classname="replacement";e->count=75;
}
static int trace_reply(cod1SpatialTraceQuery_t*q,trace_t*r){
    assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
    assert(q->contentsMask==COD1_SPATIAL_FLOOR_MASK);
    assert(q->passEntity[0]==ENTITYNUM_NONE&&q->passEntity[1]==ENTITYNUM_NONE);
    assert(q->mins[0]==-15&&q->mins[1]==-15&&!q->mins[2]);
    assert(q->maxs[0]==15&&q->maxs[1]==15&&q->maxs[2]==30);
    memset(r,0,sizeof(*r));r->fraction=.5f;r->entityNum=ENTITYNUM_WORLD;
    if(!grow){VectorCopy(q->start,r->endpos);return COD1_SPATIAL_OK;}
    assert(!trace_count&&q->start[0]==103&&q->start[1]==62&&q->start[2]==13&&q->end[2]==-116);++trace_count;
    assert(gsc_session_spawn_unissued_current(session,sid,&source,5000,1));
    assert(!gsc_session_spawn_unissued_current(session,sid,&source,5000,0));
    assert(!gsc_session_spawn_entry_program(session,sid,&source));
    assert(!cod1ActorByEntity[BORN_SLOT]&&!cod1SentientByEntity[BORN_SLOT]);
    assert(before==cod1ActorCounter&&serial==cod1ActorSerial);
    gentity_t*e=g_entities+BORN_SLOT;
    cod1EntityNativeStaticRecord_t*record=NativeStaticFind(&destination);
    assert(record&&record->projected&&!record->stored.modelByte&&record->sourceCertified);
    assert(!strcmp(e->classname,"actor_probe")&&e->count==3);
    assert(p->argc?(e->targetname&&!strcmp(e->targetname,"fresh")):!e->targetname);
    assert(e->spawnflags==(8*p->bit8+2*p->evict)&&!(e->spawnflags&1));
    VectorSet(r->endpos,103,62,7);r->startsolid=p->solid;
    ++triggered;
    switch(p->kind){
        case REPLACE_RAW:replacement();break;
        case MUTATE_TRACE:q->start[2]++;break;
        case TRACE_FAIL:return COD1_SPATIAL_OK+1;
        case MOVE_RAW:e->r.currentOrigin[2]+=1;break;
        case CHANGE_CLOCK:level.framenum++;break;
        case ALTER_SOURCE:g_entities[144].count++;break;
        case ALTER_DEST:e->spawnflags|=2;break;
        case RETIRE_SOURCE:cod1EntityGeneration[144]++;break;
        case TRACE_NAN:r->endpos[2]=NAN;break;
        case TRACE_SOLID:r->startsolid=2;break;
        case TRACE_STATUS:r->fraction=2;break;
        case ALTER_CALL:((GscActorSpawnRequest*)borrowed)->arg_count=9;break;
        case SECOND_CALL:{
            GscActorSpawnTicket t;int created=-1;
            assert(!G_Cod1ActorFactoryPrepareSession(session,sid,borrowed,&t,&created,NULL,0));
            assert(!t.operation&&!created&&cod1ActorFactory.busy);q->maxs[0]=-1;break;
        }
        default:--triggered;
    }
    return COD1_SPATIAL_OK;
}
static int checked_link(const cod1SpatialActorLink_t*k){
    gentity_t*e=g_entities+k->key.slot;
    assert(ActorInheritedCertificate(k->key.slot==143?&placed:&destination,k->key.lease));
    if(k->key.slot==BORN_SLOT){
        assert(trace_count==1&&!links&&cod1ActorByEntity[BORN_SLOT]&&cod1SentientByEntity[BORN_SLOT]);++links;
        assert(e->health==100&&NativeStaticFind(&destination)->stored.maxhealth==100);
        assert(e->r.currentOrigin[0]==103&&e->r.currentOrigin[1]==62);
        floor_z=e->r.currentOrigin[2];
        assert(floor_z==(p->solid?13:7));
        assert(k->key.epoch==destination.epoch&&k->key.generation==destination.generation);
        actor=cod1ActorByEntity[BORN_SLOT]-1;
        assert(cod1Actors[actor].critical.stack[0]==4&&cod1Actors[actor].activation==5000);
        if(p->kind==LINK_FAIL){triggered++;return COD1_SPATIAL_OK+1;}
    }else assert(k->key.slot==143);
    e->r.linked=qtrue;return COD1_SPATIAL_OK;
}
static void unlink_entity(gentity_t*e){
    assert(e==g_entities+BORN_SLOT&&G_Cod1EntitySameAllocation(&destination));
    ++freed;free_z=e->r.currentOrigin[2];e->r.linked=qfalse;
    cod1EntityNativeStaticRecord_t*n=NativeStaticFind(&destination);
    assert(n&&n->projected);model=n->stored.modelByte;flags=e->spawnflags;
    if(freed==1){
        switch(p->kind){
        case REPLACE_FREE:triggered++;replacement();break;
        case RETAIN_FREE:triggered++;e->neverFree=qtrue;break;
        case CANCEL_FREE:triggered++;ActorFactoryReset();break;
        case STAMP_FREE:triggered++;retire_stamp();break;
        }
    }
}
static int QDECL engine(int op,...){
    va_list ap;va_start(ap,op);int rc=0;
    switch(op){
    case G_CVAR_VARIABLE_INTEGER_VALUE:assert(!strcmp(va_arg(ap,const char*),"savegame_loading"));break;
    case G_MILLISECONDS:rc=125;break;
    case G_LOCATE_GAME_DATA:
        assert(!grow&&va_arg(ap,gentity_t*)==g_entities&&va_arg(ap,int)==(BORN_SLOT+1));++grow;
        assert(G_Cod1EntityCapture(g_entities+BORN_SLOT,&destination));
        assert(destination.generation==1&&!cod1ActorByEntity[BORN_SLOT]);break;
    case G_COD1_SPATIAL_CAPSULE_TRACE:{
        cod1SpatialTraceQuery_t*q=va_arg(ap,cod1SpatialTraceQuery_t*);
        rc=trace_reply(q,va_arg(ap,trace_t*));break;}
    case G_COD1_SPATIAL_ACTOR_LINK:rc=checked_link(va_arg(ap,const cod1SpatialActorLink_t*));break;
    case G_COD1_SPATIAL_ACTOR_UNLINK:{
        const cod1SpatialActorUnlink_t*r=va_arg(ap,const cod1SpatialActorUnlink_t*);
        if(r->key.slot==BORN_SLOT)++cleaned;
        g_entities[r->key.slot].r.linked=qfalse;rc=COD1_SPATIAL_OK;break;}
    case G_COD1_SPATIAL_AREA:{
        ++scans;va_arg(ap,const cod1SpatialAreaQuery_t*);va_arg(ap,int*);va_arg(ap,int);
        *va_arg(ap,int*)=0;rc=COD1_SPATIAL_OK;break;}
    case G_COD1_SPATIAL_BOX_SIGHT:{
        ++views;va_arg(ap,const cod1SpatialTraceQuery_t*);
        *va_arg(ap,int*)=1;rc=COD1_SPATIAL_OK;break;}
    case G_UNLINKENTITY:unlink_entity(va_arg(ap,gentity_t*));break;
    case G_PRINT:case G_ERROR:fprintf(stderr,"GAME %s\n",va_arg(ap,const char*));abort();
    default:fprintf(stderr,"unexpected engine call %d\n",op);abort();
    }
    va_end(ap);return rc;
}
static int boot(void*u,const GscActorBootstrapServices*services,char*e,size_t cap){
    cod1AitypeResourceSelection_t selection={0};
    cod1ActorEntityHookPhaseRequest_t q={0};
    cod1ActorEntityHookPhaseResult_t result;
    cod1ActorPlacedAitypeEntryRequest_t req={0};
    cod1ActorPlacedEntryResult_t run;
    selection.count=1;strcpy(selection.names[0],"probe");
    if(!G_Cod1ActorSelectAitypeResourcesViaServices(services,&selection,e,cap))return 0;
    q.count=2;q.entities[0]=placed;q.entities[1]=source;
    if(!G_Cod1ActorRunEntityHookPhaseViaServices(services,&q,&result,e,cap))return 0;
    assert(result.allReturned&&result.phaseInvoked&&result.hookCount==2);
    req.entity=placed;
    if(!G_Cod1ActorRunPlacedAitypeEntryStageViaServices(services,&req,&run,e,cap))return 0;
    assert(ActorLeaseValid(&run.lease)&&run.stage==COD1_ACTOR_ENTRY_ENTERED);
    return 1;
}
void bind_actors(GscSessionActorBootstrapHost*a){
    memset(a,0,sizeof(*a));a->module_count=1;strcpy(a->module_roots[0],"aitype/probe");
    a->placed_count=1;a->placed[0]=placed;
    a->map_certificate.receipt=cod1EntityEpoch;a->map_certificate.current=current;
    a->access=*G_Cod1ActorConstructorAccessHost();a->fields=*G_Cod1ActorTrainingFieldHost();
    a->methods=*G_Cod1ActorConstructorMethodHost();a->spawner_team=*G_Cod1SpawnerTeamMethodHost();
    a->attachments=*G_Cod1ActorAttachmentQueryHost();a->run=boot;
}
uint64_t setup(const Sample*t){
    dllEntry(engine);p=t;type=p->kind;
    grow=trace_count=links=freed=finishes=cleaned=unissued=triggered=certified=scans=views=0;
    model=flags=actor=host_rc=-1;floor_z=free_z=0;clock0=clock1=0;
    ActorPoolReset();NativeStaticMapReset();
    memset(g_entities,0,sizeof(g_entities));memset(&level,0,sizeof(level));
    memset(cod1EntityGeneration,0,sizeof(cod1EntityGeneration));
    ++cod1EntityEpoch;cod1EntityActive=cod1EntityReady=1;
    level.maxclients=1;level.clients=g_clients;level.gentities=g_entities;level.num_entities=BORN_SLOT;
    g_gametype.integer=GT_SINGLE_PLAYER;level.framenum=100;level.time=5000;level.previousTime=4950;
    g_cod1AIDisableSpawn.integer=0;g_cod1SpawnAI.integer=!(type==DISABLED||type==UNREGISTERED);
    g_cod1SpawnAI.handle=type==UNREGISTERED?-1:9;
    G_Cod1RngOwnerBegin(0);assert(G_Cod1RngOwnerReady());
    for(int i=MAX_CLIENTS;i<BORN_SLOT;i++){
        g_entities[i].inuse=1;g_entities[i].s.number=i;cod1EntityGeneration[i]=3;
    }
    gentity_t*sp=g_entities+144;
    sp->spawnflags=1+8*p->bit8+2*p->evict;sp->classname="actor_probe";sp->count=3;sp->targetname="other";
    VectorSet(sp->s.origin,103,62,12);VectorSet(sp->s.angles,0,45,0);
    setup_spawner(0);
    assert(G_Cod1EntityCapture(sp,&source)&&G_Cod1SpawnerIntakeIdentity(&source));
    cod1EntityNativeStaticSnapshot_t snap;
    assert(G_Cod1EntityCaptureNativeStaticSource(&source,&snap,NULL,0));
    cod1BspFieldDeclarationHost_t declarations={0};
    declarations.receipt=cod1EntityEpoch;declarations.current=current;
    assert(G_Cod1EntitySelectBspFieldDeclarations(&declarations,NULL,0));
    g_entities[143].classname="actor_probe";level.spawning=qtrue;
    assert(G_Cod1PlacedActorIntake(g_entities+143,NULL,0));
    level.spawning=qfalse;assert(G_Cod1EntityCapture(g_entities+143,&placed));
    setup_player();g_entities[0].classname="player";g_clients[0].ps.viewheight=60;
    VectorSet(g_entities[0].r.currentOrigin,-128,0,32);
    return cod1EntityEpoch;
}
static void fill(void){
    int full=type==FULL_A||type==FORCED_FULL||(type>=REPLACE_FREE&&type<=STAMP_FREE&&type!=UNREGISTERED);
    if(!full&&type!=FULL_S)return;
    cod1ActorLease_t lease;GscEntityRef ref;
    for(int i=0;i<(full?31:30);i++){
        assert(G_Cod1EntityCapture(g_entities+145+i,&ref));
        assert(G_Cod1ActorReserve(&ref,&lease,NULL,0));
    }
    if(full){assert(ActorPickActor()<0);return;}
    /* Synthetic full Sentient cohort with an Actor slot still available.
     * Reserve player slots through the public component, never forge Actor slots. */
    int count=0;
    for(int i=0;i<COD1_SENTIENT_CAPACITY;i++)count+=cod1Sentients[i].activation<0;
    level.maxclients=count+1;
    for(int i=1;i<=count;i++){
        gentity_t*e=g_entities+i;
        e->client=g_clients+i;e->inuse=qtrue;e->s.number=i;cod1EntityGeneration[i]=1;
        e->client->pers.connected=CON_CONNECTED;
        assert(G_Cod1EntityCapture(e,&ref));
        assert(G_Cod1PlayerSentientReserve(&ref,&lease,NULL,0));
    }
    assert(ActorPickSentient()<0&&ActorPickActor()>=0);
}
int invoke(GscSession*s,uint64_t id,const GscActorSpawnRequest*q,GscActorSpawnTicket*t,int*created,char*e,size_t size){
    session=s;sid=id;borrowed=q;
    assert(gsc_session_spawn_call_current(s,id,q,5000));
    assert(!gsc_session_spawn_unissued_current(s,id,&source,5000,0));
    assert(!gsc_session_spawn_unissued_current(s,id,&source,5000,1));
    cod1ActorSpawnScript_t script;
    certified=G_Cod1ActorResolveSpawnAitypeSession(s,id,&source,&script,e,size);
    assert(certified&&script.resourceReceipt&&!strcmp(script.module,"aitype/probe")&&!strcmp(script.function,"main"));
    fill();before=cod1ActorCounter;serial=cod1ActorSerial;clock0=stamp();
    host_rc=G_Cod1ActorFactoryPrepareSession(s,id,q,t,created,e,size);
    after=cod1ActorCounter;clock1=stamp();
    unissued=gsc_session_spawn_unissued_current(s,id,&source,5000,0);
    assert(!gsc_session_spawn_unissued_current(s,id+1,&source,5000,0));
    assert(!gsc_session_spawn_unissued_current(s,id,&placed,5000,0));
    assert(!gsc_session_spawn_unissued_current(s,id,&source,5001,0));
    assert(!gsc_session_spawn_unissued_current(s,id,&source,5000,1));
    assert(!*created);
    if(type==RETAIN_FREE){
        assert(!host_rc&&t->operation&&freed==1&&G_Cod1EntitySameAllocation(&destination));
        g_entities[BORN_SLOT].neverFree=qfalse;
    }else assert(!t->operation);
    return host_rc;
}
int finish_ticket(GscSession*s,uint64_t id,const GscActorSpawnTicket*t,int pub,char*e,size_t cap){
    if(type!=RETAIN_FREE||finishes||pub||freed!=1){
        fprintf(stderr,"finish kind=%d finishes=%d pub=%d freed=%d phase=%d ticket=%llu\n",type,finishes,pub,freed,cod1ActorFactory.phase,(unsigned long long)t->operation);
        abort();
    }
    ++finishes;
    return G_Cod1ActorFactoryFinishSession(s,id,t,pub,e,cap);
}
void ledger(void){
    printf("cert=%d op=%d scan=%d views=%d grow=%d trace=%d links=%d z=%g free=%d fz=%g flags=%d model=%d cleanup=%d finish=%d raw=%d host=%d actor=%d delta=%d count=%d prev=%d stamp=%d hit=%d",
        certified,cod1ActorFactory.phase,scans,views,grow,trace_count,links,floor_z,freed,free_z,flags,model,cleaned,
        finishes,unissued,host_rc,actor,after-before,g_entities[144].count,clock0,clock1,triggered);
}
void verify(void){
    assert(!cod1ActorFactory.busy&&!cod1ActorFactory.phase&&grow==1&&level.num_entities==(BORN_SLOT+1));
    assert(!gsc_session_spawn_unissued_current(session,sid,&source,5000,0));
    assert(!gsc_session_spawn_unissued_current(session,sid,&source,5000,1));
    assert(certified&&clock0==0&&clock1==(type==STAMP_FREE?5000:0));
    assert(g_entities[144].count==(type==ALTER_SOURCE?4:3));
    assert(scans==!p->forced&&(p->forced?!views:views>0));
    assert(freed==(type==REPLACE_RAW?0:type==RETAIN_FREE?2:1));
    assert(finishes==(type==RETAIN_FREE));
    assert(trace_count==(type!=DISABLED&&type!=UNREGISTERED));
    assert(links==(type==NORMAL||type==LINK_FAIL));
    /* Free uses the ordinary G_UNLINKENTITY syscall, once. The additional
     * keyed cancel syscall belongs to explicit link rollback. */
    assert(!cleaned);
    assert(host_rc==(type==DISABLED||type==FULL_A||type==FULL_S));
    if(host_rc){
        assert(unissued&&!model&&flags==8*p->bit8+2*p->evict);
        assert(free_z==(type==DISABLED?12:p->solid?13:7));
    }
    if(type==FULL_S)assert(after==before-1&&cod1Actors[31].activation==after);
    else if(type==NORMAL||type==LINK_FAIL)assert(after==before-1);
    else assert(after==before);
    assert(triggered==(type>FORCED_FULL&&type!=UNREGISTERED));
    if(type==REPLACE_FREE||type==REPLACE_RAW){
        assert(g_entities[BORN_SLOT].inuse&&!strcmp(g_entities[BORN_SLOT].classname,"replacement"));
        assert(g_entities[BORN_SLOT].health==19&&g_entities[BORN_SLOT].count==75);
    }else assert(!g_entities[BORN_SLOT].inuse&&g_entities[BORN_SLOT].freetime==5000);
    assert(!cod1ActorByEntity[BORN_SLOT]&&!cod1SentientByEntity[BORN_SLOT]);
}
