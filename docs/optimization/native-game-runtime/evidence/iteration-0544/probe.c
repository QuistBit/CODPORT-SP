/* A real Game component. Engine replies and small GSC programs are supplied.
 * Read state at trap boundaries. No success certificate is produced here. */
#define G_Cod1DirectFogVisibility TestFog
#include "g_cod1_entity_host.c"
#include <assert.h>
#include <stdio.h>
#include <stdarg.h>
#include "sample.h"

static GscEntityRef placed;
static GscSession*session;
static uint64_t sid,pin;
static int available,pc,retired,type,activeHooks,reentered;
static GscNodeScriptRef script_ref;
static const GscActorBootstrapServices*live;
void setup_player(void);
void dllEntry(int (QDECL *)(int,...));
static int current(uint64_t n){return available&&n&&n==cod1EntityEpoch&&cod1EntityReady;}
int validate(const GscEntityRef*r){return r&&G_Cod1EntitySameAllocation(r);}
qboolean TestFog(cod1DirectFogVisibility_t*out){abort();}
static int QDECL engine(int op,...){
    va_list ap;va_start(ap,op);int rc=0;
    switch(op){
    case G_CVAR_VARIABLE_INTEGER_VALUE:assert(!strcmp(va_arg(ap,const char*),"savegame_loading"));break;
    case G_MILLISECONDS:rc=125;break;
    case G_COD1_SPATIAL_CAPSULE_TRACE:{
        cod1SpatialTraceQuery_t*q=va_arg(ap,cod1SpatialTraceQuery_t*);
        trace_t*r=va_arg(ap,trace_t*);
        assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
        assert(q->contentsMask==COD1_SPATIAL_FLOOR_MASK);
        memset(r,0,sizeof(*r));r->fraction=.5f;r->entityNum=ENTITYNUM_WORLD;
        VectorCopy(q->start,r->endpos);rc=COD1_SPATIAL_OK;break;}
    case G_COD1_SPATIAL_ACTOR_LINK:{
        const cod1SpatialActorLink_t*k=va_arg(ap,const cod1SpatialActorLink_t*);
        assert(k->key.slot==143&&ActorInheritedCertificate(&placed,k->key.lease));
        g_entities[143].r.linked=qtrue;rc=COD1_SPATIAL_OK;break;}
    case G_COD1_SPATIAL_ACTOR_UNLINK:{
        const cod1SpatialActorUnlink_t*r=va_arg(ap,const cod1SpatialActorUnlink_t*);
        assert(r->key.slot==143);g_entities[143].r.linked=qfalse;rc=COD1_SPATIAL_OK;break;}
    case G_PRINT:fprintf(stderr,"GAME %s\n",va_arg(ap,const char*));break;
    case G_ERROR:fprintf(stderr,"fatal %s\n",va_arg(ap,const char*));abort();
    default:fprintf(stderr,"unexpected op %d\n",op);abort();
    }
    va_end(ap);return rc;
}
static void retire(uint64_t token){assert(pin==token&&!retired);++retired;}
int get_pin(GscSession*s,uint64_t id){
    session=s;sid=id;pin=20000+cod1EntityEpoch;
    script_ref=gsc_session_node_script_lookup(s,id,"step");
    assert(script_ref.cache&&script_ref.entry);
    if(!gsc_session_node_graph_begin(s,id,pin,retire))return 0;
    return gsc_session_node_graph_end(s,id,pin,1);
}
void released(void){assert(retired==(type!=NO_PIN));}
void put_time(int now){level.time=now;level.previousTime=now-50;level.framenum=now/50;}
static cod1ActorPlacedEntryResult_t row_result;
extern void start_row(const cod1ActorPlacedEntryResult_t*);
extern void enter_row(unsigned);
extern void post_row(const GscEntityScriptRun*);
extern void drop_row(void);
static int construct(void*u,const GscActorBootstrapServices*services,char*e,size_t cap){
    cod1AitypeResourceSelection_t selection={0};
    cod1ActorPlacedAitypeEntryRequest_t req={0};
    selection.count=resources;
    for(int i=0;i<resources;i++)sprintf(selection.names[i],"probe%02d",i);
    if(!G_Cod1ActorSelectAitypeResourcesViaServices(services,&selection,e,cap))return 0;
    req.entity=placed;
    if(!G_Cod1ActorConstructPlacedAitype(services,&req,&row_result,e,cap))return 0;
    assert(ActorLeaseValid(&row_result.lease)&&ActorConstructedOriginalCurrent(&placed));
    ++pc;return 1;
}
static int boot(void*u,const GscActorBootstrapServices*services,char*e,size_t cap){
    unsigned count=0;GscEntityScriptRun entry={0};
    assert(pc==1);
    start_row(&row_result);
    live=services;activeHooks=1;
    int ok=start_hooks(services,&count,e,cap);
    live=NULL;activeHooks=0;
    if(malformed==NESTED_HOOK)assert(reentered==1);
    if(!ok){assert(!count);drop_row();return 0;}
    assert(count==nentities+resources-1);
    assert(emitted==count);
    enter_row(count);
    cod1ActorLease_t lease=row_result.lease;
    if(!G_Cod1ActorEnterConstructedAitype(services,&lease,&entry,e,cap)){drop_row();return 0;}
    post_row(&entry);
    assert(G_Cod1ActorPostinitPosition(&lease));
    ++boot_ok;drop_row();return 1;
}
void bind_actors(GscSessionActorBootstrapHost*a){
    memset(a,0,sizeof(*a));a->module_count=resources;
    for(int i=0;i<resources;i++)sprintf(a->module_roots[i],"aitype/probe%02d",i);
    a->placed_count=1;a->placed[0]=placed;
    a->map_certificate.receipt=cod1EntityEpoch;a->map_certificate.current=current;
    a->access=*G_Cod1ActorConstructorAccessHost();a->fields=*G_Cod1ActorTrainingFieldHost();
    a->methods=*G_Cod1ActorConstructorMethodHost();a->spawner_team=*G_Cod1SpawnerTeamMethodHost();
    a->attachments=*G_Cod1ActorAttachmentQueryHost();a->run=boot;a->construct=construct;
}
uint64_t setup(const Sample*t){
    dllEntry(engine);available=1;pc=retired=type=activeHooks=reentered=0;pin=0;
    memset(&row_result,0,sizeof(row_result));
    ActorPoolReset();NativeStaticMapReset();
    memset(g_entities,0,sizeof(g_entities));memset(&level,0,sizeof(level));
    memset(cod1EntityGeneration,0,sizeof(cod1EntityGeneration));memset(cod1EntityRetired,0,sizeof(cod1EntityRetired));
    ++cod1EntityEpoch;cod1EntityActive=cod1EntityReady=1;
    level.maxclients=1;level.clients=g_clients;level.gentities=g_entities;level.num_entities=firstslot+nentities;
    assert(level.num_entities<=ENTITYNUM_MAX_NORMAL&&firstslot<=143&&level.num_entities>143);
    g_gametype.integer=GT_SINGLE_PLAYER;level.framenum=100;level.time=5000;level.previousTime=4950;
    g_cod1AIDisableSpawn.integer=0;g_cod1SpawnAI.integer=1;g_cod1AIDebugThreat.integer=-1;
    g_cod1SpawnAI.handle=9;
    G_Cod1RngOwnerBegin(0);assert(G_Cod1RngOwnerReady());
    for(int i=firstslot;i<level.num_entities;i++){
        g_entities[i].inuse=1;g_entities[i].s.number=i;cod1EntityGeneration[i]=3;
    }
    assert(capture_map(NULL,0));
    cod1BspFieldDeclarationHost_t declarations={0};
    declarations.receipt=cod1EntityEpoch;declarations.current=current;
    assert(G_Cod1EntitySelectBspFieldDeclarations(&declarations,NULL,0));
    level.spawning=qtrue;assert(G_Cod1PlacedActorIntake(g_entities+143,NULL,0));
    level.spawning=qfalse;assert(G_Cod1EntityCapture(g_entities+143,&placed));
    setup_player();g_entities[0].classname="player";g_clients[0].ps.viewheight=60;
    return cod1EntityEpoch;
}
void script_event(const char*label){
    if(!activeHooks)return;
    assert(live&&live->context);
    if(emitted==65){
        if(malformed==LATE_RECYCLE)cod1EntityGeneration[firstslot+nentities-1]++;
        if(malformed==LATE_RAW||malformed==LATE_DROP)roster_mutation(malformed);
        if(malformed==NESTED_HOOK){
            char e[256]={0};unsigned none=0;reentered++;
            assert(!start_hooks(live,&none,e,sizeof(e))&&!none);
        }
    }
    if(malformed==STALE_FINAL&&emitted==nentities+resources-1)
        cod1EntityGeneration[firstslot+nentities-1]++;
}
