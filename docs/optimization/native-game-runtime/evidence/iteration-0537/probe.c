/* A real Game component. Engine replies and small GSC programs are supplied.
 * Read state at trap boundaries. No success certificate is produced here. */
#define G_Cod1DirectFogVisibility TestFog
#include "g_cod1_entity_host.c"
#include <assert.h>
#include <stdio.h>
#include <stdarg.h>
#include "sample.h"
enum { BORN_SLOT=176 };
void setup_player(void);
void setup_spawner(int);
int stamp(void);
void dllEntry(int (QDECL *)(int,...));
static const Sample *p;
static GscSession *session;
static uint64_t sid;
static GscEntityRef placed,source,destination;
static int grow,trace_count,links,freed,cleaned,host_rc,triggered,certified;
static int before,after,clock0,clock1,actor,scans,views,type;
static float floor_z;
static uint64_t serial,pin;
static int queries,ends,ok_end,retired,warnings,init,ai,early,entity,grant,available;
static float goal[3],heading;
static uint32_t observed[5];
static GscNodeScriptRef script_ref;
static GscActorBootstrapNodeTarget*borrowed_data;
static int current(uint64_t n){return available&&n&&n==cod1EntityEpoch&&cod1EntityReady;}
int validate(const GscEntityRef*r){return r&&G_Cod1EntitySameAllocation(r);}
qboolean TestFog(cod1DirectFogVisibility_t*out){
    memset(out,0,sizeof(*out));out->squared=1.0e8f;return qtrue;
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
    assert(e->spawnflags==(8*p->bit8)&&!(e->spawnflags&1));
    VectorSet(r->endpos,103,62,7);r->startsolid=qfalse;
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
        assert(floor_z==7);
        assert(k->key.epoch==destination.epoch&&k->key.generation==destination.generation);
        actor=cod1ActorByEntity[BORN_SLOT]-1;
        assert(cod1Actors[actor].critical.stack[0]==4&&cod1Actors[actor].activation==5000);
    }else assert(k->key.slot==143);
    e->r.linked=qtrue;return COD1_SPATIAL_OK;
}
static void unlink_entity(gentity_t*e){
    assert(e==g_entities+BORN_SLOT&&G_Cod1EntitySameAllocation(&destination));
    ++freed;e->r.linked=qfalse;
}
static void diagnostic(const char*line){
    assert(strstr(line,"^3WARNING:")&&strstr(line,"fresh"));
    assert(strstr(line,type==BAD_VECTOR||type==BAD_DOT?"bad position":"find target"));
    ++warnings;
    if(type==PRINT_REENTRY){++triggered;assert(!G_Cod1ActorPlacedPostinitTarget(NULL,NULL,NULL,0));}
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
    case G_PRINT:diagnostic(va_arg(ap,const char*));break;
    case G_ERROR:fprintf(stderr,"GAME %s\n",va_arg(ap,const char*));abort();
    default:fprintf(stderr,"unexpected engine call %d\n",op);abort();
    }
    va_end(ap);return rc;
}
/* This pair supplies only the result of a graph lookup. Session,
 * receipt, program, script cache and request fences are production code. */
static void retire(uint64_t token){assert(pin==token&&!retired);++retired;}
int get_pin(GscSession*s,uint64_t id){
    session=s;sid=id;pin=20000+cod1EntityEpoch;
    script_ref=gsc_session_node_script_lookup(s,id,"step");
    assert(script_ref.cache&&script_ref.entry);
    if(!gsc_session_node_graph_begin(s,id,pin,retire))return 0;
    return gsc_session_node_graph_end(s,id,pin,1);
}
void released(void){assert(retired==(type!=NO_PIN));}
static int node_get(GscSession*s,uint64_t id,uint64_t token,const GscEntityRef*row,
 const char*name,GscActorBootstrapNodeTarget*out){
    assert(s==session&&id==sid&&token==pin&&!retired&&ActorRefEqual(row,&destination));
    assert(gsc_session_actor_graph_current(s,id,pin,row));
    assert(gsc_session_actor_graph_script_current(s,id,pin,row,script_ref));
    assert(!gsc_session_node_graph_current(s,id,pin));
    assert(!gsc_session_actor_graph_current(s,id,pin,&placed));
    assert(!gsc_session_actor_graph_current(s,id+1,pin,row));
    assert(!gsc_session_actor_graph_current(s,id,pin+1,row));
    ++queries;borrowed_data=out;
    if(type==MISSING||type==PLUS_NAME||type==SPACE_NAME||type==PRINT_REENTRY){
        out->status=1;return 1;
    }
    assert(!strcmp(name,"aim"));
    out->status=2;out->physicalIndex=1;out->authoredIndex=9;out->type=p->node;
    if(type==NODE_SAME)VectorSet(out->origin,103,62,7);
    else VectorSet(out->origin,131,94,36);
    ++triggered;
    switch(type){
        case BAD_NODE:out->type=18;break;
        case NAME_CHANGED:((char*)name)[0]='b';break;
        case REPLACE_LEASE:{
            gentity_t*e=g_entities+BORN_SLOT;
            G_FreeEntity(e);assert(!e->inuse);G_InitGentity(e);e->health=19;e->classname="replacement";
            assert(!G_Cod1EntitySameAllocation(&destination));break;
        }
        case ROW_CHANGED:((GscEntityRef*)row)->generation++;break;
        case FAIL_GET:return 0;
        case RETIRE_SOURCE:cod1EntityGeneration[144]++;break;
        case ALTER_DEST:g_entities[BORN_SLOT].target="late";break;
        case ALTER_STATE:cod1Sentients[cod1Actors[actor].sentientIndex].rawGoal.position[0]++;break;
        case CANCEL_FACTORY:ActorFactoryReset();break;
        case NEW_ENTITY:g_entities[129].targetname="aim";break;
        case BAD_FRAME:++level.framenum;break;
        case NESTED:{
            char key[128]="aim";GscActorBootstrapNodeTarget nested={0};
            assert(!gsc_session_spawn_node_target(s,id,&source,&destination,
                cod1Actors[actor].serial,5000,key,&nested));break;
        }
        case MAP_RETIRED:available=0;break;
        default:--triggered;
    }
    return 1;
}
static int node_end(GscSession*s,uint64_t id,uint64_t token,const GscEntityRef*row,int ok){
    ++ends;assert(queries==ends&&s==session&&id==sid&&token==pin&&ActorRefEqual(row,&destination));
    ok_end+=ok;
    if(type==FAIL_END){++triggered;return 0;}
    if(type==ALTER_RESULT){++triggered;borrowed_data->origin[1]++;}
    borrowed_data=NULL;
    return ok;
}
void put_time(int now){level.time=now;level.previousTime=now-50;level.framenum=now/50;}
/* Each request belongs to the actual running bootstrap, not the later
 * spawner. Check that the services cannot be interchanged. */
static int pq,pe,pr,pc,ready,applied;
static GscActorBootstrapNodeTarget*saved_reply;
static cod1ActorPlacedEntryResult_t row_result;
extern void start_row(const cod1ActorPlacedEntryResult_t*);
extern void enter_row(unsigned);
extern void post_row(const GscEntityScriptRun*);
extern void drop_row(void);
extern int call_prepare(GscSession*,uint64_t,const GscActorSpawnRequest*,GscActorSpawnTicket*,int*,char*,size_t);
static int placed_get(void*u,GscSession*s,uint64_t id,uint64_t token,const GscEntityRef*row,
 const char*name,GscActorBootstrapNodeTarget*out){
    assert(!grow&&row_result.lease.serial&&s==session&&id==sid&&token==pin&&!retired);
    assert(ActorRefEqual(row,&placed)&&!strcmp(name,"spot"));
    assert(gsc_session_actor_graph_current(s,id,pin,row));
    assert(gsc_session_actor_graph_script_current(s,id,pin,row,script_ref));
    assert(!gsc_session_node_graph_current(s,id,pin));
    assert(!gsc_session_actor_graph_current(s,id,pin,&source));
    assert(!gsc_session_actor_graph_current(s,id+1,pin,row));
    char key[128]="spot";GscActorBootstrapNodeTarget nested={0};
    assert(!gsc_session_spawn_node_target(s,id,&source,&placed,row_result.lease.serial,level.time,key,&nested));
    ++pq;saved_reply=out;
    out->status=2;out->physicalIndex=4;out->authoredIndex=12;out->type=p->node;
    VectorSet(out->origin,131,94,36);
    if(p->control==5)((char*)name)[0]='X';
    if(p->control==6)((GscEntityRef*)row)->generation++;
    if(p->control==7&&pq==2)out->origin[0]++;
    if(p->control==8)out->type=18;
    return p->control!=4;
}
static int placed_end(void*u,GscSession*s,uint64_t id,uint64_t token,const GscEntityRef*row,int ok){
    ++pe;assert(pq==pe&&id==sid&&s==session&&token==pin&&ActorRefEqual(row,&placed));
    pr+=ok;
    if((p->control==1&&pe==1)||(p->control==2&&pe==2))saved_reply->origin[1]++;
    saved_reply=NULL;
    return ok&&p->control!=3;
}
static int construct(void*u,const GscActorBootstrapServices*services,char*e,size_t cap){
    cod1AitypeResourceSelection_t selection={0};
    cod1ActorPlacedAitypeEntryRequest_t req={0};
    selection.count=1;strcpy(selection.names[0],"probe");
    if(!G_Cod1ActorSelectAitypeResourcesViaServices(services,&selection,e,cap))return 0;
    req.entity=placed;
    if(!G_Cod1ActorConstructPlacedAitype(services,&req,&row_result,e,cap))return 0;
    assert(ActorLeaseValid(&row_result.lease)&&ActorConstructedOriginalCurrent(&placed));
    ++pc;return 1;
}
static int boot(void*u,const GscActorBootstrapServices*services,char*e,size_t cap){
    cod1ActorEntityHookPhaseRequest_t q={0};
    cod1ActorEntityHookPhaseResult_t result;
    GscEntityScriptRun entry={0};
    if(!p->split&&!construct(u,services,e,cap))return 0;
    assert(pc==1);
    start_row(&row_result);
    q.count=2;q.entities[0]=placed;q.entities[1]=source;
    if(!G_Cod1ActorRunEntityHookPhaseViaServices(services,&q,&result,e,cap))return 0;
    assert(result.allReturned&&result.phaseInvoked&&result.hookCount==2);
    enter_row(result.hookCount);
    cod1ActorLease_t lease=row_result.lease;
    if(!G_Cod1ActorEnterConstructedAitype(services,&lease,&entry,e,cap))return 0;
    post_row(&entry);
    assert(G_Cod1ActorPostinitPosition(&lease));
    cod1ActorRecord_t*a=&cod1Actors[lease.actorIndex];
    cod1SentientRecord_t*s=&cod1Sentients[lease.sentientIndex];
    float previous[3];memcpy(previous,s->rawGoal.position,12);
    ++ready;
    /* The Session facade itself is private. GAME uses its own stack copy. */
    GscActorBootstrapServices api=*services;
    assert(!services->storage_separate(services->context,services,sizeof(*services)));
    assert(api.storage_separate(api.context,&api,sizeof(api)));
    applied=G_Cod1ActorPlacedPostinitTarget(&api,&lease,e,cap);
    if(!applied&&!p->control)fprintf(stderr,"placed refused get=%d end=%d ok=%d %s\n",pq,pe,pr,e);
    assert(!a->dynamicTargetApplied&&!a->initialized&&a->positionPostinit);
    if(applied){
        assert(a->placedTargetApplied&&a->targetAttempted&&!p->control);
        assert(s->rawGoal.position[0]==131&&s->rawGoal.position[1]==94&&s->rawGoal.position[2]==36);
        assert(!s->rawGoal.entityGoal.epoch&&s->defaults.cell0020==-1);
    }else{
        assert(p->control&&!a->placedTargetApplied&&!a->targetAttempted);
        assert(!memcmp(previous,s->rawGoal.position,12));
    }
    drop_row();
    return applied;
}
void bind_actors(GscSessionActorBootstrapHost*a){
    memset(a,0,sizeof(*a));a->module_count=1;strcpy(a->module_roots[0],"aitype/probe");
    a->placed_count=1;a->placed[0]=placed;
    a->map_certificate.receipt=cod1EntityEpoch;a->map_certificate.current=current;
    a->access=*G_Cod1ActorConstructorAccessHost();a->fields=*G_Cod1ActorTrainingFieldHost();
    a->methods=*G_Cod1ActorConstructorMethodHost();a->spawner_team=*G_Cod1SpawnerTeamMethodHost();
    a->attachments=*G_Cod1ActorAttachmentQueryHost();a->run=boot;
    if(p->split)a->construct=construct;
    a->node_target=placed_get;a->node_target_end=placed_end;
    a->spawn_target=node_get;a->spawn_target_end=node_end;
}
static char *initial_target(void){
    switch(type){
        case NO_TARGET:case SET_LATE:return NULL;
        case NUMERIC:return "2 3 4";
        case SIGNED_VALUE:return "-.5 7 .3";
        case EXPONENT:return "1e1 0 1.5";
        case SAME_POSITION:return "103 62 7";
        case BAD_VECTOR:return "4 7";
        case BAD_DOT:return ".";
        case SPACE_NAME:return " 1 2 3";
        case PLUS_NAME:return "+1 2 3";
        case TRAILING:return "0 10 -3tail";
        default:return "aim";
    }
}
uint64_t setup(const Sample*t){
    dllEntry(engine);p=t;type=p->kind;
    pq=pe=pr=pc=ready=applied=0;saved_reply=NULL;memset(&row_result,0,sizeof(row_result));
    before=after=0;
    grow=trace_count=links=freed=cleaned=triggered=certified=scans=views=0;
    queries=ends=ok_end=retired=warnings=init=ai=early=grant=0;actor=host_rc=entity=-1;
    available=1;pin=0;floor_z=heading=0;clock0=clock1=0;borrowed_data=NULL;
    memset(goal,0,sizeof(goal));memset(observed,0,sizeof(observed));
    ActorPoolReset();NativeStaticMapReset();
    memset(g_entities,0,sizeof(g_entities));memset(&level,0,sizeof(level));
    memset(cod1EntityGeneration,0,sizeof(cod1EntityGeneration));
    ++cod1EntityEpoch;cod1EntityActive=cod1EntityReady=1;
    level.maxclients=1;level.clients=g_clients;level.gentities=g_entities;level.num_entities=BORN_SLOT;
    g_gametype.integer=GT_SINGLE_PLAYER;level.framenum=100;level.time=5000;level.previousTime=4950;
    g_cod1AIDisableSpawn.integer=0;g_cod1SpawnAI.integer=1;g_cod1AIDebugThreat.integer=-1;
    g_cod1SpawnAI.handle=9;
    G_Cod1RngOwnerBegin(0);assert(G_Cod1RngOwnerReady());
    for(int i=MAX_CLIENTS;i<BORN_SLOT;i++){
        g_entities[i].inuse=1;g_entities[i].s.number=i;cod1EntityGeneration[i]=3;
    }
    gentity_t*sp=g_entities+144;
    sp->target=initial_target();sp->spawnflags=1+8*p->bit8;sp->classname="actor_probe";sp->count=3;sp->targetname="other";
    VectorSet(sp->s.origin,103,62,12);VectorSet(sp->s.angles,0,47,0);
    setup_spawner(0);
    assert(G_Cod1EntityCapture(sp,&source)&&G_Cod1SpawnerIntakeIdentity(&source));
    cod1EntityNativeStaticSnapshot_t snap;
    assert(G_Cod1EntityCaptureNativeStaticSource(&source,&snap,NULL,0));
    cod1BspFieldDeclarationHost_t declarations={0};
    declarations.receipt=cod1EntityEpoch;declarations.current=current;
    assert(G_Cod1EntitySelectBspFieldDeclarations(&declarations,NULL,0));
    g_entities[143].classname="actor_probe";g_entities[143].target="spot";level.spawning=qtrue;
    assert(G_Cod1PlacedActorIntake(g_entities+143,NULL,0));
    level.spawning=qfalse;assert(G_Cod1EntityCapture(g_entities+143,&placed));
    setup_player();g_entities[0].classname="player";g_clients[0].ps.viewheight=60;
    VectorSet(g_entities[0].r.currentOrigin,-128,0,32);
    VectorSet(g_clients[0].ps.origin,63,81,73);
    if(type==ENTITY||type==SECOND_ENTITY||type==CLIENT_TARGET||type==NO_PLAYER||type==NODE_FALLBACK){
        for(int i=132;i<=133;i++){
            g_entities[i].targetname="aim";
            g_entities[i].classname=type==CLIENT_TARGET||type==NO_PLAYER?"info_player_deathmatch":"script_origin";
            VectorSet(g_entities[i].r.currentOrigin,130,65,41);
        }
    }
    if(type==TEAM_FOUR&&!cod1SentientByEntity[0]){
        GscEntityRef ref;cod1ActorLease_t player;
        assert(G_Cod1EntityCapture(g_entities,&ref)&&G_Cod1PlayerSentientReserve(&ref,&player,NULL,0));
    }
    return cod1EntityEpoch;
}
/* These controlled changes occur during the real, tiny aitype call. */
void script_event(const char*label){
    if(!grow){assert(!strcmp(label,"a"));return;}
    assert(actor>=0&&ActorInheritedCertificate(&destination,cod1Actors[actor].serial));
    cod1ActorRecord_t*a=cod1Actors+actor;
    cod1SentientRecord_t*s=cod1Sentients+a->sentientIndex;
    gentity_t*e=g_entities+BORN_SLOT;
    if(!strcmp(label,"i")){
        ++init;assert(ai==1&&a->dynamicTargetApplied&&a->positionPostinit&&!a->placedTargetApplied);
        assert(!gsc_session_spawn_issued_owner_program(session,sid,&source,&destination,a->serial));
        entity=s->rawGoal.entityGoal.epoch?(int)s->rawGoal.entityGoal.slot:-1;
        if(entity>=0)assert(G_Cod1EntitySameAllocation(&s->rawGoal.entityGoal));
        memcpy(goal,s->rawGoal.position,12);heading=s->defaults.cell0020;
        observed[0]=a->rawGoalCell07e4;memcpy(observed+1,a->goalObservationTail,16);
        return;
    }
    assert(!strcmp(label,"a")&&!ai&&!a->positionPostinit);++ai;
    if(type==CLEARED)e->target=NULL;
    if(type==SET_LATE)e->target="aim";
    if(type==SECOND_ENTITY||type==NODE_FALLBACK)g_entities[132].targetname=NULL;
    if(type==NODE_FALLBACK)g_entities[133].inuse=qfalse;
    if(type==NO_PLAYER)g_entities[0].classname="other";
    if(type==CLIENT_TARGET){
        /* The GAME lifetime fixture actually owns a player Sentient.
         * Select the 73ADD direct branch verified in the team matrix. */
        assert(cod1SentientByEntity[0]);a->defaults.allocation.followmin=100;
        a->defaults.allocation.followmax=75;
    }
    if(type==SELF)e->targetname="aim";
    if(type==OVERSIZE){
        static char long_text[140];memset(long_text,'a',139);e->target=long_text;
    }
    if(type==OBSERVED||type==TEAM_FOUR||type==FOLLOW||type==SELF){
        int slot=type==TEAM_FOUR?0:type==SELF?BORN_SLOT:143;
        g_entities[slot].targetname="aim";
        int n=cod1SentientByEntity[slot]-1;assert(n>=0);
        s->defaults.team=type==TEAM_FOUR?4:3;
        cod1Sentients[n].defaults.team=type==OBSERVED?0:type==TEAM_FOUR?1:3;
        a->defaults.allocation.followmin=50;a->defaults.allocation.followmax=75;
        uint32_t words[5]={0x41424344,1,2,3,4};
        memcpy(a->observations.row[n].word,words,sizeof(words));
        a->observationTargets[n].owner=cod1Sentients[n].owner;
        a->observationTargets[n].serial=cod1Sentients[n].serial;
    }
    if(type==CLAIM)s->rawGoal.node0040=1;
    if(type==ENEMY){s->enemyKnown=1;s->enemy=placed;}
    if(type==DEBUG_THREAT||type==HOSTILE){
        s->defaults.team=1;
        cod1Sentients[cod1SentientByEntity[143]-1].defaults.team=type==HOSTILE?2:3;
        if(type==DEBUG_THREAT){
            cod1Sentients[cod1SentientByEntity[0]-1].defaults.team=3;
            g_cod1AIDebugThreat.integer=BORN_SLOT;
        }
    }
}
int invoke(GscSession*s,uint64_t id,const GscActorSpawnRequest*q,GscActorSpawnTicket*t,int*created,char*e,size_t size){
    session=s;sid=id;
    assert(gsc_session_spawn_call_current(s,id,q,5000));
    assert(!gsc_session_spawn_unissued_current(s,id,&source,5000,0));
    assert(!gsc_session_spawn_unissued_current(s,id,&source,5000,1));
    cod1ActorSpawnScript_t script;
    certified=G_Cod1ActorResolveSpawnAitypeSession(s,id,&source,&script,e,size);
    assert(certified&&script.resourceReceipt&&!strcmp(script.module,"aitype/probe")&&!strcmp(script.function,"main"));
    before=cod1ActorCounter;serial=cod1ActorSerial;clock0=stamp();
    host_rc=call_prepare(s,id,q,t,created,e,size);
    after=cod1ActorCounter;clock1=stamp();

    assert(!gsc_session_spawn_unissued_current(s,id+1,&source,5000,0));
    assert(!gsc_session_spawn_unissued_current(s,id,&placed,5000,0));
    assert(!gsc_session_spawn_unissued_current(s,id,&source,5001,0));
    assert(!gsc_session_spawn_unissued_current(s,id,&source,5000,1));
    assert(!*created);
    assert(!t->operation);
    return host_rc;
}
int finish_ticket(GscSession*s,uint64_t id,const GscActorSpawnTicket*t,int pub,char*e,size_t cap){abort();}
void ledger(void){
    printf("created=%d ready=%d applied=%d look=%d finish=%d accepted=%d ",pc,ready,applied,pq,pe,pr);
    printf("cert=%d op=%d scan=%d grow=%d trace=%d links=%d free=%d host=%d delta=%d count=%d stamp=%d ai=%d init=%d query=%d end=%d keep=%d warn=%d entity=%d goal=%g,%g,%g yaw=%g observed=%u,%u,%u,%u,%u fault=%d",
        certified,cod1ActorFactory.phase,scans,grow,trace_count,links,freed,host_rc,after-before,g_entities[144].count,clock1,ai,
        init,queries,ends,ok_end,warnings,entity,goal[0],goal[1],goal[2],heading,observed[0],observed[1],observed[2],observed[3],observed[4],triggered);
}
void verify(void){
    assert(pc==1&&ready==1&&applied==!p->control&&pq==pe&&pe==((p->control==0||p->control==2||p->control==7)?2:1));
    assert(pr==pe-(p->control>=4&&p->control<=6));
    assert(!gsc_session_actor_graph_current(session,sid,pin,&placed));
    if(p->control){
        assert(!grow&&!certified&&!ai&&!init&&!queries&&!ends&&!freed&&!links&&!cod1ActorFactory.phase);
        return;
    }
    assert(!cod1ActorFactory.busy&&!cod1ActorFactory.phase&&grow==1&&level.num_entities==(BORN_SLOT+1));
    assert(!gsc_session_spawn_unissued_current(session,sid,&source,5000,0));
    assert(!gsc_session_actor_graph_current(session,sid,pin,&destination));
    assert(queries==ends&&ai==1&&init==(type<SELF));
    assert(!host_rc&&certified&&!clock0&&!clock1&&g_entities[144].count==3);
    assert(scans==!p->forced&&(p->forced?!views:views>0));
    assert(freed==1&&trace_count==1&&links==1&&!cleaned);
    assert(after==before-1);
    if(type==REPLACE_LEASE){
        assert(g_entities[BORN_SLOT].inuse&&g_entities[BORN_SLOT].health==19);
    }else assert(!g_entities[BORN_SLOT].inuse);
    assert(!cod1ActorByEntity[BORN_SLOT]&&!cod1SentientByEntity[BORN_SLOT]);
}
