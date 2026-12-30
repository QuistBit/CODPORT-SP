/* Common Actor factory for both original wrappers. Full hostile AI/deferred INIT/follow search
 * remain unsupported; no public caller can assert native-tail completion. */
#include "../g_cod1_spawner.h"
#include "g_cod1_actor_point_blocked.h"
extern vmCvar_t g_cod1AIDisableSpawn,g_developer;
typedef struct {
 int phase,busy,cancelled;GscSession*session;uint64_t id,program,intake,operation;
 GscActorSpawnRequest request;cod1ActorLease_t lease;GscEntityRef allocation;
} C1ActorFactory;
static C1ActorFactory cod1ActorFactory;
static uint64_t cod1ActorFactorySerial;
/* Count and lastSpawnTime still belong to this source until Finish
 * releases its ticket, including the interval after the INIT return. */
static int ActorFactoryBorrowsSpawner(const GscEntityRef *source){
    const C1ActorFactory *f=&cod1ActorFactory;
    return (f->busy||f->phase)&&ActorRefEqual(source,&f->request.spawner);
}
static int ActorFactoryPrivate(const void*p,size_t n){return
 ActorOverlap(p,n,&cod1ActorFactory,sizeof(cod1ActorFactory))||
 ActorOverlap(p,n,&cod1ActorFactorySerial,sizeof(cod1ActorFactorySerial))||
 ActorOverlap(p,n,&g_cod1SpawnAI,sizeof(g_cod1SpawnAI))||
 ActorOverlap(p,n,&g_cod1AIDisableSpawn,sizeof(g_cod1AIDisableSpawn))||
 ActorOverlap(p,n,&g_developer,sizeof(g_developer));}
static void ActorFactoryReset(void){
 if(cod1ActorFactory.busy)cod1ActorFactory.cancelled=1;
 else memset(&cod1ActorFactory,0,sizeof(cod1ActorFactory));
 /* Serial is process-monotonic; map reset cannot revive a consumed ticket. */
}
static int ActorFactoryPrepareCurrent(C1ActorFactory*f){return f==&cod1ActorFactory&&
 f->busy&&f->phase==1&&!f->cancelled&&ActorMapAvailable()&&cod1EntityReady&&
 !level.spawning&&!level.restarted&&level.time>=0&&
 G_Cod1SpawnerIntakeIdentity(&f->request.spawner)==f->intake&&
 gsc_session_spawn_prepare_program(f->session,f->id,&f->request)==f->program&&
 (f->lease.serial?
  gsc_session_spawn_issued_owner_program(f->session,f->id,&f->request.spawner,&f->lease.entity,f->lease.serial):
  gsc_session_spawn_entry_program(f->session,f->id,&f->request.spawner))==f->program;}
static int ActorFactoryTargetCurrent(GscSession*s,uint64_t id,const GscEntityRef*source,const cod1ActorLease_t*l){
 const C1ActorFactory*f=&cod1ActorFactory;
 /* An independently issued Session entry remains valid in the absence of
  * a GAME wrapper. If this factory owns one, require that exact operation. */
 if(!f->phase&&!f->busy)return 1;
 return f->session==s&&f->id==id&&f->operation&&f->operation==cod1ActorFactorySerial&&
    ActorRefEqual(source,&f->request.spawner)&&ActorRefEqual(&f->allocation,&l->entity)&&
    f->lease.serial==l->serial&&ActorFactoryPrepareCurrent(&cod1ActorFactory);
}
static void ActorFactoryTicket(const C1ActorFactory*f,GscActorSpawnTicket*t){
 memset(t,0,sizeof(*t));t->operation=f->operation;t->spawner=f->request.spawner;t->actor=f->allocation;
}
/* 31A40/31B30 use the optional string getter only after the wrapper's
 * signed timestamp check. The arguments belong to the VM's current call. */
static int ActorFactoryTarget(const GscActorSpawnRequest*q,cod1NativeStaticText_t*target,char*error,size_t cap){
    cod1ActorModelValue_t value={0};
    cod1ActorModelString_t text;
    if(q->arg_count!=1)return 1;
    switch(q->single_kind) {
    case GSC_ACTOR_SPAWN_STRING:
        if(!memchr(q->single_string,0,sizeof(q->single_string)))return 0;
        strcpy(target->text,q->single_string);target->present=1;return 1;
    case GSC_ACTOR_SPAWN_NUMBER:
        if(q->scalar.integer) {
            double n=q->scalar.exact?(double)q->scalar.integer_value:(double)q->scalar.number;
            if(!isfinite(n)||n<INT32_MIN||n>INT32_MAX||n!=trunc(n))return 0;
            value.type=5;value.integer=(int32_t)n;
        }else {value.type=4;value.number=q->scalar.number;}
        break;
    case GSC_ACTOR_SPAWN_VECTOR:
        value.type=3;memcpy(value.vector,q->single_vector,sizeof(value.vector));break;
    default:
        EntityError(error,cap,"spawn optional value cannot be converted to string");return 0;
    }
    if(G_Cod1ActorConvertModelValue(&value,&text,error,cap)!=1)return 0;
    strcpy(target->text,text.string);target->present=1;return 1;
}

typedef struct {
    C1ActorFactory *owner;
    const GscActorSpawnRequest *input;
    const cod1SpawnerSnapshot_t *source;
    int count,now,previous,frame,initializing;
    GscEntityRef viewer;
    vec3_t eye;
} ActorSpawnQuery;

/* The original spawner remains unlinked. Losing its allocation, the exact
 * call, its position, a view sample or the GAME frame invalidates the query. */
static int ActorSpawnQueryCurrent(const ActorSpawnQuery *q) {
    C1ActorFactory *f=q->owner;
    const GscEntityRef *ref=&f->request.spawner;
    vec3_t eye;
    if(level.time!=q->now||level.previousTime!=q->previous||level.framenum!=q->frame||
       !ActorFactoryPrepareCurrent(f)||!gsc_session_spawn_call_current(f->session,f->id,q->input,q->now)||
       q->initializing!=gsc_session_model_starting(f->session,f->id,q->now)||
       g_entities[ref->slot].count!=q->count||
       memcmp(g_entities[ref->slot].r.currentOrigin,q->source->origin,sizeof(vec3_t)))return 0;
    return !q->viewer.epoch||(ActorPlayerEye(&q->viewer,eye)&&!memcmp(eye,q->eye,sizeof(eye)));
}

/* 13F00 uses the spatial service's area order. The native signed check
 * pm_type < 4 includes normal, linked and both special movement modes.
 * In this host PM_DEAD is 3. Do not compare the two enum layouts as numbers. */
static int ActorSpawnArea(ActorSpawnQuery*q) {
    cod1SpatialAreaQuery_t area={0},sent;
    int slots[MAX_GENTITIES],i,count=-1;
    area.version=COD1_SPATIAL_VERSION;area.bytes=sizeof(area);
    area.contentsMask=UINT32_C(0x0200c000);
    for(i=0;i<3;i++) {
        const double x=q->source->origin[i];
        area.mins[i]=C1TeleportFloat(x+(i==2?0:-15));
        area.maxs[i]=C1TeleportFloat(x+(i==2?72:15));
    }
    sent=area;
    if(trap_Cod1SpatialArea(&sent,slots,MAX_GENTITIES,&count)!=COD1_SPATIAL_OK||
       count<0||count>MAX_GENTITIES||memcmp(&sent,&area,sizeof(area))||!ActorSpawnQueryCurrent(q))return -1;
    for(i=0;i<count;i++) {
        int n=slots[i];
        const gentity_t*e;
        GscEntityRef ref;
        if(n<0||n>=ENTITYNUM_WORLD||n>=level.num_entities)return -1;
        e=g_entities+n;
        if(!e->r.linked||!G_Cod1EntityCapture(e,&ref))return -1;
        if(e->client) {
            if(e!=G_Cod1CompletedLocalPlayer())return -1;
            switch(e->client->ps.pm_type) {
            case PM_NORMAL:case PM_NOCLIP:return 0;
            case PM_DEAD:break;
            default:return -1;
            }
        }
        if(cod1ActorByEntity[n]) {
            unsigned index=cod1ActorByEntity[n]-1;
            if(index>=COD1_ACTOR_CAPACITY||!ActorInheritedCertificate(&ref,cod1Actors[index].serial))return -1;
            if(e->health>0)return 0;
        }
    }
    return 1;
}
static int ActorSpawnSample(void*context,const float eye[3],const float sample[3],int*blocked) {
    const ActorSpawnQuery*q=context;
    cod1SpatialTraceQuery_t trace={0};
    trace.version=COD1_SPATIAL_VERSION;trace.bytes=sizeof(trace);trace.contentsMask=1;
    trace.passEntity[0]=(int)q->viewer.slot;
    trace.passEntity[1]=(int)q->source->entity.slot;
    VectorCopy(eye,trace.start);VectorCopy(sample,trace.end);
    return ActorPointBlocked(&trace,blocked)&&ActorSpawnQueryCurrent(q);
}
/* 6AD50 first tests occupancy even while map main is executing. A genuine
 * synchronous map call skips only the second test. Missing input is distinct
 * from a native NULL, and neither case allocates or consumes a spawn. */
static int ActorFactoryAdmit(C1ActorFactory*f,const GscActorSpawnRequest*input,
                             const cod1SpawnerSnapshot_t*source,int count){
    ActorSpawnQuery q={0};
    cod1SpawnerSnapshot_t after;
    cod1DirectFogVisibility_t fog,end;
    int admitted;
    q.owner=f;q.input=input;q.source=source;q.count=count;
    q.now=level.time;q.previous=level.previousTime;q.frame=level.framenum;
    q.initializing=gsc_session_model_starting(f->session,f->id,q.now);
    if(!C1TeleportFinite(source->origin)||!ActorSpawnQueryCurrent(&q))return -1;
    admitted=ActorSpawnArea(&q);
    if(admitted<0)return -1;
    if(admitted&&!q.initializing){
        c1TeleportResult seen;
        const gentity_t*player=G_Cod1CompletedLocalPlayer();
        if(!player||!G_Cod1EntityCapture(player,&q.viewer)||!ActorPlayerEye(&q.viewer,q.eye)||
           !G_Cod1DirectFogVisibility(&fog)||!ActorSpawnQueryCurrent(&q))return -1;
        seen=C1TeleportVisible(q.eye,source->origin,fog.squared,ActorSpawnSample,&q);
        if(seen==C1_TELEPORT_UNAVAILABLE||!G_Cod1DirectFogVisibility(&end)||memcmp(&fog,&end,sizeof(fog)))return -1;
        admitted=seen==C1_TELEPORT_REFUSED;
    }
    if(!admitted){
        const char*name=g_entities[source->entity.slot].targetname;
        G_DPrintf("Actor spawn '%s' refused by %s.\n",name?name:"",q.viewer.epoch?"player view":"occupancy");
    }
    if(!ActorSpawnQueryCurrent(&q)||!G_Cod1SpawnerRead(&f->request.spawner,&after,NULL,0)||
       memcmp(source,&after,sizeof(after)))return -1;
    return admitted;
}

/* A normal native NULL is proven by a typed decision in this invocation,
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
int G_Cod1ActorFactoryPrepareSession(GscSession*s,uint64_t id,const GscActorSpawnRequest*input,
 GscActorSpawnTicket*out,int*created,char*error,size_t cap){
 C1ActorFactory*f=&cod1ActorFactory;GscActorSpawnRequest q;cod1SpawnerSnapshot_t source;
 GscStringCastValue count;cod1ActorDynamicPrefixRequest_t request;cod1ActorSpawnPrefixResult_t born;
 GscEntityScriptRun run;cod1ActorLease_t lease;uint64_t program,intake;int ok=0,now,previous,frame;
 if(!s||!input||!out||!created||!ActorGoalBuffers(input,sizeof(*input),out,sizeof(*out),error,cap)||
    ActorGoalPrivate(created,sizeof(*created))||ActorOverlap(created,sizeof(*created),input,sizeof(*input))||
    ActorOverlap(created,sizeof(*created),out,sizeof(*out))||ActorOverlap(created,sizeof(*created),error,cap)||
    !gsc_session_spawn_entry_storage_separate(s,input,sizeof(*input))||
    !gsc_session_spawn_entry_storage_separate(s,out,sizeof(*out))||
    !gsc_session_spawn_entry_storage_separate(s,created,sizeof(*created))||
    !gsc_session_spawn_entry_storage_separate(s,error,cap))return 0;
 q=*input;memset(out,0,sizeof(*out));*created=0;memset(&born,0,sizeof(born));
 if(f->busy||f->phase||!ActorMapAvailable()||!cod1EntityReady||level.spawning||level.restarted||level.time<0||
    q.wrapper<GSC_ACTOR_SPAWN_DOSPAWN||q.wrapper>GSC_ACTOR_SPAWN_STALINGRAD||q.arg_count<0||q.arg_count>16||
    !gsc_session_spawn_call_current(s,id,input,level.time)||
    !(program=gsc_session_spawn_prepare_program(s,id,&q))||
    gsc_session_spawn_entry_program(s,id,&q.spawner)!=program||
    !(intake=G_Cod1SpawnerIntakeIdentity(&q.spawner))||!G_Cod1SpawnerRead(&q.spawner,&source,error,cap))goto refused;
 /* Actual wrapper time gate PRECEDES optional getter/type validation. */
 if(source.lastSpawnTime>=level.time)return 1;
 memset(&request,0,sizeof(request));request.spawner=q.spawner;
 if(!ActorFactoryTarget(&q,&request.targetname,error,cap))return 0;
 if(g_cod1AIDisableSpawn.integer){
  /* Original6AD50, before live count and force. Native1E640 reads the
   * genuine cached developer cvar; even a callback changing disableSpawn
   * cannot resume this selected branch into construction. */
  memset(f,0,sizeof(*f));f->busy=1;f->phase=1;f->session=s;f->id=id;
  f->program=program;f->intake=intake;f->request=q;
  now=level.time;G_DPrintf("Attempted spawn prevented by ai_disableSpawn.\n");
  ok=level.time==now&&ActorFactoryPrepareCurrent(f)&&gsc_session_spawn_call_current(s,id,input,now);
  /* No allocation or ticket exists on this lane. A reset during print marks
   * cancellation; nested public prepare refuses while busy. Always unwind. */
  memset(f,0,sizeof(*f));if(!ok)goto refused;
  return 1; /* Genuine native NULL/undefined, no ticket/count/clock effects. */
 }
 if(!G_Cod1SpawnerCountRead(&q.spawner,&count,error,cap)||count.type!=5)return 0;
 if(!count.integer)return 1; /* Native count==0; negative count remains eligible. */
 memset(f,0,sizeof(*f));f->busy=1;f->phase=1;f->session=s;f->id=id;f->program=program;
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
 /* Fresh native destination A0/134 are zero from real birth; native411F0
  * static rows exclude them and current private-only VM inheritance cannot
  * change them. Do not copy source flags or portable r.svFlags encoding. */
 if(!ActorFactoryPrepareCurrent(f))goto failed;
 now=level.time;previous=level.previousTime;frame=level.framenum;
 if(!G_Cod1ActorAllocateAitypePrefixSession(s,id,&request,&born,error,cap)){
    if(ActorFactoryReleased(f,&born,&source,count.integer,now,previous,frame)){
        if(error&&cap)error[0]=0;
        memset(f,0,sizeof(*f));return 1;
    }
    goto failed;
 }
 f->allocation=born.allocation;f->lease=born.prefix.inherited.lease;lease=f->lease;
 if(!ActorFactoryPrepareCurrent(f)||born.prefix.inherited.entry.status!=GSC_ENTITY_ENTRY_RETURNED||
    !ActorLeaseValid(&f->lease)){
    EntityError(error,cap,"spawn requires its returned aitype and current Actor");goto failed;
 }
 if(!G_Cod1ActorSpawnPostinitPositionSession(s,id,&q.spawner,&lease)){
    EntityError(error,cap,"spawn position requires current pose, empty path, no claims or active enemy");goto failed;
 }
 if(!ActorFactoryPrepareCurrent(f)||!G_Cod1ActorSpawnPostinitSession(s,id,&q.spawner,&lease,&run,error,cap)||
    run.status!=GSC_ENTITY_ENTRY_RETURNED||!ActorFactoryPrepareCurrent(f))goto failed;
 /* The real source97 native tail returned. This receipt is internal and
  * tied to this operation; it never marks Actor initialized or emits notify. */
 f->phase=2;f->busy=0;ActorFactoryTicket(f,out);*created=1;return 1;
 failed:
 if(born.allocated&&!born.cleanupPending&&G_Cod1EntitySameAllocation(&born.allocation))G_FreeEntity(g_entities+born.allocation.slot);
 if(born.allocated&&G_Cod1EntitySameAllocation(&born.allocation)){
  f->allocation=born.allocation;f->lease=born.prefix.inherited.lease;f->phase=3;f->busy=0;ActorFactoryTicket(f,out);
 }else memset(f,0,sizeof(*f));
 return 0;
 refused:EntityError(error,cap,"spawn requires a current unused own factory operation/source/Session");return ok;
}
int G_Cod1ActorFactoryCommitCurrent(const GscActorSpawnTicket*t,uint64_t intake){
 C1ActorFactory*f=&cod1ActorFactory;GscActorSpawnTicket expected;
 if(!t||f->phase!=4||!f->busy||f->cancelled||!cod1EntityReady||!ActorMapAvailable()||
    level.spawning||level.restarted||level.time<0||f->intake!=intake||!ActorLeaseValid(&f->lease)||
    !ActorRefEqual(&f->lease.entity,&f->allocation)||G_Cod1SpawnerIntakeIdentity(&f->request.spawner)!=intake)return 0;
 ActorFactoryTicket(f,&expected);
 return !memcmp(t,&expected,sizeof(expected))&&
  gsc_session_spawn_commit_program(f->session,f->id,t)==f->program;
}
int G_Cod1ActorFactoryFinishSession(GscSession*s,uint64_t id,const GscActorSpawnTicket*input,
 int published,char*error,size_t cap){
 C1ActorFactory*f=&cod1ActorFactory;GscActorSpawnTicket t,expected;int ok=0;
 if(!s||!input||!ActorGoalBuffers(input,sizeof(*input),NULL,0,error,cap)||
    !gsc_session_spawn_entry_storage_separate(s,input,sizeof(*input))||
    !gsc_session_spawn_entry_storage_separate(s,error,cap))return 0;t=*input;
 if(f->busy||(f->phase!=2&&f->phase!=3)||f->session!=s||f->id!=id||
    (published!=0&&published!=1)||gsc_session_spawn_finish_program(s,id,&t,published)!=f->program)goto refused;
 ActorFactoryTicket(f,&expected);if(memcmp(&t,&expected,sizeof(t))||(published&&f->phase!=2))goto refused;
 f->busy=1;f->phase=4;
 if(published){
  if(G_Cod1ActorFactoryCommitCurrent(&t,f->intake))ok=G_Cod1SpawnerCommitFactory(&t,f->intake);
  if(ok){
   cod1ActorRecord_t*a=cod1Actors+f->lease.actorIndex;
   C1GARecord*r=cod1GenericActors+f->lease.actorIndex;
   a->spawnCompletion.operation=f->operation;a->spawnCompletion.program=f->program;
   a->spawnCompletion.runtime=r->runtime;a->spawnCompletion.catalog=r->catalog;
   a->spawnCompletion.serial=f->lease.serial;
   if(ActorJumperReady(cod1EntityEpoch)&&g_entities[f->request.spawner.slot].targetname&&
      !strcmp(g_entities[f->request.spawner.slot].targetname,"jumper")){
      trainingJumperOwner=f->lease;
   }
  }
  /* The event is already a committed prefix. Even failure consumes this
   * attempt: no retry can publish/decrement twice. Actor remains lease-owned. */
  memset(f,0,sizeof(*f));if(!ok)EntityError(error,cap,"spawn published prefix retained; one-shot count-clock commit refused");return ok;
 }
 if(G_Cod1EntitySameAllocation(&f->allocation))G_FreeEntity(g_entities+f->allocation.slot);
 ok=!G_Cod1EntitySameAllocation(&f->allocation);
 if(ok)memset(f,0,sizeof(*f));else{f->phase=3;f->busy=0;}
 return ok;
 refused:EntityError(error,cap,"spawn finish requires its exact private VM phase and one-shot completed GAME ticket");return 0;
}

/* Historical source/factory receipt belongs to the newborn allocation.
 * Source lifetime after return is not borrowed as ongoing Actor authority. */
static int ActorFactoryCompletedTarget(const cod1ActorLease_t*l,uint64_t runtime,uint64_t catalog){
 const cod1ActorRecord_t*a;const C1GARecord*r;
 if(!l||!runtime||!catalog||!ActorLeaseValid(l)||!ActorMapAvailable()||!cod1EntityReady||
    level.spawning||level.restarted||l->kind!=COD1_ACTOR_LEASE_ACTOR)return 0;
 a=cod1Actors+l->actorIndex;r=cod1GenericActors+l->actorIndex;
 return a->spawnCompletion.operation&&a->spawnCompletion.program&&
  a->spawnCompletion.serial==l->serial&&a->spawnCompletion.runtime==runtime&&
  a->spawnCompletion.catalog==catalog&&r->used&&r->runtime==runtime&&r->catalog==catalog&&
  !memcmp(&r->lease,l,sizeof(*l))&&a->scriptedController.entered&&a->scriptedController.initTask;
}
