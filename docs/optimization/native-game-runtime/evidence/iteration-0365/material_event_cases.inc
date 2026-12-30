/* Compile the GAME producer and CGAME choice from candidate source, with an
 * actual engine delta round trip between the controlled syscall endpoints. */
cvar_t *cl_shownet;
void QDECL Com_Printf(const char *format,...) { (void)format; }
void Com_Memset(void *to,int value,size_t count) { memset(to,value,count); }
void Com_Memcpy(void *to,const void *from,size_t count) { memcpy(to,from,count); }
static unsigned materialLinks,materialFrees,materialReads;
static int materialMode;
static int linkedPlaying;
static qboolean deliveredTracer;
static struct { int capable; } ciState;
static vmCvar_t ciEnabled;

static void CG_Cod1ImpactPrepare(void) {}
void trap_Cvar_Update(vmCvar_t *cv) { (void)cv; }
static void ciPlay(const entityState_t *event,qboolean allowShotTracer) {
    cod1MaterialImpact_t read;
    assert(CI_ReadMaterialImpact(event,&read));
    deliveredTracer=allowShotTracer;
    ++materialReads;
}

#include "material_client_receive.inc"

gentity_t *G_Spawn(void) {
    gentity_t *out=&g_entities[SLOT+2];
    memset(out,0,sizeof(*out));
    out->inuse=qtrue;
    out->s.number=SLOT+2;
    packetRef=(GscEntityRef){live.epoch,SLOT+2,91};
    return out;
}

void G_FreeEntity(gentity_t *entity) {
    assert(entity==g_entities+SLOT+2 && packetRef.generation==91);
    ++materialFrees;
    entity->inuse=qfalse;
    packetRef.epoch=0;
}

qboolean G_EntitiesFree(void) {
    return qtrue;
}

#include "material_game_origin.inc"

static void MoveEventLink(gentity_t *entity) {
    assert(linkedPlaying && entity==g_entities+SLOT+2 && entity->freeAfterEvent);
    ++materialLinks;
    assert(entity->eventTime==level.time && entity->r.eventTime==level.time);
    assert(entity->s.eType==ET_EVENTS+EV_COD1_MATERIAL_IMPACT && entity->s.otherEntityNum==SLOT);
    assert(VectorCompare(entity->r.currentOrigin,entity->s.origin));
    if (materialMode==1)
        ++live.generation;
    if (materialMode==2) {
        ++packetRef.generation;
        entity->s.eType=ET_GENERAL;
    }
}

static void MaterialDelta(const entityState_t *state) {
    byte packet[128];
    msg_t message;
    entityState_t before={0}, decoded, corrupt;
    cod1MaterialImpact_t out;

    Swap_Init();
    MSG_Init(&message,packet,sizeof(packet));
    MSG_WriteDeltaEntity(&message,&before,(entityState_t *)state,qtrue);
    MSG_BeginReading(&message);
    assert(MSG_ReadBits(&message,GENTITYNUM_BITS)==SLOT+2);
    MSG_ReadDeltaEntity(&message,&before,&decoded,SLOT+2);
    assert(decoded.number==SLOT+2 && decoded.eType==state->eType && CI_ReadMaterialImpact(&decoded,&out));
    assert(out.source==SLOT && out.material==20 && out.normal==5 && out.direction==60 && !out.large);
    assert(VectorCompare(out.origin,state->origin) && VectorCompare(out.origin,state->pos.trBase));
    assert(out.origin[0]==10.25f && out.origin[1]==20.5f && out.origin[2]==30.125f);
    ciState.capable=ciEnabled.integer=1;
    materialReads=0;
    CG_Cod1MaterialImpact(&decoded);
    assert(materialReads==1 && !deliveredTracer);
    ciEnabled.integer=0;
    CG_Cod1MaterialImpact(&decoded);
    ciEnabled.integer=1;
    ciState.capable=0;
    CG_Cod1MaterialImpact(&decoded);
    ciState.capable=1;
    corrupt=decoded;
    corrupt.time2|=CI_NOIMPACT;
    CG_Cod1MaterialImpact(&corrupt);
    corrupt=decoded;
    corrupt.otherEntityNum=ENTITYNUM_WORLD;
    CG_Cod1MaterialImpact(&corrupt);
    corrupt=decoded;
    corrupt.frame=NUMVERTEXNORMALS;
    CG_Cod1MaterialImpact(&corrupt);
    corrupt=decoded;
    corrupt.eType=ET_EVENTS+EV_BULLET_HIT_WALL;
    CG_Cod1MaterialImpact(&corrupt);
    assert(materialReads==1);
}

static void MaterialTest(void) {
    const MoveInput input={.vz=-80,.noBounce=1,.waterEntry=1};
    const vec3_t origin={10.25f,20.5f,30.125f};
    gentity_t *missile=g_entities+SLOT;
    cod1NativeGrenadeMove_t result,untouched;
    cod1NativeGrenadeWater_t contact={0};
    GscEntityRef ref;
    int i;

    memset(&untouched,0xa5,sizeof(untouched));
    for (i=0;i<3;++i) {
        ref=MoveReset(input);
        materialLinks=materialFrees=0;
        materialMode=i;
        linkedPlaying=1;
        VectorCopy(origin,missile->r.currentOrigin);
        VectorCopy(origin,missile->s.pos.trBase);
        result=untouched;
        contact.missile=ref;
        VectorCopy(origin,contact.origin);
        contact.material=20;
        contact.normal=5;
        contact.direction=60;
        assert(!G_Cod1NativeGrenadePublishWater(NULL,&contact) && !materialLinks);
        assert(G_Cod1NativeGrenadeMove(&ref,G_Cod1NativeGrenadePublishWater,NULL,&result)==
            (i==0 ? COD1_NATIVE_GRENADE_RAY_READY : COD1_NATIVE_GRENADE_RAY_UNAVAILABLE));
        assert(materialLinks==1);
        assert(moveLinks==(i==0 ? 1u : 0u));
        assert(traceCalls==(i==0 ? 2u : 1u));
        assert(materialFrees==(i==1 ? 1u : 0u));
        if (i==0)
            MaterialDelta(&g_entities[SLOT+2].s);
        else
            assert(!memcmp(&result,&untouched,sizeof(result)));
        if (i==2)
            assert(packetRef.generation==92 && g_entities[SLOT+2].s.eType==ET_GENERAL);
    }
    puts("PASS material event GAME allocation, x86 snapshot delta, CGAME selection, no legacy shot tracer and retirement");
}
