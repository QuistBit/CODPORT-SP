#include "terminal_game_event.inc"
cvar_t *cl_shownet;
void QDECL Com_Printf(const char *format,...) { (void)format; }
void Com_Memset(void *to,int value,size_t count) { memset(to,value,count); }
void Com_Memcpy(void *to,const void *from,size_t count) { memcpy(to,from,count); }

enum {
    STEP_OPEN, STEP_NOIMPACT, STEP_BRUSH, STEP_BODY, STEP_SUPPORT,
    STEP_CHANGED_TARGET, STEP_NESTED, STEP_LAUNCHER_REPLACED, STEP_BLAST_LAUNCHER_RETIRED, STEP_EXPIRE_REPLACED
};
static int terminalControl, terminalFloorClear;
static int terminalClientCalls;
static unsigned terminalRays;
static vec3_t projectedFloorNormal;
typedef struct {
    int activation;
    GscEntityRef owner,grenade1164;
    uint64_t serial;
    struct { int stack[4]; } critical;
} cod1ActorRecord_t;
static cod1ActorRecord_t cod1Actors[COD1_ACTOR_CAPACITY];

static int ActorRefEqual(const GscEntityRef *a,const GscEntityRef *b) {
    return a->epoch==b->epoch && a->generation==b->generation && a->slot==b->slot;
}

static int ActorGrenadeSentient(const GscEntityRef *ref,cod1ActorLease_t *lease) {
    if (!G_Cod1EntitySameAllocation(ref))
        return 0;
    lease->kind=COD1_ACTOR_LEASE_ACTOR;
    lease->entity=*ref;
    lease->actorIndex=(ref->slot==OWNER) ? 0u : 1u;
    lease->serial=900+lease->actorIndex;
    return 1;
}
#include "terminal_actor_observer.inc"

static void TerminalRegistry(const GscEntityRef *missile) {
    cod1ActorRecord_t *actor=cod1Actors;
    unsigned i;
    memset(cod1Actors,0,sizeof(cod1Actors));
    for (i=0;i<COD1_ACTOR_CAPACITY;++i)
        cod1Actors[i].activation=-1;
    actor[0]=(cod1ActorRecord_t){0,launcherRef,*missile,900,{{5,9}}};
    actor[1]=(cod1ActorRecord_t){0,targetRef,*missile,901,{{4}}};
    actor[2]=(cod1ActorRecord_t){0,targetRef,*missile,901,{{5}}};
    assert(TestG_Cod1ActorGrenadeHasBounceObservers(missile));
    actor[0].critical.stack[0]=4;
    actor[0].critical.stack[1]=5;
    assert(!TestG_Cod1ActorGrenadeHasBounceObservers(missile));
    assert(TestG_Cod1ActorGrenadeClearObserved(missile));
    assert(!actor[0].grenade1164.epoch && !actor[1].grenade1164.epoch &&
        ActorRefEqual(&actor[2].grenade1164,missile));
    actor[0].grenade1164=*missile;
    ++actor[0].grenade1164.generation;
    assert(TestG_Cod1ActorGrenadeClearObserved(missile));
    assert(actor[0].grenade1164.generation==missile->generation+1);
    puts("PASS native observer selector and exact lifecycle clearing");
}

void QDECL G_Printf(const char *format,...) { (void)format; assert(0); }
gentity_t *G_Spawn(void) { assert(0); return NULL; }
qboolean G_EntitiesFree(void) { assert(0); return qfalse; }

static void PrintTerminalVector(const char *event,const vec3_t vector) {
    printf("%s %.9g %.9g %.9g\n",event,vector[0],vector[1],vector[2]);
}

static qboolean CG_Cod1GrenadeExplosion(int weapon,const vec3_t origin,const vec3_t direction,
    int flags,const cod1GrenadeTerminalEvent_t *event) {
    vec3_t expected;
    assert(weapon==WP_GRENADE_PINEAPPLE && !flags && event);
    assert(VectorCompare(origin,g_entities[SLOT].r.currentOrigin));
    if (!event->surface && event->effect!=2)
        VectorSet(expected,0,0,1);
    else
        ByteToDir(event->effect==2 ? event->direction : event->normal,expected);
    assert(VectorCompare(direction,expected));
    ++terminalClientCalls;
    printf("packet %d %d %d %d %d %d\n",event->effect,event->material,
        event->normal,event->direction,event->markedHit,event->surface);
    return qtrue;
}
#include "terminal_client_receive.inc"

static void TerminalDecode(const gentity_t *entity) {
    enum { CAPACITY=2048 };
    byte data[CAPACITY];
    msg_t message;
    entityState_t before={0}, decoded={0}, sentState=entity->s;
    unsigned ring;
    int slot;

    Swap_Init();
    MSG_Init(&message,data,sizeof(data));
    MSG_WriteDeltaEntity(&message,&before,&sentState,qtrue);
    assert(!message.overflowed);
    MSG_BeginReading(&message);
    slot=MSG_ReadBits(&message,GENTITYNUM_BITS);
    assert(slot==SLOT);
    MSG_ReadDeltaEntity(&message,&before,&decoded,slot);
    ring=(entity->s.eventSequence-1)&(MAX_EVENTS-1);
    if (entity->s.events[ring]==EV_COD1_GRENADE_BOUNCE) {
        assert(decoded.events[ring]==EV_COD1_GRENADE_BOUNCE && decoded.eventParms[ring]==7);
        return;
    }
    assert(decoded.events[ring]==EV_COD1_GRENADE_TERMINAL);
    assert(decoded.time2==entity->s.time2 && decoded.frame==entity->s.frame);
    assert(VectorCompare(decoded.pos.trBase,entity->s.pos.trBase));
    decoded.eventParm=decoded.eventParms[ring];
    CG_Cod1GrenadeTerminal(&decoded,decoded.pos.trBase);
    assert(terminalClientCalls==1);
    decoded.time2^=0x200;
    CG_Cod1GrenadeTerminal(&decoded,decoded.pos.trBase);
    assert(terminalClientCalls==1);
}

static void TerminalObserveLink(gentity_t *entity) {
    assert(entity==g_entities+SLOT);
    if (entity->s.eType==ET_MISSILE) {
        PrintTerminalVector("motion_link",entity->r.currentOrigin);
        return;
    }
    assert(entity->s.eType==ET_GENERAL && !entity->nextthink && entity->freeAfterEvent);
    PrintTerminalVector("link",entity->r.currentOrigin);
    if (entity->s.eventSequence)
        TerminalDecode(entity);
}

static void TerminalObservePoint(void) {
    printf("water %d\n",water);
}

static int TerminalReply(const cod1LocationTraceRequest_t *request,cod1LocationTraceResult_t *out) {
    ++terminalRays;
    printf("ray %u\n",terminalRays);
    if (terminalControl==STEP_OPEN || terminalControl>=STEP_NESTED)
        return COD1_SPATIAL_OK;
    if (terminalControl==STEP_SUPPORT && terminalRays==1)
        return COD1_SPATIAL_OK;
    out->trace.fraction=.5f;
    out->trace.entityNum=(terminalControl==STEP_BODY || terminalControl==STEP_CHANGED_TARGET) ? SLOT+1 : ENTITYNUM_WORLD;
    VectorSet(out->trace.plane.normal,-1,0,0);
    VectorSet(out->trace.endpos,12,25,30);
    if (terminalControl==STEP_SUPPORT) {
        assert(terminalRays==2 && request->end[2]==request->start[2]-1.5f);
        VectorSet(out->trace.plane.normal,0,0,1);
        VectorSet(out->trace.endpos,12,25,29.25f);
    }
    if (terminalControl==STEP_NOIMPACT)
        out->trace.surfaceFlags=SURF_NOIMPACT;
    CI_TraceSurface(&out->trace,7<<20);
    return COD1_SPATIAL_OK;
}

void G_FreeEntity(gentity_t *entity) {
    GscEntityRef ref=live;
    assert(terminalWitness && entity==g_entities+SLOT);
    puts("free");
    ++live.generation;
    G_Cod1NativeGrenadeRetire(&ref);
}

void G_AddEvent(gentity_t *missile,int event,int parm) {
    unsigned type=(unsigned)missile->s.eType;
    assert(terminalWitness && missile==g_entities+SLOT);
    if (event==EV_COD1_GRENADE_TERMINAL)
        printf("surface_event %d %u\n",parm,type==ET_GENERAL);
    else {
        assert(event==EV_COD1_GRENADE_BOUNCE && type==ET_MISSILE);
        printf("bounce_sound %d\n",parm);
    }
    OriginalAddEvent(missile,event,parm);
    if (event==EV_COD1_GRENADE_BOUNCE)
        TerminalDecode(missile);
}

int G_Cod1ActorGrenadeHasBounceObservers(const GscEntityRef *ref) {
    assert(G_Cod1EntitySameAllocation(ref));
    puts("actor_observers");
    return 0;
}

int G_Cod1ActorGrenadeClearObserved(const GscEntityRef *ref) {
    const gentity_t *entity=g_entities+SLOT;
    assert(G_Cod1EntitySameAllocation(ref) && !entity->nextthink && entity->s.eType==ET_MISSILE);
    assert(entity->s.pos.trType==TR_STATIONARY && VectorCompare(entity->s.pos.trBase,entity->r.currentOrigin));
    assert(!G_Cod1NativeGrenadeFuse(ref));
    PrintTerminalVector("reset_actor_refs",entity->r.currentOrigin);
    return 1;
}

int trap_Cod1SpatialBoxTrace(const cod1SpatialTraceQuery_t *query,trace_t *hit) {
    const gentity_t *entity=g_entities+SLOT;
    assert(query->version==COD1_SPATIAL_VERSION && query->bytes==sizeof(*query));
    assert(query->passEntity[0]==SLOT && query->passEntity[1]==ENTITYNUM_NONE && query->contentsMask==0x11);
    assert(VectorCompare(query->mins,vec3_origin) && VectorCompare(query->maxs,vec3_origin));
    assert(VectorCompare(entity->r.currentOrigin,query->start) && query->end[2]==query->start[2]-16);
    assert(entity->s.eType==ET_GENERAL && !entity->nextthink);
    printf("floor %.9g %.9g %.9g %.9g %.9g %.9g\n",
        query->start[0],query->start[1],query->start[2],query->end[0],query->end[1],query->end[2]);
    hit->fraction=terminalFloorClear ? 1 : .5f;
    VectorCopy(projectedFloorNormal,hit->plane.normal);
    CI_TraceSurface(hit,7<<20);
    if (terminalControl==STEP_EXPIRE_REPLACED)
        ++live.generation;
    return COD1_SPATIAL_OK;
}

qboolean G_Cod1RadiusDamage(vec3_t origin,gentity_t *attacker,float inner,float outer,float radius,gentity_t *ignore,int mod) {
    assert(attacker==g_entities+launcherRef.slot && mod==MOD_GRENADE_SPLASH);
    assert(VectorCompare(origin,g_entities[SLOT].r.currentOrigin) && g_entities[SLOT].s.eType==ET_GENERAL);
    printf("radius %.9g %.9g %.9g %.9g %.9g %.9g %s\n",origin[0],origin[1],origin[2],inner,outer,radius,
        ignore==g_entities+SLOT ? "missile" : ignore==g_entities+SLOT+1 ? "target" : "world");
    if (terminalControl==STEP_BLAST_LAUNCHER_RETIRED)
        ++launcherRef.generation;
    return qfalse;
}

void G_Damage(gentity_t *target,gentity_t *missile,gentity_t *launcher,
    vec3_t dir,vec3_t point,int damage,int flags,int cause) {
    assert(target==g_entities+SLOT+1 && missile==g_entities+SLOT && launcher==g_entities+launcherRef.slot);
    assert(dir[0]==100 && dir[1]==0 && dir[2]==0 && VectorCompare(point,missile->r.currentOrigin));
    assert(cause==MOD_GRENADE && !flags && damage==250);
    puts("direct_damage 250 3");
}
int G_Cod1NativeGrenadeSegment(const GscEntityRef *ref,const vec3_t start,const vec3_t end) {
    assert(G_Cod1EntitySameAllocation(ref) && VectorCompare(end,g_entities[SLOT].r.currentOrigin));
    printf("segment %.9g %.9g %.9g %.9g %.9g %.9g\n",start[0],start[1],start[2],end[0],end[1],end[2]);
    if (terminalControl==STEP_NESTED) {
        cod1NativeGrenadeMove_t move;
        assert(!G_Cod1NativeGrenadeFlightStep(ref) && !G_Cod1NativeGrenadeFuse(ref));
        assert(G_Cod1NativeGrenadeMove(ref,G_Cod1NativeGrenadePublishWater,NULL,&move)==COD1_NATIVE_GRENADE_RAY_UNAVAILABLE);
    }
    if (terminalControl==STEP_CHANGED_TARGET)
        ++targetRef.generation;
    if (terminalControl==STEP_LAUNCHER_REPLACED)
        ++launcherRef.generation;
    return 1;
}
int G_Cod1NativeGrenadeImpactBrush(const GscEntityRef *ref,const GscEntityRef *launcher,
    const vec3_t start,const vec3_t end) {
    assert(G_Cod1EntitySameAllocation(ref) && G_Cod1EntitySameAllocation(launcher) &&
        ref->slot==SLOT && launcher->slot==launcherRef.slot && VectorCompare(start,g_entities[SLOT].r.currentOrigin));
    printf("terminal_brush_damage %.9g %.9g %.9g %.9g %.9g %.9g 250 3\n",
        start[0],start[1],start[2],end[0],end[1],end[2]);
    return 1;
}

static GscEntityRef TerminalReset(int kind,qboolean wet) {
    const GscEntityRef ref=reset(0,qfalse);
    gentity_t *missile=g_entities+SLOT;
    gentity_t *other=g_entities+SLOT+1;
    gentity_t *launcher=g_entities+OWNER;

    terminalWitness=qtrue;
    moveWitness=forecastFixture=0;
    bounceControl=0;
    bounceDraws=0;
    terminalClientCalls=0;
    terminalRays=0;
    terminalFloorClear=0;
    terminalControl=STEP_OPEN;
    water=wet;
    level.previousTime=500;
    VectorSet(projectedFloorNormal,0,0,1);
    targetRef=(GscEntityRef){ref.epoch,SLOT+1,19};
    launcherRef=(GscEntityRef){ref.epoch,OWNER,37};
    memset(other,0,sizeof(*other));
    memset(launcher,0,sizeof(*launcher));
    missile->parent=launcher;

    missile->s.number=SLOT;
    missile->damage=250;
    missile->splashDamage=120;
    missile->cod1ExplosionOuterDamage=24;
    missile->splashRadius=256;
    missile->methodOfDeath=MOD_GRENADE;
    missile->splashMethodOfDeath=MOD_GRENADE_SPLASH;
    missile->classname="grenade";
    missile->s.weapon=WP_GRENADE_PINEAPPLE;
    missile->cod1ExplosionType=kind;
    missile->s.pos.trTime=450;
    VectorSet(missile->r.currentOrigin,12,25,30);
    NativeGrenadeRegister(&ref);
    NativeGrenadeRecordLauncher(&ref,&launcherRef);
    return ref;
}

static void TimedReplay(const char *name,int kind,int wet,int clear,int splash,int special) {
    GscEntityRef ref=TerminalReset(kind,wet);
    gentity_t *missile=g_entities+SLOT;
    terminalFloorClear=clear;
    missile->splashDamage=splash;
    if (special)
        missile->classname="flamebarrel";
    missile->nextthink=level.time;
    puts(name);
    assert(G_Cod1NativeGrenadeFuse(&ref));
    assert(!G_Cod1NativeGrenadeFuse(&ref));
    puts("end");
}

static void ImpactReplay(const char *name,int kind,int marked,int damage,int splash) {
    GscEntityRef ref=TerminalReset(kind,qfalse);
    const vec3_t originalStart={10,20,30};
    cod1LocationTraceResult_t hit={0};
    gentity_t *missile=g_entities+SLOT;

    missile->damage=damage;
    missile->splashDamage=splash;
    VectorSet(missile->r.currentOrigin,12,25,30.75f);
    hit.version=COD1_LOCATION_TRACE_VERSION;
    hit.bytes=sizeof(hit);
    hit.trace.entityNum=SLOT+1;
    hit.trace.fraction=.5f;
    VectorSet(hit.trace.endpos,12,25,30);
    VectorSet(hit.trace.plane.normal,0,0,1);
    CI_TraceSurface(&hit.trace,7<<20);
    puts(name);
    assert(G_Cod1NativeGrenadeImpactFinish(&ref,&hit,&targetRef,originalStart,marked));
    puts("end");
}

static void StepReplay(const char *name,int scenario,qboolean still,qboolean due,qboolean damageable,qboolean forced) {
    GscEntityRef ref=TerminalReset(0,qfalse);
    gentity_t *missile=g_entities+SLOT;
    terminalControl=scenario;
    VectorCopy(missile->s.pos.trBase,missile->r.currentOrigin);
    if (still)
        VectorClear(missile->s.pos.trDelta);
    if (due)
        missile->nextthink=level.time;
    if (scenario==STEP_BRUSH || scenario==STEP_SUPPORT) {
        missile->s.eFlags=EF_BOUNCE|EF_BOUNCE_HALF;
        missile->s.apos.trType=TR_LINEAR;
        missile->s.apos.trTime=500;
        VectorSet(missile->s.apos.trBase,90,0,15);
        VectorSet(missile->s.apos.trDelta,720,0,360);
    }
    missile->cod1ImpactExplode=forced;
    g_entities[SLOT+1].takedamage=damageable;
    puts(name);
    assert(G_Cod1NativeGrenadeFlightStep(&ref));
    puts("end");
}

static void TerminalTest(void) {
    GscEntityRef ref;

    TimedReplay("type0_dry",0,0,0,120,0);
    TimedReplay("type1_wet",1,1,0,120,0);
    TimedReplay("type2_floor",2,0,0,120,0);
    TimedReplay("type2_no_floor",2,0,1,120,0);
    TimedReplay("type3_without_splash",3,0,0,0,0);
    TimedReplay("special",0,0,0,120,1);

    ImpactReplay("type0",0,0,250,120);
    ImpactReplay("type1_marked",1,1,250,120);
    ImpactReplay("type2",2,0,250,120);
    ImpactReplay("type3_without_damage",3,0,0,0);

    StepReplay("moving_clear",STEP_OPEN,qfalse,qfalse,qfalse,qfalse);
    StepReplay("stationary_pending",STEP_OPEN,qtrue,qfalse,qfalse,qfalse);
    StepReplay("stationary_due",STEP_OPEN,qtrue,qtrue,qfalse,qfalse);
    StepReplay("moving_noimpact",STEP_NOIMPACT,qfalse,qfalse,qfalse,qfalse);
    StepReplay("moving_bounce",STEP_BRUSH,qfalse,qfalse,qfalse,qfalse);
    StepReplay("moving_direct_impact",STEP_BODY,qfalse,qfalse,qtrue,qtrue);
    StepReplay("moving_support_impact",STEP_SUPPORT,qfalse,qfalse,qfalse,qtrue);
    StepReplay("nested_dispatch",STEP_NESTED,qfalse,qfalse,qfalse,qfalse);
    StepReplay("blast_retires_launcher",STEP_BLAST_LAUNCHER_RETIRED,qtrue,qtrue,qfalse,qfalse);

    ref=TerminalReset(0,qfalse);
    terminalControl=STEP_LAUNCHER_REPLACED;
    puts("retired_launcher");
    assert(!G_Cod1NativeGrenadeFlightStep(&ref));
    puts("end");
    ref=TerminalReset(0,qfalse);
    terminalControl=STEP_EXPIRE_REPLACED;
    g_entities[SLOT].nextthink=level.time;
    puts("retired_missile_during_floor");
    assert(!G_Cod1NativeGrenadeFuse(&ref) && !g_entities[SLOT].s.eventSequence);
    puts("end");
    puts("retired_target_during_segment");
    ref=TerminalReset(0,qfalse);
    terminalControl=STEP_CHANGED_TARGET;
    assert(!G_Cod1NativeGrenadeFlightStep(&ref) && !g_entities[SLOT].s.eventSequence);
    puts("end");

    ref=TerminalReset(0,qfalse);
    g_entities[SLOT].s.pos.trType=TR_STATIONARY;
    level.time=16777218;
    g_entities[SLOT].nextthink=level.time+1;
    puts("signed_fuse_boundary");
    assert(G_Cod1NativeGrenadeFuse(&ref) && !g_entities[SLOT].s.eventSequence);
    ++level.time;
    assert(G_Cod1NativeGrenadeFuse(&ref) && g_entities[SLOT].s.eventSequence==1);
    puts("end");

    ref=TerminalReset(0,qfalse);
    TerminalRegistry(&ref);
    {
        const vec3_t start={10,20,30},end={12,25,30.75f};
        vec3_t normal={.6f,0,.8f},expected;
        trace_t sloped={0};
        unsigned axis;
        float projection;
        VectorCopy(normal,sloped.plane.normal);
        sloped.fraction=.5f;
        VectorSubtract(end,start,expected);
        VectorNormalize(expected);
        projection=-2*DotProduct(expected,normal);
        for (axis=0;axis<3;++axis) expected[axis]+=projection*normal[axis];
        assert(NativeGrenadeTerminalDirection(start,end,&sloped)==DirToByte(expected));
        puts("PASS native type-2 oblique reflection");
    }
    puts("PASS native terminal lifetime and wire");
}
